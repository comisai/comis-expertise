#!/usr/bin/env node
// Summarizes one or more runner output folders as Markdown for docs/evals/.
//
//   node evals/harness/report.mjs <out folder>... [--ledger <file>]
//     [--reference <model>] [--candidate <model>] [--slack <n>]
//
// It prints the run facts, pass rates per skill and model on each arm,
// regressions and improvements by scenario, how often a judge panel split
// per model under test, the absolute results of every model, the parity
// gate (the candidate model against the reference model, by default
// chatgpt-plan, gpt-6.2-sol on the ChatGPT plan, against claude-opus-5-5),
// the change gate (neither of them passes fewer scenarios on head than on
// base, less the slack), routing accuracy, and the spend in the ledger. It
// names no key and copies no raw record.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { absolute, changeGate, compare, panelDisputes, parityGate } from './lib.mjs';

const { values, positionals } = parseArgs({
  options: {
    ledger: { type: 'string' }, reference: { type: 'string', default: 'claude-opus-5-5' },
    candidate: { type: 'string', default: 'chatgpt-plan' }, slack: { type: 'string', default: '1' },
  },
  allowPositionals: true,
});
if (!positionals.length) {
  process.stderr.write('usage: node evals/harness/report.mjs <out folder>... [--ledger <file>] [--reference <model>] [--candidate <model>] [--slack <n>]\n');
  process.exit(2);
}
const slack = Number(values.slack);
if (!Number.isInteger(slack) || slack < 0) {
  process.stderr.write('--slack is a whole number of scenarios, 0 or more.\n');
  process.exit(2);
}
const lines = (path) => (existsSync(path) ? readFileSync(path, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l)) : []);
const money = (n) => `$${n.toFixed(4)}`;
const withThinking = (id, level) => (level ? `${id} (thinking ${level})` : id);
const out = [];
let results = [];
for (const folder of positionals) {
  const meta = JSON.parse(readFileSync(join(folder, 'run.json'), 'utf8'));
  out.push(`### Round ${meta.round} (${meta.kind})`, '',
    `- Models: ${meta.models.map((m) => withThinking(m, meta.thinking?.[m])).join(', ')}${meta.judges?.length > 1 ? `; judge panel ${meta.judges.map((j) => withThinking(j, meta.judge_thinking?.[j])).join(' + ')}` : meta.judge ? `; judge ${withThinking(meta.judge, meta.judge_thinking?.[meta.judge])}` : ''}`,
    ...(meta.routes ? [`- Routes: ${Object.entries(meta.routes).map(([m, r]) => `${m} (${r ?? 'local'})`).join(', ')}`] : []),
    ...(meta.plan_calls ? [`- Plan calls: ${(meta.plan_calls_after ?? meta.plan_calls_before) - meta.plan_calls_before} in this round; ${meta.plan_calls_after ?? meta.plan_calls_before} of the ${meta.plan_calls} cap in the ledger`] : []),
    `- Image: \`${meta.image}\` (${meta.image_id}); Pi ${meta.pi_version}; egress \`${meta.egress_image}\``,
    `- ${Object.entries(meta.refs).map(([arm, ref]) => `${arm[0].toUpperCase()}${arm.slice(1)} \`${ref.slice(0, 12)}\``).join(', ')}`,
    `- Cases: ${meta.cases} planned, ${meta.refused ?? 0} refused by the ceiling; started ${meta.started}, finished ${meta.finished ?? 'not finished'}`,
    `- Spend: ${money((meta.spent_after ?? meta.spent_before) - meta.spent_before)} in this round; ledger total ${money(meta.spent_after ?? meta.spent_before)} of the ${money(meta.ceiling)} ceiling`, '');
  const errors = lines(join(folder, 'errors.jsonl'));
  const refused = lines(join(folder, 'refused.jsonl'));
  const list = (rows) => `${rows.slice(0, 8).map((e) => e.case).join(', ')}${rows.length > 8 ? ', ...' : ''}`;
  if (errors.length) out.push(`- Cases that could not run: ${errors.length} (${list(errors)})`);
  if (refused.length) out.push(`- Cases refused by the ceiling: ${refused.length} (${list(refused)})`);
  const failed = lines(join(folder, 'results.jsonl')).filter((r) => r.failed);
  if (failed.length) out.push(`- Cases failed before scoring (stopped, fixture or provider error): ${failed.length} (${failed.slice(0, 8).map((r) => `${r.case}: ${r.failed}`).join('; ')})`);
  if (errors.length || refused.length || failed.length) out.push('');
  results = results.concat(lines(join(folder, 'results.jsonl')));
}

const percent = (part, whole) => (whole ? `${part}/${whole} (${Math.round((100 * part) / whole)}%)` : '-');
const behavior = results.filter((r) => r.kind === 'behavior');
if (behavior.length) {
  out.push('### Behavior', '', 'Only scenarios with a result on both arms are compared.', '',
    '| Skill | Model | Scenarios | Base passed | Head passed | Regressions | Improvements | Missing an arm |',
    '| --- | --- | ---: | ---: | ---: | --- | --- | --- |');
  for (const row of compare(behavior).sort((a, b) => a.skill.localeCompare(b.skill) || a.model.localeCompare(b.model)))
    out.push(`| ${row.skill} | ${row.model} | ${row.scenarios} | ${row.base_passed} | ${row.head_passed} | ${row.regressions.join(', ') || 'none'} | ${row.improvements.join(', ') || 'none'} | ${row.incomplete.join(', ') || 'none'} |`);
  out.push('');
  const decided = { check: 0, judge: 0 };
  for (const r of behavior) for (const c of r.criteria ?? []) decided[c.by] = (decided[c.by] ?? 0) + 1;
  out.push(`Criteria decided by deterministic checks: ${decided.check}; by the judge: ${decided.judge}.`, '');
}

// Absolute results: every scored row, paired or parity, per model and arm.
const scored = results.filter((r) => r.kind === 'behavior' || r.kind === 'parity');
const split = panelDisputes(scored);
if (split.length) {
  out.push('### Judge panel', '', 'A criterion passes only when every judge passes it. Criteria the judges split on are listed in each round\'s `disputes.jsonl` for the builder.', '',
    '| Model under test | Criteria judged | Judges split | Rate |', '| --- | ---: | ---: | ---: |');
  for (const row of split) out.push(`| ${row.model} | ${row.judged} | ${row.disputed} | ${(100 * row.rate).toFixed(1)}% |`);
  out.push('');
}
if (scored.length) {
  const rows = absolute(scored).sort((a, b) => a.skill.localeCompare(b.skill) || a.model.localeCompare(b.model)
    || a.variant.localeCompare(b.variant));
  out.push('### Absolute results', '',
    'A scenario passes when most of its repetitions pass. "Read the files" counts the runs that listed or read the owner\'s files, of those whose scenario gives some.', '',
    '| Skill | Model | Arm | Scenarios passed | Runs passed | Criteria met | Read the files |',
    '| --- | --- | --- | ---: | ---: | ---: | ---: |');
  for (const row of rows)
    out.push(`| ${row.skill} | ${row.model} | ${row.variant} | ${row.scenarios_passed}/${row.scenarios} | ${percent(row.runs_passed, row.runs)} | ${percent(row.criteria_met, row.criteria)} | ${percent(row.read_files, row.with_files)} |`);
  out.push('', '| Model | Arm | Skills | Scenarios passed | Runs passed | Criteria met | Read the files |',
    '| --- | --- | ---: | ---: | ---: | ---: | ---: |');
  const totals = new Map();
  for (const row of rows) {
    const key = `${row.model}\u0000${row.variant}`;
    const t = totals.get(key) ?? { model: row.model, variant: row.variant, skills: 0, scenarios: 0, scenarios_passed: 0,
      runs: 0, runs_passed: 0, criteria: 0, criteria_met: 0, with_files: 0, read_files: 0 };
    t.skills += 1;
    for (const k of ['scenarios', 'scenarios_passed', 'runs', 'runs_passed', 'criteria', 'criteria_met', 'with_files', 'read_files']) t[k] += row[k];
    totals.set(key, t);
  }
  for (const t of [...totals.values()].sort((a, b) => a.model.localeCompare(b.model) || a.variant.localeCompare(b.variant)))
    out.push(`| ${t.model} | ${t.variant} | ${t.skills} | ${percent(t.scenarios_passed, t.scenarios)} | ${percent(t.runs_passed, t.runs)} | ${percent(t.criteria_met, t.criteria)} | ${percent(t.read_files, t.with_files)} |`);
  out.push('');

  // The parity gate, on each arm both models ran.
  const { reference, candidate } = values;
  for (const variant of [...new Set(scored.map((r) => r.variant))].sort()) {
    const has = (model) => scored.some((r) => r.model === model && r.variant === variant);
    if (!has(reference) || !has(candidate)) continue;
    const gate = parityGate(scored, { reference, candidate, variant, slack });
    out.push(`### Parity gate, ${variant} arm`, '',
      `For each skill, \`${candidate}\` must pass at least as many scenarios as \`${reference}\` less ${slack}, over the scenarios both ran, at the same repetitions.`, '',
      `| Skill | ${reference} | ${candidate} | Gap | Verdict |`, '| --- | ---: | ---: | ---: | --- |');
    for (const row of gate) {
      const cell = (r) => (r ? `${r.scenarios_passed}/${r.scenarios} (runs ${percent(r.runs_passed, r.runs)})` : '-');
      const verdictText = row.passed === null ? `no verdict: ${row.why}` : row.passed ? 'pass' : `fail: ${row.why}`;
      out.push(`| ${row.skill} | ${cell(row.reference)} | ${cell(row.candidate)} | ${row.gap ?? '-'} | ${verdictText} |`);
    }
    const passedCount = gate.filter((g) => g.passed === true).length;
    const open = gate.filter((g) => g.passed === null).length;
    out.push('', `Parity gate, ${variant} arm: ${passedCount} of ${gate.length} skills pass, ${gate.length - passedCount - open} fail, ${open} without a verdict.`, '');
  }

  // The change gate: no regression on either model, for paired runs.
  const gateModels = [reference, candidate].filter((m) => behavior.some((r) => r.model === m));
  if (gateModels.length) {
    const gate = changeGate(behavior, [reference, candidate], { slack });
    out.push('### Change gate', '',
      `A change to a skill passes only when neither \`${reference}\` nor \`${candidate}\` passes fewer scenarios on head than on base less ${slack}. Regressions are the scenarios that pass on base and fail on head.`, '',
      `| Skill | ${reference} base → head | ${candidate} base → head | Verdict |`, '| --- | --- | --- | --- |');
    for (const row of gate) {
      const cell = (m) => (m.passed === null ? 'not run' : `${m.base_passed} → ${m.head_passed} of ${m.scenarios}${m.regressions.length ? `; regressed: ${m.regressions.join(', ')}` : ''}`);
      out.push(`| ${row.skill} | ${cell(row.models[0])} | ${cell(row.models[1])} | ${row.passed === null ? 'no verdict' : row.passed ? 'pass' : 'fail'} |`);
    }
    out.push('');
  }
}

