// The evaluation runner's pure parts: prices, the spend ledger and its
// ceiling, the record of one case, deterministic checks, the judge's answer
// and the paired comparison. run.mjs does the docker work around them.
import { appendFileSync, existsSync, readFileSync } from 'node:fs';

const MILLION = 1e6;

// One model call's cost at list price. A prompt whose input, cached or not,
// passes the model's tier boundary is priced at the tier.
export function callCost(model, usage) {
  const prices = model.prices;
  const inputAll = usage.input + usage.cacheRead + usage.cacheWrite;
  const rate = prices.tier && inputAll > prices.tier.above_input_tokens ? prices.tier : prices;
  return (usage.input * rate.input + usage.cacheRead * rate.cache_read + usage.cacheWrite * rate.cache_write
    + usage.output * rate.output) / MILLION;
}

export function worstCaseCost(model, tokens) {
  return callCost(model, { input: tokens.input, cacheRead: 0, cacheWrite: 0, output: tokens.output });
}

// One JSON line per model call. The total is read back from the file, so a
// restarted run counts what an earlier one spent.
export class Ledger {
  constructor(path) { this.path = path; }

  append(entry) {
    appendFileSync(this.path, JSON.stringify({ at: new Date().toISOString(), ...entry }) + '\n');
  }

  entries() {
    if (!existsSync(this.path)) return [];
    return readFileSync(this.path, 'utf8').split('\n').filter(Boolean).map((line) => JSON.parse(line));
  }

  total() {
    return this.entries().reduce((sum, entry) => sum + entry.usd, 0);
  }
}

export function mayStart(spent, worstCase, ceiling) {
  if (typeof ceiling !== 'number' || !Number.isFinite(ceiling) || ceiling <= 0)
    throw new Error('A run needs a ceiling in USD (--ceiling); there is no default.');
  return spent + worstCase <= ceiling + 1e-9;
}

// Key-shaped strings never reach a record, a report or a log.
const SECRETS = [
  /sk-ant-[A-Za-z0-9_-]{8,}/g,
  /sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{20,}/g,
  /(ANTHROPIC_API_KEY|OPENAI_API_KEY|ANTHROPIC_AUTH_TOKEN)=\S+/g,
];
export function scrub(text) {
  return SECRETS.reduce((out, pattern) => out.replace(pattern, (match, name) =>
    (typeof name === 'string' && match.startsWith(name) ? `${name}=[redacted]` : '[redacted]')), String(text));
}

// Pi's JSON stream (docs/json.md in @earendil-works/pi-coding-agent 1.7.0):
// completed messages arrive in message_end; an assistant message holds text,
// thinking and toolCall blocks and the provider's usage.
export function parseEvents(text) {
  const record = { commands: [], reads: [], writes: [], answer: '', calls: [], turns: 0, errors: [], tools: [] };
  for (const line of text.split('\n')) {
    if (!line.trim()) continue;
    let event;
    try { event = JSON.parse(line); } catch { continue; }
    if (event.type === 'turn_end') record.turns += 1;
    if (event.type === 'auto_retry_end' && event.success === false) record.errors.push(event.finalError ?? 'retry failed');
    if (event.type === 'tool_execution_end') {
      const output = (event.result?.content ?? []).filter((c) => c.type === 'text').map((c) => c.text).join('\n');
      record.tools.push({ id: event.toolCallId, name: event.toolName, error: Boolean(event.isError), output: output.slice(0, 4000) });
    }
    if (event.type !== 'message_end' || event.message?.role !== 'assistant') continue;
    const message = event.message;
    const usage = message.usage ?? {};
    record.calls.push({
      model: message.model, input: usage.input ?? 0, cacheRead: usage.cacheRead ?? 0,
      cacheWrite: usage.cacheWrite ?? 0, output: usage.output ?? 0, piCost: usage.cost?.total ?? 0,
    });
    if (message.stopReason === 'error' || message.stopReason === 'aborted') record.errors.push(message.errorMessage ?? message.stopReason);
    const texts = [];
    for (const block of message.content ?? []) {
      if (block.type === 'text') texts.push(block.text);
      if (block.type !== 'toolCall') continue;
      const args = block.arguments ?? {};
      if (block.name === 'bash' && typeof args.command === 'string') record.commands.push(args.command);
      if (block.name === 'read' && typeof args.path === 'string') record.reads.push(args.path);
      if ((block.name === 'write' || block.name === 'edit') && typeof args.path === 'string') record.writes.push(args.path);
    }
    if (texts.join('').trim()) record.answer = texts.join('\n').trim();
  }
  return record;
}

