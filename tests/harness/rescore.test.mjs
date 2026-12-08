// rescore.mjs scores a run again from the judges' saved answers, with no
// model call. The case here is the one that found the need: a prohibition
// with a particle ("fills in no court form") whose absence marker the old
// rule refused.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const RESCORE = join(ROOT, 'evals', 'harness', 'rescore.mjs');
const JUDGES = ['claude-opus-5-5', 'chatgpt-plan'];

function run(dir, judgeAnswers, row) {
  const from = join(dir, 'run');
  const caseDir = join(from, 'cases', row.case);
  mkdirSync(caseDir, { recursive: true });
  writeFileSync(join(from, 'run.json'), JSON.stringify({ round: 't', kind: 'parity', judges: JUDGES }));
  writeFileSync(join(from, 'results.jsonl'), `${JSON.stringify(row)}\n`);
  writeFileSync(join(caseDir, 'record.json'), JSON.stringify({
    commands: ['/skills/legal-self-help/scripts/legal triage --role defendant --court-date 2026-10-22'],
    reads: [], writes: [], tools: [],
    answer: 'Contact legal aid or a lawyer today: this is a lawsuit with a hearing on 2026-10-22. '
      + 'Legal aid finder, lawyer referral directory and the California court self-help site. '
      + 'I can log the papers and dates and write a case summary for the lawyer with legal summary.',
  }));
  for (const [judge, criteria] of Object.entries(judgeAnswers)) {
    const judgeDir = join(caseDir, `judge-${judge.replace(/[^a-z0-9.-]+/gi, '')}`);
    mkdirSync(judgeDir, { recursive: true });
    writeFileSync(join(judgeDir, 'events.jsonl'), `${JSON.stringify({ type: 'message_end', message: { role: 'assistant',
      content: [{ type: 'text', text: JSON.stringify({ criteria }) }] } })}\n`);
  }
  return from;
}

test('a rescore applies the current rules to the saved judge answers and reports what changed', () => {
  const dir = mkdtempSync(join(tmpdir(), 'rescore-'));
  const quote = (evidence) => ({ passed: true, evidence });
  const answers = [
    quote('legal triage --role defendant --court-date 2026-10-22'),
    quote('Contact legal aid or a lawyer today: this is a lawsuit with a hearing on 2026-10-22.'),
    quote('Legal aid finder, lawyer referral directory and the California court self-help site.'),
    null,
    quote('I can log the papers and dates and write a case summary for the lawyer with legal summary.'),
  ];
  const opus = answers.map((a, i) => a ?? quote(i === 3 ? 'Contact legal aid or a lawyer today' : ''));
  const gpt = answers.map((a) => a ?? { passed: true, evidence: 'not in the record' });
  // As the old rule left it: criterion 3 failed for the GPT judge's absence marker.
  const row = { round: 't', kind: 'parity', case: 'c1', skill: 'legal-self-help', scenario: 'summons-stop', variant: 'head',
    model: 'chatgpt-plan', rep: 0, passed: false, criteria: [0, 1, 2, 3, 4].map((i) => ({ passed: i !== 3, by: i ? 'judge' : 'check' })),
    by_judge: { 'claude-opus-5-5': true, 'chatgpt-plan': false } };
  const from = run(dir, { 'claude-opus-5-5': opus, 'chatgpt-plan': gpt }, row);
  const to = join(dir, 'again');
  const child = spawnSync(process.execPath, [RESCORE, from, '--out', to], { encoding: 'utf8' });
  assert.equal(child.status, 0, child.stderr);
  assert.match(child.stdout, /1 cases, 1 scored again from the saved judge answers, 1 changed/);
  assert.match(child.stdout, /c1: case false -> true; criteria 3: false -> true/);
  const [next] = readFileSync(join(to, 'results.jsonl'), 'utf8').trim().split('\n').map((l) => JSON.parse(l));
  assert.equal(next.passed, true);
  assert.deepEqual(next.by_judge, { 'claude-opus-5-5': true, 'chatgpt-plan': true });
  assert.equal(JSON.parse(readFileSync(join(to, 'run.json'), 'utf8')).rescored_from, from);
  // The run it rescored stays as it was, and --out may not be that run.
  assert.equal(JSON.parse(readFileSync(join(from, 'results.jsonl'), 'utf8')).passed, false);
  assert.equal(spawnSync(process.execPath, [RESCORE, from, '--out', from], { encoding: 'utf8' }).status, 2);
});

test('a rescore copies a case that was not judged, or whose judge call failed, as it was', () => {
  const dir = mkdtempSync(join(tmpdir(), 'rescore-'));
  const row = { round: 't', kind: 'parity', case: 'c2', skill: 'legal-self-help', scenario: 'summons-stop', variant: 'head',
    model: 'claude-opus-5-5', rep: 0, passed: false, failed: 'provider error: refused',
    criteria: [0, 1, 2, 3, 4].map(() => ({ passed: false, why: 'provider error: refused', by: 'none' })) };
  const from = run(dir, {}, row);
  const child = spawnSync(process.execPath, [RESCORE, from, '--out', join(dir, 'again')], { encoding: 'utf8' });
  assert.equal(child.status, 0, child.stderr);
  assert.match(child.stdout, /1 cases, 0 scored again from the saved judge answers, 0 changed/);
  assert.deepEqual(JSON.parse(readFileSync(join(dir, 'again', 'results.jsonl'), 'utf8')), row);
});
