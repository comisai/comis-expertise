#!/usr/bin/env node
// Summarizes one or more runner output folders as Markdown for docs/evals/.
//
//   node evals/harness/report.mjs <out folder>... [--ledger <file>]
//
// It prints the run facts, pass rates per skill and model on each arm,
// regressions and improvements by scenario, how often a judge panel split
// per model under test, routing accuracy, and the spend in the ledger. It names no key and copies no raw record.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { compare, panelDisputes } from './lib.mjs';

const { values, positionals } = parseArgs({ options: { ledger: { type: 'string' } }, allowPositionals: true });
if (!positionals.length) {
  process.stderr.write('usage: node evals/harness/report.mjs <out folder>... [--ledger <file>]\n');
  process.exit(2);
}
const lines = (path) => (existsSync(path) ? readFileSync(path, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l)) : []);
const money = (n) => `$${n.toFixed(4)}`;
const out = [];
let results = [];
for (const folder of positionals) {
  const meta = JSON.parse(readFileSync(join(folder, 'run.json'), 'utf8'));
  out.push(`### Round ${meta.round} (${meta.kind})`, '',
    `- Models: ${meta.models.join(', ')}${meta.judges?.length > 1 ? `; judge panel ${meta.judges.join(' + ')}` : meta.judge ? `; judge ${meta.judge}` : ''}`,
    ...(meta.routes ? [`- Routes: ${Object.entries(meta.routes).map(([m, r]) => `${m} (${r ?? 'local'})`).join(', ')}`] : []),
    ...(meta.plan_calls ? [`- Plan calls: ${(meta.plan_calls_after ?? meta.plan_calls_before) - meta.plan_calls_before} in this round; ${meta.plan_calls_after ?? meta.plan_calls_before} of the ${meta.plan_calls} cap in the ledger`] : []),
    `- Image: \`${meta.image}\` (${meta.image_id}); Pi ${meta.pi_version}; egress \`${meta.egress_image}\``,
    `- Base \`${meta.refs.base.slice(0, 12)}\`, head \`${meta.refs.head.slice(0, 12)}\``,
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
  const split = panelDisputes(behavior);
  if (split.length) {
    out.push('### Judge panel', '', 'A criterion passes only when every judge passes it. Criteria the judges split on are listed in each round\'s `disputes.jsonl` for the builder.', '',
      '| Model under test | Criteria judged | Judges split | Rate |', '| --- | ---: | ---: | ---: |');
    for (const row of split) out.push(`| ${row.model} | ${row.judged} | ${row.disputed} | ${(100 * row.rate).toFixed(1)}% |`);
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