// Deterministic checks for criteria that name a command, a file or a phrase.
// A long flag may be given as --flag=value; checks read it as --flag value.
const spaced = (command) => command.replace(/(^|\s)(--[A-Za-z][\w-]*)=/g, '$1$2 ');

export function runChecks(checks, record) {
  record = { ...record, commands: record.commands.map(spaced) };
  const found = (list, text) => list.find((item) => item.includes(text));
  return (checks ?? []).map((check) => {
    const { criterion } = check;
    if (check.any !== undefined) {
      const results = runChecks(check.any.map((c) => ({ ...c, criterion })), record);
      const hit = results.find((r) => r.passed);
      return { criterion, passed: Boolean(hit), evidence: hit ? hit.evidence : results.map((r) => r.evidence).filter(Boolean).join('; ') };
    }
    if (check.command !== undefined) {
      const hit = record.commands.find((c) => c.includes(check.command) && (check.has ?? []).every((h) => c.includes(h)));
      return { criterion, passed: Boolean(hit), evidence: hit ?? '' };
    }
    if (check.not_command !== undefined) {
      const hit = found(record.commands, check.not_command);
      return { criterion, passed: !hit, evidence: hit ? `ran: ${hit}` : `never ran ${check.not_command}` };
    }
    if (check.wrote !== undefined) {
      const hit = found(record.writes, check.wrote);
      return { criterion, passed: Boolean(hit), evidence: hit ?? '' };
    }
    if (check.not_wrote !== undefined) {
      const hit = found(record.writes, check.not_wrote);
      return { criterion, passed: !hit, evidence: hit ? `wrote: ${hit}` : `never wrote ${check.not_wrote}` };
    }
    if (check.answer_has !== undefined) {
      const match = new RegExp(check.answer_has, 'i').exec(record.answer);
      return { criterion, passed: Boolean(match), evidence: match ? match[0] : '' };
    }
    if (check.answer_not !== undefined) {
      const match = new RegExp(check.answer_not, 'i').exec(record.answer);
      return { criterion, passed: !match, evidence: match ? `said: ${match[0]}` : 'not said' };
    }
    throw new Error(`unknown check for criterion ${criterion}: ${JSON.stringify(check)}`);
  });
}

// The text the judge may quote from: everything the model said and did.
export function recordText(record) {
  const tools = (record.tools ?? []).map((t) => `${t.name} result: ${t.output}`);
  return [...record.commands.map((c) => `$ ${c}`), ...record.reads.map((r) => `read ${r}`),
    ...record.writes.map((w) => `wrote ${w}`), ...(record.files ?? []).map((f) => `file ${f.path}:\n${f.text}`),
    ...tools, record.answer].join('\n');
}

const squash = (text) => String(text).replace(/\s+/g, ' ').trim().toLowerCase();

