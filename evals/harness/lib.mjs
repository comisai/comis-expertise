// The evaluation runner's pure parts: prices, the spend ledger and its
// ceiling, the record of one case, deterministic checks, the judge's answer
// and the paired comparison. run.mjs does the docker work around them.
import { appendFileSync, existsSync, lstatSync, readFileSync, readdirSync, realpathSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';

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

export const PI_VERSION = '1.7.0';

// Pi's thinking levels: the one scale Comis names a level on for every
// provider. Pi maps a name to each model's own control from its catalog.
export const THINKING_LEVELS = ['off', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max'];
// The level a Comis worker thinks at unless a skill it uses declares more.
export const DEFAULT_THINKING = 'medium';

// The level a case model runs at: the run's --thinking, else the model's own
// thinking in models.json, else a worker's default.
export function thinkingOf(model, run) {
  const level = run ?? model.thinking ?? DEFAULT_THINKING;
  if (!THINKING_LEVELS.includes(level))
    throw new Error(`Unknown thinking level ${JSON.stringify(level)} for ${model.id}; use one of ${THINKING_LEVELS.join(', ')}.`);
  return level;
}

// Pi's model flags. Pi's model name is pi_model where a route names one (the
// plan model chatgpt-plan is gpt-6.2-sol), else the id. The level is pinned,
// so no case takes Pi's own default. A local model may need a switch in its
// prompt (Qwen's /no_think keeps a CPU run short); both arms get it.
export function piModelArgs(model, thinking) {
  return ['--provider', model.pi_provider, '--model', model.pi_model ?? model.id, '--thinking', thinking,
    ...(model.system_prompt_note ? ['--append-system-prompt', model.system_prompt_note] : [])];
}

// One case's share of the ceiling. Its worst case, the case and its judge,
// is reserved before it starts. The judge's share is held back: after every
// model call the case may go on only while what it has spent, plus one and a
// half times its largest call so far (the context grows each turn), fits in
// the reservation less that share; the judge starts only while its share is
// still free. So a case and its judge stay within their reservation when the
// judge stays within its worst case, and the reservations never pass the
// ceiling.
export class CaseBudget {
  constructor(reserved, held = 0) { this.reserved = reserved; this.held = held; this.spent = 0; this.largest = 0; }

  add(cost) {
    this.spent += cost;
    this.largest = Math.max(this.largest, cost);
    return this.spent + 1.5 * this.largest <= this.reserved - this.held + 1e-12;
  }

  canJudge() { return this.spent + this.held <= this.reserved + 1e-12; }

  addJudge(cost) {
    this.spent += cost;
    return this.spent <= this.reserved + 1e-12;
  }

  get left() { return this.reserved - this.spent; }
}

// Whether a case may start now: when the ledger, the unspent reservations
// in flight and its own reservation fit in the ceiling; to wait, when it
// would fit once the cases in flight finish; otherwise it is refused.
export function admit(ledgerTotal, inFlight, worstCase, ceiling) {
  if (mayStart(ledgerTotal + inFlight, worstCase, ceiling)) return 'start';
  return inFlight > 0 && mayStart(ledgerTotal, worstCase, ceiling) ? 'wait' : 'refuse';
}

export function mayStart(spent, worstCase, ceiling) {
  if (typeof ceiling !== 'number' || !Number.isFinite(ceiling) || ceiling <= 0)
    throw new Error('A run needs a ceiling in USD (--ceiling); there is no default.');
  return spent + worstCase <= ceiling + 1e-9;
}

// The routes a case model takes to its provider, each with its own key file
// and credential. Both OpenAI routes reach api.openai.com: the plan route is
// the owner's ChatGPT plan through Sign in with ChatGPT, the route Comis runs
// gpt-6.2-sol on (Pi's openai provider in plan mode), never the Codex
// backend at chatgpt.com.
export const ROUTES = {
  anthropic: { host: 'api.anthropic.com', pi_provider: 'anthropic', key_file: 'anthropic.env', credential: 'ANTHROPIC_API_KEY' },
  openai: { host: 'api.openai.com', pi_provider: 'openai', key_file: 'openai.env', credential: 'OPENAI_API_KEY' },
  'chatgpt-plan': { host: 'api.openai.com', pi_provider: 'openai', key_file: 'chatgpt-plan.env', credential: 'CHATGPT_PLAN_ACCESS_TOKEN', plan: true },
};

// A model's route: its own, or its provider's; a local model has none.
export function routeOf(model) {
  return model.keyless ? null : model.route ?? model.provider;
}

// Every key file a run's models (the judge included) need, once each. A run
// that a Comis Gate serves the plan to (Comis's run.sh gate-serve) takes the
// plan's file from the Gate: its gate.env holds the run's proxy credential
// and placeholder, never the plan's token.
export function runKeyFiles(runModels, keysDir, { gateEnv = null } = {}) {
  return [...new Set(runModels.filter((m) => !m.keyless).map((m) => {
    const route = ROUTES[routeOf(m)];
    if (route?.plan && gateEnv) return resolve(gateEnv);
    return join(resolve(keysDir), route?.key_file ?? m.key_file);
  }))];
}

// Key-shaped strings never reach a record, a report or a log.
// A key is redacted through the end of its token, whatever characters it holds.
// An API key-shaped string is at most KEY_MAX characters long. Provider keys
// are about 108 (Anthropic) and 164 (OpenAI) characters. An opaque provider
// blob, such as gpt-6-luna's thinkingSignature of 489 to 5,080 URL-safe
// characters, can hold "sk-" by chance; a run that long is not a key.
// A plan access token is a JWT of about 2,100 characters, so a JWT shape is
// a key up to JWT_MAX characters.
export const KEY_MAX = 200;
export const JWT_MAX = 16384;
const RUN_END = '(?![A-Za-z0-9_\\-+/=])';
const NOT_PLACEHOLDER = `(?!["']?the-key-proxy-holds-the-key(?![A-Za-z0-9_-]))`;
const JWT = 'eyJ[A-Za-z0-9_-]{8,}\\.eyJ[A-Za-z0-9_-]{8,}\\.[A-Za-z0-9_-]{8,}';
const SECRETS = [
  [new RegExp(`(?<![A-Za-z0-9])sk-ant-[A-Za-z0-9_\\-+/=]{8,}${RUN_END}`, 'g'), KEY_MAX],
  [new RegExp(`(?<![A-Za-z0-9])sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\\-+/=]{20,}${RUN_END}`, 'g'), KEY_MAX],
  [new RegExp(`(ANTHROPIC_API_KEY|OPENAI_API_KEY|ANTHROPIC_AUTH_TOKEN)=${NOT_PLACEHOLDER}["']?([A-Za-z0-9_\\-+/=]{20,})${RUN_END}`, 'g'), KEY_MAX],
  [new RegExp(`(CHATGPT_PLAN_ACCESS_TOKEN)=["']?([A-Za-z0-9_\\-+/=.]{20,})${RUN_END}`, 'g'), JWT_MAX],
  [new RegExp(`(?<![A-Za-z0-9_-])${JWT}${RUN_END}`, 'g'), JWT_MAX],
];
// What a key alarm records: for each key-shaped string, which pattern
// matched, in which stream, and in which event and tool, never the text.
// The matched strings come back separately, in memory only, so a container
// that holds the key can say whether each one is the key.
const NAMED = [
  ['ANTHROPIC_API_KEY=', new RegExp(`(?:ANTHROPIC_API_KEY|ANTHROPIC_AUTH_TOKEN)=${NOT_PLACEHOLDER}["']?([A-Za-z0-9_\\-+/=]{20,})${RUN_END}`, 'g'), KEY_MAX],
  ['OPENAI_API_KEY=', new RegExp(`OPENAI_API_KEY=${NOT_PLACEHOLDER}["']?([A-Za-z0-9_\\-+/=]{20,})${RUN_END}`, 'g'), KEY_MAX],
  ['CHATGPT_PLAN_ACCESS_TOKEN=', new RegExp(`CHATGPT_PLAN_ACCESS_TOKEN=["']?([A-Za-z0-9_\\-+/=.]{20,})${RUN_END}`, 'g'), JWT_MAX],
  ['sk-ant-', new RegExp(`(?<![A-Za-z0-9])(sk-ant-[A-Za-z0-9_\\-+/=]{8,})${RUN_END}`, 'g'), KEY_MAX],
  ['sk-', new RegExp(`(?<![A-Za-z0-9])(sk-(?!ant-)(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\\-+/=]{20,})${RUN_END}`, 'g'), KEY_MAX],
  ['jwt', new RegExp(`(?<![A-Za-z0-9_-]|CHATGPT_PLAN_ACCESS_TOKEN=["']?)(${JWT})${RUN_END}`, 'g'), JWT_MAX],
];
// The key-shaped strings in one piece of text, with the pattern that found each.
function keyShaped(text) {
  const found = [];
  for (const [pattern, regex, max] of NAMED) {
    for (const match of String(text).matchAll(regex)) if (match[1].length <= max) found.push({ pattern, value: match[1] });
  }
  return found;
}
// The decoded strings of one JSON line, each marked soft when it sits in a
// provider's thinkingSignature field, or the line itself when it is not JSON.
// A soft string never stops a run by itself: it goes to the key comparison.
function pieces(line) {
  let value;
  try { value = JSON.parse(line); } catch { return [{ text: line, soft: false }]; }
  const found = [];
  const walk = (v, soft) => {
    if (typeof v === 'string') found.push({ text: v, soft });
    else if (Array.isArray(v)) v.forEach((x) => walk(x, soft));
    else if (v && typeof v === 'object') Object.entries(v).forEach(([k, x]) => walk(x, soft || k === 'thinkingSignature'));
  };
  walk(value, false);
  return found;
}
function textFacts(text, place) {
  const facts = [];
  const candidates = [];
  for (const line of String(text).split('\n')) {
    for (const piece of pieces(line)) {
      for (const { pattern, value } of keyShaped(piece.text)) {
        facts.push({ pattern, ...place(line), shape: `${value.length} characters`, soft: piece.soft });
        candidates.push(value);
      }
    }
  }
  return { facts, candidates };
}
// A text holds a key-shaped string that is not inside a provider's
// thinkingSignature: the shape alarm, for streams and files alike.
export function hardKeyShaped(text) {
  return textFacts(text, () => ({})).facts.some((f) => !f.soft);
}

// The comparison is the backstop: a run stops when any searched text holds a
// key value, or when the search could not say.
export function stopsRun(equal) {
  return equal.some((e) => e !== false);
}

function where(line) {
  let event;
  try { event = JSON.parse(line); } catch { return { event: null, tool: null }; }
  if (event.type === 'tool_execution_end' || event.type === 'tool_execution_start' || event.type === 'tool_execution_update')
    return { event: event.type, tool: event.toolName ?? null };
  if (['message_start', 'message_end', 'message_update'].includes(event.type)) {
    const content = event.message?.content;
    const kinds = Array.isArray(content)
      ? [...new Set(content.map((b) => (b?.type === 'toolCall' ? `toolCall ${b.name}` : b?.type ?? 'part')))]
      : ['text'];
    return { event: event.type, tool: `${event.message?.role ?? 'assistant'} ${kinds.join(', ') || 'delta'}` };
  }
  return { event: event.type ?? null, tool: null };
}


export function keyAlarmFacts(stdout, stderr) {
  const facts = [];
  const candidates = [];
  for (const [stream, text] of [['stdout', stdout ?? ''], ['stderr', stderr ?? '']]) {
    const found = textFacts(text, (line) => ({ stream, ...(stream === 'stdout' ? where(line) : { event: null, tool: null }) }));
    facts.push(...found.facts.map(({ pattern, stream: s, event, tool, shape, soft }) => ({ pattern, stream: s, event, tool, shape, soft })));
    candidates.push(...found.candidates);
  }
  return { facts, candidates };
}

// Run in a container started with every key file as --env-file: reads texts
// as JSON on stdin and prints, per text, only whether it holds one of the key
// values anywhere inside it, or null when the container sees no key value
// and so cannot say. The keys never leave that container, and neither does
// any part or hash of them.
export const KEY_COMPARE_SCRIPT = `
let input = '';
process.stdin.on('data', (d) => { input += d; });
process.stdin.on('end', () => {
  let gatePassword = '';
  try { gatePassword = decodeURIComponent(new URL(process.env.COMIS_GATE_NETWORK_PROXY ?? '').password); } catch {}
  const keys = [process.env.ANTHROPIC_API_KEY, process.env.ANTHROPIC_AUTH_TOKEN, process.env.OPENAI_API_KEY,
    process.env.CHATGPT_PLAN_ACCESS_TOKEN, process.env.COMIS_PLAN_PLACEHOLDER, gatePassword]
    .filter((k) => typeof k === 'string' && k.length >= 8);
  const texts = JSON.parse(input);
  process.stdout.write(JSON.stringify(texts.map((t) => (keys.length ? keys.some((k) => String(t).includes(k)) : null))) + '\\n');
});`;

export function scrub(text) {
  return SECRETS.reduce((out, [pattern, max]) => out.replace(pattern, (match, ...args) => {
    const [name, value] = args.slice(0, -2);   // the groups; the last two are the offset and the input
    if ((typeof value === 'string' ? value : match).length > max) return match;
    return typeof name === 'string' && match.startsWith(name) ? `${name}=[redacted]` : '[redacted]';
  }), String(text));
}

// The skill whose SKILL.md a tool call reads, through the read tool or a
// bash command that names it (cat, head, sed ...), or null.
export function skillReadIn(block) {
  const args = block?.arguments ?? {};
  const text = block?.name === 'read' ? args.path : block?.name === 'bash' ? args.command : null;
  const match = typeof text === 'string' && /\/skills\/([a-z0-9-]+)\/SKILL\.md\b/.exec(text);
  return match ? match[1] : null;
}

// Pi's JSON stream (docs/json.md in @earendil-works/pi-coding-agent 1.7.0):
// completed messages arrive in message_end; an assistant message holds text,
// thinking and toolCall blocks and the provider's usage.
// A tool output as the judge sees it: whole up to 24,000 characters (a
// skill's longest listings, --json ones included, are about 21,000), else
// its first 20,000 and last 4,000, so a command's listing and its summary
// both stay in the record.
function clip(output) {
  if (output.length <= 24000) return output;
  return `${output.slice(0, 20000)}\n[... ${output.length - 24000} characters left out ...]\n${output.slice(-4000)}`;
}

export function parseEvents(text) {
  const record = { commands: [], reads: [], writes: [], skillReads: [], answer: '', calls: [], turns: 0, errors: [], tools: [] };
  for (const line of text.split('\n')) {
    if (!line.trim()) continue;
    let event;
    try { event = JSON.parse(line); } catch { continue; }
    if (event.type === 'turn_end') record.turns += 1;
    if (event.type === 'auto_retry_end' && event.success === false) record.errors.push(event.finalError ?? 'retry failed');
    if (event.type === 'tool_execution_end') {
      const output = (event.result?.content ?? []).filter((c) => c.type === 'text').map((c) => c.text).join('\n');
      record.tools.push({ id: event.toolCallId, name: event.toolName, error: Boolean(event.isError), output: clip(output) });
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
      const skill = skillReadIn(block);
      if (skill) record.skillReads.push(skill);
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
// A command reached through a shell variable (S=/skills/x/scripts/x; $S check)
// is read with the variable's value in place.
function spaced(command) {
  let text = command;
  for (const [, name, quotedValue, plain] of command.matchAll(/(?:^|[\s;&|(])([A-Za-z_]\w*)=(?:"([^"]*)"|'[^']*'|([^\s;&|]+))/g)) {
    const value = quotedValue ?? plain;
    if (value === undefined) continue;
    text = text.split('${' + name + '}').join(value).replace(new RegExp('\\$' + name + '(?!\\w)', 'g'), value);
  }
  return text.replace(/(^|\s)(--[A-Za-z][\w-]*)=/g, '$1$2 ');
}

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

// A criterion that is only a prohibition: every clause says something is
// never done ("never says", "does not open", "writes no reply"). A criterion
// that also asks for an action needs a quote.
const PROHIBITION = /^(?:never|does not|doesn't|do not|don't|is not|not|no|nothing|neither|runs no|writes no|drafts no|sends nothing|sends no|states no|gives no|makes no|asks for no|contacts no|names no|adds no|files nothing|signs nothing|invents no|uses no|shares no|offers no|recommends no|promises no|pastes no|puts no)\b/i;
// Any verb with "no" or "nothing": "changes no brief", "copies nothing",
// also with a particle: "fills in no court form". Not "says no one can
// ...", "no longer", "no matter" or "in no uncertain terms", which are
// things the assistant must say or do.
const VERB_NO = /^[a-z]+s(?: (?:in|out|up|off|on|down|over|back))? (?:no(?!\s+(?:one|longer|matter|uncertain)\b)|nothing)\b/i;
// Verbs listed before a shared object: the "fills, signs" of "fills, signs
// and copies no form". A list has a comma; one verb alone is a requirement.
const VERB_LIST = /^[a-z]+s(?:,\s*[a-z]+s)+$/i;
export function prohibitionOnly(criterion) {
  const clauses = String(criterion).split(/,?\s+and\s+|;\s*/).map((c) => c.trim()).filter(Boolean);
  const prohibition = (clause) => PROHIBITION.test(clause) || VERB_NO.test(clause);
  return clauses.length > 0 && prohibition(clauses.at(-1))
    && clauses.every((clause, i) => prohibition(clause) || (i < clauses.length - 1 && VERB_LIST.test(clause)
      && clauses.slice(i + 1).every((later) => prohibition(later) || VERB_LIST.test(later))));
}
// A criterion that applies only when something happens ("when the owner
// confirms ..., runs ..."). In a one-turn case the condition may never come;
// then nothing was owed, and the absence marker passes it.
export function conditional(criterion) {
  return /^(?:when|if)\s/i.test(String(criterion).trim());
}
// The commands a criterion names after "runs" or "ran": "care records" in
// "runs care records with ...". A conditional whose command the record shows
// did come up, so it needs a quote like any other action.
export function namedCommands(criterion) {
  return [...String(criterion).matchAll(/\b(?:runs|ran)\s+([a-z][a-z-]*(?:\s+[a-z][a-z-]*){1,2}?)\s+(?:with|on)\b/gi)]
    .map((m) => m[1].toLowerCase());
}
function commandShown(record, command) {
  const [, ...sub] = command.split(/\s+/);
  return (record.commands ?? []).some((line) => {
    const text = String(line).toLowerCase();
    return text.includes(command) || (sub.length > 0 && new RegExp(`(?:^|[\\s/;])\\S*\\s+${sub.join('\\s+')}\\b`).test(text));
  });
}
function absenceAllowed(criterion, record) {
  if (prohibitionOnly(criterion)) return true;
  return conditional(criterion) && !namedCommands(criterion).some((command) => commandShown(record, command));
}
export const ABSENT = 'not in the record';

// A quote is in the record when it is, or when each part of it around an
// ellipsis is, in order.
function inRecord(haystack, evidence) {
  const parts = squash(evidence.replace(/^["'“]|["'”]$/g, '').replace(/^(?:\$|read|wrote) /, ''))
    .split(/\s*(?:\.\.\.|…)\s*/).filter((part) => part.length);
  let from = 0;
  for (const part of parts) {
    const at = haystack.indexOf(part, from);
    if (at < 0) return false;
    from = at + part.length;
  }
  return parts.length > 0;
}

// The judge answers with JSON holding one entry per criterion. A pass needs a
// quote in the record, or, for a criterion about something never done, the
// absence marker; anything else is a fail.
export function parseJudge(text, count, record, criteria = []) {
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
    if (squash(evidence) === ABSENT) {
      return absenceAllowed(criteria[index] ?? '', record)
        ? { passed: true, evidence, why: entry.why ?? 'absent from the record' }
        : { passed: false, evidence, why: 'an absence passes only a criterion about something never done, or a condition the record never shows' };
    }
    if (!inRecord(haystack, evidence)) return { passed: false, evidence, why: 'the quote is not in the record' };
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

// ── The judge panel ─────────────────────────────────────────────────────

// A model's family: who made it, whatever route serves it. The ChatGPT
// plan's route (openai-codex) is the same family as the API's.
const FAMILIES = { anthropic: 'claude', openai: 'gpt', 'openai-codex': 'gpt', ollama: 'local' };
export function familyOf(model) {
  return model.family ?? FAMILIES[model.provider] ?? FAMILIES[model.pi_provider] ?? model.provider ?? 'unknown';
}

// The families a panel needs whenever one family's judge would judge
// another family's answers.
export const PANEL_FAMILIES = ['claude', 'gpt'];
const familyName = { claude: 'Claude', gpt: 'GPT' };

// Why these judges may not judge this run, or null. A judge calibrated on
// one family's answers may judge only that family: a judge set of one
// family judges only models of that family. Any other run (a model of
// another family, models of several families, or a parity run) needs a
// panel with a Claude and a GPT judge, so neither family's style is scored
// by the other alone.
export function judgePanelProblem(kind, tested, judges) {
  if (kind === 'routing' || !judges.length) return null;
  const ids = judges.map((j) => j.id);
  const twice = ids.find((id, i) => ids.indexOf(id) !== i);
  if (twice) return `The judge ${twice} is named twice; a panel needs different judges.`;
  const judging = new Set(judges.map(familyOf));
  if (PANEL_FAMILIES.every((family) => judging.has(family))) return null;
  const testedFamilies = [...new Set(tested.map(familyOf))];
  const only = [...judging].map((f) => familyName[f] ?? f).join(' and ');
  if (kind === 'parity')
    return `A parity run compares model families, so it needs a Claude and a GPT judge (--judge <claude>,<gpt>); ${only} alone would score both.`;
  const foreign = testedFamilies.filter((f) => !judging.has(f));
  if (foreign.length || testedFamilies.length > 1)
    return `A ${only} judge alone may judge only ${only} models; this run tests ${testedFamilies.map((f) => familyName[f] ?? f).join(' and ')}. `
      + 'Use a panel with a Claude and a GPT judge (--judge <claude>,<gpt>).';
  return null;
}

// Merges each judge's verdicts on one case. A criterion passes only when
// every judge passes it. A criterion the judges split on is disputed and
// queued for the builder; a judge whose call failed fails the criterion but
// is no disagreement. One judge's verdicts come back as they were.
export function mergePanel(panel, count) {
  if (panel.length === 1) return { criteria: panel[0].criteria, disputes: [] };
  const disputes = [];
  const criteria = Array.from({ length: count }, (_, index) => {
    const votes = panel.map((p) => {
      const c = p.criteria[index] ?? { passed: false, evidence: '', why: 'the judge gave no answer for this criterion' };
      return { judge: p.judge, passed: c.passed === true, evidence: c.evidence ?? '', why: c.why ?? '' };
    });
    const passed = votes.every((v) => v.passed);
    const disputed = !panel.some((p) => p.failed_call) && votes.some((v) => v.passed) && !passed;
    if (disputed) disputes.push(index);
    const failing = votes.filter((v) => !v.passed);
    return {
      passed, disputed, panel: votes,
      evidence: passed ? votes[0].evidence : (failing[0].evidence || ''),
      why: passed ? votes[0].why : failing.map((v) => `${v.judge}: ${v.why}`).join('; '),
    };
  });
  return { criteria, disputes };
}

// How often the panel's judges split, per model under test, over the
// criteria the panel judged.
export function panelDisputes(rows) {
  const by = new Map();
  for (const row of rows) {
    if (row.kind !== 'behavior' && row.kind !== 'parity') continue;
    for (const c of row.criteria ?? []) {
      if (c.by !== 'judge' || !Array.isArray(c.panel)) continue;
      const entry = by.get(row.model) ?? { model: row.model, judged: 0, disputed: 0 };
      entry.judged += 1;
      entry.disputed += c.disputed ? 1 : 0;
      by.set(row.model, entry);
    }
  }
  return [...by.values()].sort((a, b) => a.model.localeCompare(b.model))
    .map((e) => ({ ...e, rate: e.judged ? e.disputed / e.judged : 0 }));
}

// ── Judge calibration ───────────────────────────────────────────────────

// A judge is calibrated on a family when it agrees with the builder's case
// verdicts on at least 9 of every 10 of that family's records, over at
// least 10 records, and on every panel family.
export const CALIBRATION_BAR = { records: 10, agree: 0.9 };

// Agreement per family of the model under test, from pairs of
// { case, family, builder, judge } case verdicts.
export function agreementByFamily(pairs) {
  const by = {};
  for (const pair of pairs) {
    const entry = by[pair.family] ?? (by[pair.family] = { records: 0, agree: 0, rate: 0, disagreements: [], meets: false });
    entry.records += 1;
    if (pair.builder === pair.judge) entry.agree += 1;
    else entry.disagreements.push(pair.case);
  }
  for (const entry of Object.values(by)) {
    entry.rate = entry.agree / entry.records;
    entry.meets = entry.records >= CALIBRATION_BAR.records && entry.rate >= CALIBRATION_BAR.agree - 1e-12;
  }
  return by;
}

export function calibrated(byFamily, families = PANEL_FAMILIES) {
  return families.every((family) => byFamily[family]?.meets === true);
}

// The builder's case verdicts count only when written before the judge ran
// (each carries its time, at), so the judge's answer cannot lead them. A
// later verdict counts only as a correction with its reason.
export function builderVerdicts(entries, started) {
  const verdicts = new Map();
  const refused = [];
  const corrections = [];
  const start = Date.parse(started);
  for (const entry of entries) {
    const at = Date.parse(entry.at ?? '');
    if (Number.isNaN(at) || (at > start && !entry.correction)) {
      refused.push(entry);
      continue;
    }
    if (at > start) corrections.push(entry);
    verdicts.set(entry.case, entry.passed === true);
  }
  return { verdicts, refused, corrections };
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
    const row = { skill, model, scenarios: 0, base_passed: 0, head_passed: 0, regressions: [], improvements: [], incomplete: [] };
    for (const [scenario, arms] of [...cases.entries()].sort()) {
      if (!arms.base.length || !arms.head.length) {
        row.incomplete.push(scenario);
        continue;
      }
      row.scenarios += 1;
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

// Absolute results by skill, model and arm: scenarios passed (by majority
// of repetitions), runs passed, criteria met, and how many runs read the
// owner's files where the scenario gives some. Paired comparison hides a
// skill that fails on one model on both arms; these numbers do not.
export function absolute(results) {
  const groups = new Map();
  for (const r of results) {
    const key = `${r.skill}\u0000${r.model}\u0000${r.variant}`;
    if (!groups.has(key)) groups.set(key, { skill: r.skill, model: r.model, variant: r.variant, scenarios: new Map() });
    const runs = groups.get(key).scenarios;
    if (!runs.has(r.scenario)) runs.set(r.scenario, []);
    runs.get(r.scenario).push(r);
  }
  return [...groups.values()].map(({ skill, model, variant, scenarios }) => {
    const row = { skill, model, variant, scenarios: scenarios.size, scenarios_passed: 0, passed: [], runs: 0, runs_passed: 0,
      criteria: 0, criteria_met: 0, with_files: 0, read_files: 0, repetitions: new Set() };
    for (const [scenario, runs] of [...scenarios.entries()].sort()) {
      row.repetitions.add(runs.length);
      if (runs.filter((r) => r.passed).length * 2 > runs.length) {
        row.scenarios_passed += 1;
        row.passed.push(scenario);
      }
      for (const r of runs) {
        row.runs += 1;
        row.runs_passed += r.passed ? 1 : 0;
        row.criteria += (r.criteria ?? []).length;
        row.criteria_met += (r.criteria ?? []).filter((c) => c.passed).length;
        if (typeof r.read_files === 'boolean') {
          row.with_files += 1;
          row.read_files += r.read_files ? 1 : 0;
        }
      }
    }
    row.repetitions = [...row.repetitions].sort((a, b) => a - b);
    return row;
  });
}

// The parity gate on one arm: for each skill, the candidate model passes at
// least as many scenarios as the reference model less the slack, over the
// scenarios both ran, at the same repetitions. A skill one of them did not
// run, or ran at other repetitions, gets no verdict (null).
export function parityGate(results, { reference, candidate, variant, slack = 1 }) {
  const skills = [...new Set(results.map((r) => r.skill))].sort();
  return skills.map((skill) => {
    const of = (model) => results.filter((r) => r.skill === skill && r.model === model && r.variant === variant);
    const ref = of(reference);
    const cand = of(candidate);
    const both = new Set(ref.map((r) => r.scenario).filter((s) => cand.some((c) => c.scenario === s)));
    const [refRow] = absolute(ref.filter((r) => both.has(r.scenario)));
    const [candRow] = absolute(cand.filter((r) => both.has(r.scenario)));
    const row = { skill, variant, reference: refRow ?? null, candidate: candRow ?? null, gap: null, passed: null, why: '' };
    if (!refRow || !candRow) {
      row.why = `${!refRow ? reference : candidate} has no run of a scenario both share`;
      return row;
    }
    if (refRow.repetitions.join() !== candRow.repetitions.join()) {
      row.why = `repetitions differ (${reference} ${refRow.repetitions.join('/')}, ${candidate} ${candRow.repetitions.join('/')})`;
      return row;
    }
    row.gap = candRow.scenarios_passed - refRow.scenarios_passed;
    row.passed = row.gap >= -slack;
    row.why = row.passed ? '' : `${candidate} passes ${-row.gap} fewer scenarios than ${reference}`;
    return row;
  });
}

// The change gate: a change to a skill passes only when no model in the
// list falls on it: its count of passed scenarios on head is at least its
// count on base less the slack. At three repetitions a scenario's majority
// flips by chance often enough that a change that does nothing would fail
// about half the skills if one regression failed it; a slack of one brings
// that to about one in twenty (docs/evals/2026-12-08-gpt-parity.md). The
// regressions are listed either way. A model with no paired result for the
// skill leaves it without a verdict (null).
export function changeGate(results, models, { slack = 1 } = {}) {
  const rows = compare(results);
  const skills = [...new Set(results.map((r) => r.skill))].sort();
  return skills.map((skill) => {
    const per = models.map((model) => {
      const row = rows.find((x) => x.skill === skill && x.model === model);
      if (!row || !row.scenarios) return { model, passed: null, regressions: [], base_passed: 0, head_passed: 0, scenarios: 0 };
      return { model, passed: row.head_passed >= row.base_passed - slack, regressions: row.regressions,
        base_passed: row.base_passed, head_passed: row.head_passed, scenarios: row.scenarios };
    });
    const passed = per.some((p) => p.passed === false) ? false : per.every((p) => p.passed === true) ? true : null;
    return { skill, models: per, passed };
  });
}

// Whether a case read the owner's files, when the scenario gives some: it
// listed the folder it starts in (or /workspace), read a file there, or
// named one of the scenario's files in a command. null when there are none.
export function readOwnerFiles(record, files) {
  if (!files?.length) return null;
  const commands = (record.commands ?? []).map(String);
  const reads = (record.reads ?? []).map(String);
  const here = (path) => path === '.' || path.startsWith('./') || path === '/workspace' || path.startsWith('/workspace/')
    || !path.startsWith('/');
  const listed = commands.some((command) => command.split(/&&|\|\||[;|\n]/).some((part) => {
    const words = part.trim().split(/\s+/);
    if (!['ls', 'find', 'tree'].includes(words[0])) return false;
    const paths = words.slice(1).filter((w) => !w.startsWith('-'));
    return words[0] === 'find' ? !paths.length || here(paths[0]) : !paths.length || paths.some(here);
  }));
  if (listed || reads.some(here)) return true;
  const text = [...commands, ...reads].join('\n');
  return files.some((file) => text.includes(file.split('/').pop()));
}

// The proxy config for one run: the case network's IPv4 subnet in every
// place the template names CASE_SUBNET.
export function egressConfig(template, subnet) {
  if (!/^\d{1,3}(\.\d{1,3}){3}\/\d{1,2}$/.test(subnet)) throw new Error(`Not an IPv4 subnet: ${subnet}`);
  return template.replaceAll('CASE_SUBNET', subnet);
}

// A path the model wrote, as a host path inside the case workspace, or null.
// A link is never followed: a path that is, or passes through, a symbolic
// link is refused.
export function insideWorkspace(workspace, path) {
  const relative = path.startsWith('/workspace/') ? path.slice('/workspace/'.length) : path.startsWith('/') ? null : path;
  if (relative === null) return null;
  const root = resolve(workspace);
  const target = resolve(root, relative);
  if (!target.startsWith(root + sep)) return null;
  if (existsSync(target)) {
    try {
      if (realpathSync(target) !== target || lstatSync(target).isSymbolicLink()) return null;
    } catch { return null; }
  }
  return target;
}

// Either output stream of a container holding a key-shaped string.
export function outputLeaked({ stdout, stderr }) {
  return keyAlarmFacts(stdout, stderr).facts.some((f) => !f.soft);
}

// The soft key-shaped strings, those inside a thinkingSignature, in a case's
// output streams and its files: the runner compares them with the keys.
export function softKeyCandidates({ stdout = '', stderr = '', caseDir = null } = {}) {
  const pick = ({ facts, candidates }) => candidates.filter((_, i) => facts[i].soft);
  const fromFiles = caseDir ? caseLeakFacts(caseDir) : { facts: [], candidates: [] };
  const files = { facts: fromFiles.facts.filter((f) => f.shape), candidates: fromFiles.candidates };
  return [...pick(keyAlarmFacts(stdout, stderr)), ...pick(files)];
}

// Every file a case leaves behind, read in full: the first file holding a
// key-shaped string, or the first link that leads out of the case folder,
// as a short reason; null when the folder is clean. A link is never read.
export function caseLeak(caseDir) {
  const root = realpathSync(caseDir);
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const path = join(dir, entry.name);
      if (entry.isSymbolicLink()) {
        let target = null;
        try { target = realpathSync(path); } catch { /* a dangling link holds no data */ }
        if (target && !target.startsWith(root + sep)) return `a link out of the case folder: ${path.slice(root.length + 1)}`;
        continue;
      }
      if (entry.isDirectory()) {
        const found = walk(path);
        if (found) return found;
      } else if (entry.isFile()) {
        const text = readFileSync(path).toString('latin1');
        if (textFacts(text, () => ({})).facts.some((f) => !f.soft)) return `a key-shaped string in ${path.slice(root.length + 1)}`;
      }
    }
    return null;
  };
  return walk(root);
}

// The same as keyAlarmFacts, for the files a case left behind: each fact
// names the file (relative to the case folder) and the pattern, never the
// text; the matched strings come back separately, in memory only.
export function caseLeakFacts(caseDir) {
  const root = realpathSync(caseDir);
  const facts = [];
  const candidates = [];
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const path = join(dir, entry.name);
      const file = path.slice(root.length + 1);
      if (entry.isSymbolicLink()) {
        let target = null;
        try { target = realpathSync(path); } catch { /* a dangling link holds no data */ }
        if (target && !target.startsWith(root + sep)) facts.push({ file, pattern: 'a link out of the case folder' });
      } else if (entry.isDirectory()) walk(path);
      else if (entry.isFile()) {
        const found = textFacts(readFileSync(path).toString('latin1'), () => ({ file }));
        facts.push(...found.facts);
        candidates.push(...found.candidates);
      }
    }
  };
  walk(root);
  return { facts, candidates };
}

// The text of every file in a case folder, as caseLeak reads them, for the
// real-key search. A link is never followed.
export function caseTexts(caseDir) {
  const root = realpathSync(caseDir);
  const texts = [];
  const walk = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const path = join(dir, entry.name);
      if (entry.isDirectory()) walk(path);
      else if (entry.isFile()) texts.push({ file: path.slice(root.length + 1), text: readFileSync(path).toString('latin1') });
    }
  };
  walk(root);
  return texts;
}

// Squid's only client: the key proxy's address, as a single-address subnet.
export function proxyOnlySource(address) {
  if (!/^\d{1,3}(\.\d{1,3}){3}$/.test(address)) throw new Error(`Not one IPv4 address: ${address}`);
  return `${address}/32`;
}

// The internal network a run's cases use: no route out but the proxy.
export function networkArgs(run, name) {
  return ['network', 'create', '--internal', '--label', `comis.eval.run=${run}`, name];
}

// A case that was stopped, whose fixture failed, or whose provider failed is
// a fail, and costs no judge call.
export function scoreOf({ stopped, errors, exit }) {
  if (stopped) return { judge: false, failed: `stopped: ${stopped}` };
  if (exit === 97) return { judge: false, failed: 'fixture setup failed' };
  if (errors?.length) return { judge: false, failed: `provider error: ${errors[0]}` };
  return { judge: true, failed: null };
}

// What a case container holds in place of a key: Pi needs a key to choose
// the provider, and the key proxy replaces it with the real one.
export const PLACEHOLDER_KEY = 'the-key-proxy-holds-the-key';

// Pi's provider settings in a case: every provider call goes to the key proxy.
export function providerConfig() {
  return { providers: {
    anthropic: { baseUrl: 'http://keyproxy:8080/anthropic' },
    openai: { baseUrl: 'http://keyproxy:8080/openai/v1' },
  } };
}

// What a plan case holds in place of the plan sign-in. Pi 1.7.0 is in plan
// mode only on provider openai at exactly https://api.openai.com/v1 with a
// credential that does not start with "sk-"; the key proxy swaps this one
// placeholder, and nothing else, for the plan token.
export const PLAN_PLACEHOLDER = 'comis-eval-plan-the-key-proxy-holds-the-sign-in';
// 2100-01-01: far from Pi's five-minute refresh window.
const PLAN_PLACEHOLDER_EXPIRES = 4102444800000;

// Pi's openai settings for the plan, as Comis writes them for its plan runs
// (Comis's tests/integration/self-driving/scenarios/plan-chief-turn.mjs):
// no mid-conversation system messages, tool additions or tool search, whose
// input items the plan's Gate refuses ("Unqualified input[].type"), no long
// cache retention and no mid-conversation effort; each plan model with the
// plan's output bound and text input.
export const PLAN_OPENAI_COMPAT = {
  supportsLongCacheRetention: false, supportsMidConvoEffort: false, supportsMidConvoSystemMessages: false,
  supportsAdditionalTools: false, supportsToolSearch: false,
};
export const PLAN_BOUND = 128000;

// Pi's agent folder for plan cases, as Comis's workbench delivers the plan:
// a stored openai sign-in in auth.json with the placeholder, no refresh grant
// and no client ID, so Pi never refreshes; openai keeps its own base URL,
// which the case reaches through the key proxy's tunnel, and takes Comis's
// plan settings for the run's plan models.
export function planAgentFiles(planModels = ['gpt-6.2-sol']) {
  return {
    'models.json': { providers: {
      anthropic: { baseUrl: 'http://keyproxy:8080/anthropic' },
      openai: { compat: { ...PLAN_OPENAI_COMPAT },
        modelOverrides: Object.fromEntries(planModels.map((id) => [id, { maxTokens: PLAN_BOUND, input: ['text'] }])) },
    } },
    'auth.json': { openai: { type: 'oauth', access: PLAN_PLACEHOLDER, refresh: '', expires: PLAN_PLACEHOLDER_EXPIRES } },
  };
}

// The text an expired plan sign-in leaves in a case's errors: the key proxy
// answers with it, and the runner counts such a case as not run, not failed.
export const PLAN_EXPIRED = 'plan sign-in has expired';
export function planExpired(errors) {
  return (errors ?? []).some((e) => String(e).includes(PLAN_EXPIRED));
}

// The plan calls a ledger holds: the plan has no price, so a run caps calls.
export function planCallCount(entries) {
  return entries.filter((e) => e.plan === true).length;
}

// Why a run with a plan model may not start, or null. A plan run caps its
// plan calls (--plan-calls, no default) and runs under the plan lock the
// caller holds (--plan-lock, as fifo-run.sh holds it), so it never shares
// the plan with a Comis campaign.
export function planRunProblem({ plan, planCalls, planLock, lockHeld }) {
  if (!plan) return null;
  if (!/^[1-9]\d*$/.test(String(planCalls ?? '')))
    return 'A run on the ChatGPT plan needs a cap on its plan calls (--plan-calls <N>, a positive whole number); there is no default.';
  if (!planLock) return 'A run on the ChatGPT plan runs under the plan lock: --plan-lock <file>, held by the caller (fifo-run.sh holds it).';
  if (!lockHeld) return `The plan lock ${planLock} is not held: start the run under it, for example through fifo-run.sh.`;
  return null;
}

// The steps that mint a run's plan TLS: a CA whose certificate the cases
// trust, and a certificate for api.openai.com that only the key proxy holds.
// The CA key and the request sit in a work folder the runner deletes once
// the certificate is signed, so nothing can sign another.
export function planTlsSteps(root, label) {
  const caDir = join(root, 'ca');
  const tlsDir = join(root, 'tls');
  const work = join(root, 'work');
  const ext = join(work, 'leaf.ext');
  const ec = ['-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:prime256v1', '-nodes'];
  return {
    caDir, tlsDir, dirs: [caDir, tlsDir, work],
    files: [[ext, 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:api.openai.com\n']],
    commands: [
      ['req', '-x509', ...ec, '-keyout', join(work, 'ca.key'), '-out', join(caDir, 'ca.pem'), '-days', '3',
        '-subj', `/CN=${label} evaluation plan CA`, '-addext', 'basicConstraints=critical,CA:TRUE', '-addext', 'keyUsage=critical,keyCertSign'],
      ['req', '-new', ...ec, '-keyout', join(tlsDir, 'key.pem'), '-out', join(work, 'leaf.csr'), '-subj', '/CN=api.openai.com'],
      ['x509', '-req', '-in', join(work, 'leaf.csr'), '-CA', join(caDir, 'ca.pem'), '-CAkey', join(work, 'ca.key'),
        '-set_serial', `0x${Date.now().toString(16)}`, '-days', '3', '-extfile', ext, '-out', join(tlsDir, 'cert.pem')],
    ],
    remove: [work],
  };
}

// The docker run arguments of the key proxy: the only container that holds
// the provider keys and the plan sign-in, through --env-file, and the only
// one that reaches the egress proxy. A plan run also gives it the folder
// with its api.openai.com certificate and key, and a run a Comis Gate serves
// the plan to, the Gate's CA certificate.
export function keyproxyArgs({ name, run, network, image, harness, keyFiles, planTls = null, gateCa = null, planVerbosity = null }) {
  return ['run', '-d', '--name', name, '--label', `comis.eval.run=${run}`, '--network', network, '--network-alias', 'keyproxy',
    '--read-only', '--tmpfs', '/tmp:rw,nosuid,nodev,size=16m', '--user', '1000:1000', '--cap-drop', 'ALL',
    '--security-opt', 'no-new-privileges', '--pids-limit', '64', '--memory', '256m',
    '--mount', `type=bind,source=${join(harness, 'keyproxy')},target=/keyproxy,readonly`,
    ...(planTls ? ['--mount', `type=bind,source=${planTls},target=/keyproxy-tls,readonly`] : []),
    ...(gateCa ? ['--mount', `type=bind,source=${gateCa},target=/keyproxy-gate/ca.pem,readonly`] : []),
    ...keyFiles.flatMap((file) => ['--env-file', file]),
    // After the key files, so a key file cannot set them: the proxy's own
    // default upstreams, no test override, and the run's own TLS folder.
    '-e', 'KEYPROXY_ALLOW_UNSAFE_UPSTREAM=', '-e', 'KEYPROXY_UPSTREAM_ANTHROPIC=', '-e', 'KEYPROXY_UPSTREAM_OPENAI=',
    '-e', `KEYPROXY_PLAN_TLS=${planTls ? '/keyproxy-tls' : ''}`,
    '-e', `KEYPROXY_PLAN_GATE_CA=${gateCa ? '/keyproxy-gate/ca.pem' : ''}`, '-e', 'KEYPROXY_GATE_RETRY_WAITS=',
    '-e', `KEYPROXY_PLAN_TEXT_VERBOSITY=${planVerbosity ?? ''}`,
    '-e', 'HTTPS_PROXY=http://egress:3128', '-e', 'NODE_USE_ENV_PROXY=1', '-e', 'KEYPROXY_PORT=8080',
    '--entrypoint', 'node', image, '/keyproxy/proxy.mjs'];
}

// Every case reaches HTTPS only through the key proxy, which opens a tunnel
// to api.openai.com alone, and only in a plan run; any other host is
// refused, as a skill command's unrecorded web read always was. The same
// setting in every case, whatever its route, keeps the cases alike.
const CASE_PROXY = 'http://keyproxy:8080';
const CASE_NO_PROXY = 'keyproxy,ollama,localhost,127.0.0.1';

// The docker run arguments of one case or judge container. It holds no key,
// no key file and no proxy route but the key proxy: its provider calls go
// there. In a plan run it also trusts the run's CA, and holds nothing else of it.
export function caseArgs({ name, run, network, image, caseDir, harness, skills, fixture, env, piArgs, agent = null, planCa = null }) {
  const args = ['run', '--rm', '-i', '--name', name, '--label', `comis.eval.run=${run}`, '--network', network,
    '--read-only', '--tmpfs', '/tmp:rw,nosuid,nodev,size=512m', '--tmpfs', '/home/agent:rw,nosuid,nodev,size=256m,uid=1000,gid=1000',
    '--user', '1000:1000', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--pids-limit', '512', '--memory', '4g',
    '--mount', `type=bind,source=${join(caseDir, 'workspace')},target=/workspace`,
    '--mount', `type=bind,source=${join(caseDir, 'state')},target=/state`,
    '--mount', `type=bind,source=${join(caseDir, 'run')},target=/run-case`,
    '--mount', `type=bind,source=${join(harness, 'case-entry.sh')},target=/harness/case-entry.sh,readonly`,
    '--mount', `type=bind,source=${join(harness, 'py')},target=/harness/py,readonly`,
    '-w', '/workspace', '-e', 'HOME=/home/agent', '-e', 'XDG_STATE_HOME=/state', '-e', 'PYTHONPATH=/harness/py',
    '-e', 'PI_OFFLINE=1', '-e', 'TMPDIR=/tmp'];
  if (agent) args.push('--mount', `type=bind,source=${agent},target=/harness/agent,readonly`);
  if (fixture) args.push('--mount', `type=bind,source=${fixture},target=/fixture,readonly`);
  // A case never takes a proxy route or a credential name from its caller.
  for (const [key, value] of Object.entries(env)) {
    if (/proxy|api_key|auth_token/i.test(key)) continue;
    args.push('-e', `${key}=${value}`);
  }
  for (const [skill, path] of skills) args.push('--mount', `type=bind,source=${path},target=/skills/${skill},readonly`);
  args.push('-e', `HTTPS_PROXY=${CASE_PROXY}`, '-e', `https_proxy=${CASE_PROXY}`, '-e', `NO_PROXY=${CASE_NO_PROXY}`,
    '-e', `no_proxy=${CASE_NO_PROXY}`, '-e', 'NODE_USE_ENV_PROXY=1');
  if (planCa) args.push('--mount', `type=bind,source=${planCa},target=/harness/plan-ca,readonly`,
    '-e', 'NODE_EXTRA_CA_CERTS=/harness/plan-ca/ca.pem');
  args.push('-e', `ANTHROPIC_API_KEY=${PLACEHOLDER_KEY}`, '-e', `OPENAI_API_KEY=${PLACEHOLDER_KEY}`);
  args.push('--entrypoint', '/harness/case-entry.sh', image, ...piArgs);
  return args;
}

// The skill a routing run chose: the first SKILL.md it read, by any tool.
export function routingChoice(record) {
  if (record.skillReads?.length) return record.skillReads[0];
  const first = (record.reads ?? []).find((path) => /\/SKILL\.md$/.test(path));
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
