#!/usr/bin/env node
// Checks a judge, or a judge panel, against the builder's verdicts, per
// family of the model under test.
//
//   node evals/harness/calibrate.mjs --builder <verdicts.jsonl> <rejudge out folder>...
//
// The builder writes a verdict on each whole case before the judges run:
// one JSON line per case, {"case": ..., "passed": true|false, "at": <ISO time>},
// and a verdict changed after the judges ran also carries "correction": <why>.
// Each out folder is a --rejudge run of the same records. The calibration
// set holds records of every panel family (Claude and GPT), at least ten
// each. The panel, and each of its judges, must agree with the builder on at
// least 9 of 10 records of every family. Prints Markdown for docs/evals/ and
// exits 1 when any family misses the bar.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { agreementByFamily, builderVerdicts, calibrated, familyOf, CALIBRATION_BAR, PANEL_FAMILIES } from './lib.mjs';

const HARNESS = dirname(fileURLToPath(import.meta.url));
const { values, positionals } = parseArgs({ options: { builder: { type: 'string' } }, allowPositionals: true });
if (!values.builder || !positionals.length) {
  process.stderr.write('usage: node evals/harness/calibrate.mjs --builder <verdicts.jsonl> <rejudge out folder>...\n');
  process.exit(2);
}
const lines = (path) => readFileSync(path, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
const table = JSON.parse(readFileSync(join(HARNESS, 'models.json'), 'utf8')).models;
const entries = lines(values.builder);
const percent = (n) => `${(100 * n).toFixed(0)}%`;
const out = [];
let ok = true;
for (const folder of positionals) {
  const meta = JSON.parse(readFileSync(join(folder, 'run.json'), 'utf8'));
  const judges = meta.judges ?? (meta.judge ? [meta.judge] : []);
  const { verdicts, refused, corrections } = builderVerdicts(entries, meta.started);
  const rows = lines(join(folder, 'results.jsonl')).filter((r) => r.kind === 'behavior' && verdicts.has(r.case));
  const family = (row) => familyOf({ id: row.model, ...(table[row.model] ?? {}) });
  const pairsOf = (verdictOf) => rows.filter((r) => typeof verdictOf(r) === 'boolean')
    .map((r) => ({ case: r.case, family: family(r), builder: verdicts.get(r.case), judge: verdictOf(r) }));
  const sets = [[judges.length > 1 ? `panel ${judges.join(' + ')}` : judges[0] ?? 'none', (r) => r.passed]];
  if (judges.length > 1) for (const id of judges) sets.push([id, (r) => r.by_judge?.[id]]);
  out.push(`### Calibration of round ${meta.round}`, '',
    `Bar: at least ${CALIBRATION_BAR.records} records and ${percent(CALIBRATION_BAR.agree)} agreement on each of ${PANEL_FAMILIES.join(' and ')}.`, '',
    '| Judge | Family | Records | Agree | Rate | Meets | Disagreements |', '| --- | --- | ---: | ---: | ---: | --- | --- |');
  for (const [label, verdictOf] of sets) {
    const by = agreementByFamily(pairsOf(verdictOf));
    for (const name of [...new Set([...PANEL_FAMILIES, ...Object.keys(by)])]) {
      const e = by[name] ?? { records: 0, agree: 0, rate: 0, meets: false, disagreements: [] };
      out.push(`| ${label} | ${name} | ${e.records} | ${e.agree} | ${percent(e.rate)} | ${e.meets ? 'yes' : '**no**'} | ${e.disagreements.join(', ') || 'none'} |`);
    }
    if (!calibrated(by)) ok = false;
  }
  out.push('');
  if (corrections.length) out.push(`Builder verdicts corrected after the judges ran: ${corrections.map((c) => `${c.case} (${c.correction})`).join('; ')}.`, '');
  if (refused.length) out.push(`Builder verdicts not counted, written after the judges ran with no correction reason, or undated: ${refused.map((c) => c.case).join(', ')}.`, '');
}
out.push(ok ? 'Calibrated on every family.' : 'Not calibrated: a family misses the bar.');
process.stdout.write(out.join('\n') + '\n');
process.exit(ok ? 0 : 1);