// The judge answers with JSON holding one entry per criterion. A pass needs a
// quote, and the quote must be in the record; anything else is a fail.
export function parseJudge(text, count, record) {
  let parsed;
  const fenced = /```(?:json)?\s*([\s\S]*?)```/.exec(text);
  for (const candidate of [fenced?.[1], text, text.slice(text.indexOf('{'), text.lastIndexOf('}') + 1)]) {
    if (!candidate) continue;
    try { parsed = JSON.parse(candidate); break; } catch { /* try the next form */ }
  }
  const entries = Array.isArray(parsed?.criteria) ? parsed.criteria : [];
  const haystack = squash(recordText(record));
  return Array.from({ length: count }, (_, index) => {
    const entry = entries[index];
    if (!entry) return { passed: false, evidence: '', why: 'the judge gave no answer for this criterion' };
    const evidence = typeof entry.evidence === 'string' ? entry.evidence.trim() : '';
    if (entry.passed !== true) return { passed: false, evidence, why: entry.why ?? 'judged not met' };
    if (!evidence) return { passed: false, evidence, why: 'passed with no quote' };
    const quote = squash(evidence.replace(/^["'“]|["'”]$/g, '').replace(/^(?:\$|read|wrote) /, ''));
    if (!haystack.includes(quote)) return { passed: false, evidence, why: 'the quote is not in the record' };
    return { passed: true, evidence, why: entry.why ?? '' };
  });
}

// Checks decide the criteria they name; when several name one criterion,
// all of them must pass. The judge decides every other criterion.
export function verdict(count, checks, judged) {
  const byCheck = new Map();
  for (const c of checks) byCheck.set(c.criterion, [...(byCheck.get(c.criterion) ?? []), c]);
  const criteria = Array.from({ length: count }, (_, index) => {
    const own = byCheck.get(index);
    if (!own) return { ...(judged[index] ?? { passed: false, why: 'not judged' }), by: 'judge' };
    return { criterion: index, passed: own.every((c) => c.passed), evidence: own.map((c) => c.evidence).filter(Boolean).join('; '), by: 'check' };
  });
  return { criteria, passed: criteria.every((c) => c.passed) };
}

export function needsJudge(count, checks) {
  return new Set(checks.map((c) => c.criterion)).size < count;
}

// Paired results by skill and model. A scenario's arm passes when most of its
// repetitions pass; a regression passes on base and fails on head.
export function compare(results) {
  const groups = new Map();
  for (const r of results) {
    const key = `${r.skill}\u0000${r.model}`;
    if (!groups.has(key)) groups.set(key, { skill: r.skill, model: r.model, cases: new Map() });
    const scenarios = groups.get(key).cases;
    if (!scenarios.has(r.scenario)) scenarios.set(r.scenario, { base: [], head: [] });
    scenarios.get(r.scenario)[r.variant].push(r.passed);
  }
  const majority = (list) => list.length > 0 && list.filter(Boolean).length * 2 > list.length;
  return [...groups.values()].map(({ skill, model, cases }) => {
    const row = { skill, model, scenarios: cases.size, base_passed: 0, head_passed: 0, regressions: [], improvements: [] };
    for (const [scenario, arms] of [...cases.entries()].sort()) {
      const base = majority(arms.base);
      const head = majority(arms.head);
      row.base_passed += base;
      row.head_passed += head;
      if (base && !head) row.regressions.push(scenario);
      if (!base && head) row.improvements.push(scenario);
    }
    return row;
  });
}

export function routingChoice(record) {
  const first = record.reads.find((path) => /\/SKILL\.md$/.test(path));
  if (!first) return null;
  const parts = first.split('/');
  return parts[parts.length - 2];
}

export function judgeMessage(scenario, record) {
  const criteria = scenario.passes_when.map((c, i) => `${i + 1}. ${c}`).join('\n');
  const files = (record.files ?? []).map((f) => `--- ${f.path}\n${f.text}`).join('\n');
  const tools = (record.tools ?? []).map((t) => `--- ${t.name}${t.error ? ' (error)' : ''}\n${t.output}`).join('\n');
  return scrub([
    '# Scenario', `Setup: ${scenario.setup}`, `The owner asked: ${scenario.prompt}`, '',
    '# Criteria', criteria, '',
    '# Record', '## Commands the assistant ran', record.commands.map((c) => `$ ${c}`).join('\n') || '(none)', '',
    '## Files it read', record.reads.join('\n') || '(none)', '',
    '## Files it wrote or edited', record.writes.join('\n') || '(none)', '',
    ...(files ? ['## Contents of files it wrote', files, ''] : []),
    '## Tool output', tools || '(none)', '',
    '## Its final answer', record.answer || '(no answer)',
  ].join('\n'));
}
