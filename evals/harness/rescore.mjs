#!/usr/bin/env node
// Scores the cases of an earlier behavior or parity run again from the
// judges' saved answers, with the harness's current rules. No model is
// called and nothing is spent: use it when a scoring rule changes (what
// passes as a quote, what the absence marker may pass).
//
//   node evals/harness/rescore.mjs <out folder> --out <new folder>
//
// It reads each scored case's record.json and each judge's events.jsonl,
// parses every judge's answer again, merges the panel and applies the
// scenario's checks, as run.mjs does. The criteria come from evals/ in this
// checkout; a case whose scenario now has another number of criteria is
// refused. Cases that were not judged (stopped, failed, or decided by checks
// alone) and cases whose judge call failed are copied as they were. It
// writes results.jsonl and run.json (with rescored_from) to the new folder
// and prints every case whose verdict changed.
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { mergePanel, needsJudge, parseEvents, parseJudge, runChecks, verdict } from './lib.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const { values, positionals } = parseArgs({ options: { out: { type: 'string' } }, allowPositionals: true });
if (positionals.length !== 1 || !values.out) {
  process.stderr.write('usage: node evals/harness/rescore.mjs <out folder> --out <new folder>\n');
  process.exit(2);
}
const from = resolve(positionals[0]);
const to = resolve(values.out);
if (to === from) {
  process.stderr.write('--out must be a new folder: the run it rescores stays as it was.\n');
  process.exit(2);
}
const meta = JSON.parse(readFileSync(join(from, 'run.json'), 'utf8'));
const judges = meta.judges ?? (meta.judge ? [meta.judge] : []);
const scenarios = new Map();
for (const file of readdirSync(join(ROOT, 'evals')).filter((f) => f.endsWith('.json') && f !== 'routing.json')) {
  const data = JSON.parse(readFileSync(join(ROOT, 'evals', file), 'utf8'));
  for (const s of data.scenarios) scenarios.set(`${data.skill}/${s.id}`, s);
}
const judgeDir = (caseDir, judge) => join(caseDir, judges.length > 1 ? `judge-${judge.replace(/[^a-z0-9.-]+/gi, '')}` : 'judge');

const rows = readFileSync(join(from, 'results.jsonl'), 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
const out = [];
const changed = [];
let rescored = 0;
for (const row of rows) {
  const scenario = scenarios.get(`${row.skill}/${row.scenario}`);
  const caseDir = join(from, 'cases', row.case);
  const judged = (row.kind === 'behavior' || row.kind === 'parity') && !row.failed && judges.length && scenario
    && needsJudge(scenario.passes_when.length, scenario.checks ?? [])
    && !row.judge_stopped && !(row.judge_errors ?? []).length
    && judges.every((j) => existsSync(join(judgeDir(caseDir, j), 'events.jsonl')));
  if (!judged) {
    out.push(row);
    continue;
  }
  if (row.criteria.length !== scenario.passes_when.length) {
    process.stderr.write(`${row.case}: the scenario now has ${scenario.passes_when.length} criteria, the run had ${row.criteria.length}; refused.\n`);
    process.exit(1);
  }
  const record = JSON.parse(readFileSync(join(caseDir, 'record.json'), 'utf8'));
  const criteria = scenario.passes_when;
  const checks = runChecks(scenario.checks ?? [], record);
  const panel = judges.map((judge) => {
    const answer = parseEvents(readFileSync(join(judgeDir(caseDir, judge), 'events.jsonl'), 'utf8')).answer;
    return { judge, failed_call: false, criteria: parseJudge(answer, criteria.length, record, criteria) };
  });
  const merged = mergePanel(panel, criteria.length);
  const result = verdict(criteria.length, checks, merged.criteria);
  const next = { ...row, passed: result.passed, criteria: result.criteria, rescored: true };
  if (judges.length > 1) next.by_judge = Object.fromEntries(panel.map((p) => [p.judge, verdict(criteria.length, checks, p.criteria).passed]));
  rescored += 1;
  const flips = result.criteria.map((c, i) => (c.passed !== row.criteria[i]?.passed ? `${i}: ${row.criteria[i]?.passed} -> ${c.passed}` : null)).filter(Boolean);
  if (flips.length || next.passed !== row.passed) changed.push(`${row.case}: case ${row.passed} -> ${next.passed}; criteria ${flips.join(', ') || 'unchanged'}`);
  out.push(next);
}
mkdirSync(to, { recursive: true });
writeFileSync(join(to, 'run.json'), JSON.stringify({ ...meta, rescored_from: from, rescored_at: new Date().toISOString() }, null, 1));
writeFileSync(join(to, 'results.jsonl'), out.map((r) => JSON.stringify(r)).join('\n') + (out.length ? '\n' : ''));
process.stdout.write(`${rows.length} cases, ${rescored} scored again from the saved judge answers, ${changed.length} changed\n`);
for (const line of changed) process.stdout.write(`  ${line}\n`);