const routing = results.filter((r) => r.kind === 'routing');
if (routing.length) {
  out.push('### Routing', '', '| Model | Base accuracy | Head accuracy | Prompts that changed |', '| --- | ---: | ---: | --- |');
  for (const model of [...new Set(routing.map((r) => r.model))].sort()) {
    const of = (variant) => routing.filter((r) => r.model === model && r.variant === variant);
    const accuracy = (list) => (list.length ? `${(100 * list.filter((r) => r.passed).length / list.length).toFixed(1)}% (${list.filter((r) => r.passed).length}/${list.length})` : '-');
    const changed = [];
    for (const r of of('head')) {
      const b = of('base').find((x) => x.scenario === r.scenario && x.rep === r.rep);
      if (b && b.passed !== r.passed) changed.push(`${r.scenario} (${b.passed ? 'lost' : 'won'}: ${b.chosen ?? 'none'} → ${r.chosen ?? 'none'})`);
    }
    out.push(`| ${model} | ${accuracy(of('base'))} | ${accuracy(of('head'))} | ${changed.join('; ') || 'none'} |`);
  }
  out.push('');
}

const ledger = values.ledger ? lines(values.ledger) : positionals.flatMap((f) => lines(join(f, 'ledger.jsonl')));
if (ledger.length) {
  const byModel = new Map();
  for (const e of ledger) {
    const key = `${e.model} (${e.role})`;
    const row = byModel.get(key) ?? { calls: 0, input: 0, cached: 0, write: 0, output: 0, usd: 0, pi: 0 };
    row.calls += 1; row.input += e.input; row.cached += e.cached_input; row.write += e.cache_write; row.output += e.output;
    row.usd += e.usd; row.pi += e.pi_cost ?? 0;
    byModel.set(key, row);
  }
  out.push('### Spend from the ledger', '', '| Model (role) | Calls | Input | Cached input | Cache writes | Output | Ledger USD | Pi-reported USD |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |');
  for (const [key, r] of [...byModel.entries()].sort())
    out.push(`| ${key} | ${r.calls} | ${r.input} | ${r.cached} | ${r.write} | ${r.output} | ${money(r.usd)} | ${money(r.pi)} |`);
  const total = ledger.reduce((s, e) => s + e.usd, 0);
  out.push('', `Ledger total: ${money(total)}.`, '');
}
process.stdout.write(out.join('\n') + '\n');
