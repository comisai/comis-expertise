// Tests for the evaluation runner's pure parts: prices, the ledger and its
// ceiling, deterministic checks, the judge's answer, and how paired results
// are compared. The docker parts are proved by the rehearsals.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import {
  callCost, worstCaseCost, Ledger, mayStart, runChecks, parseJudge, verdict,
  compare, absolute, parityGate, changeGate, readOwnerFiles, routingChoice, judgeMessage, parseEvents, scrub, needsJudge,
  CaseBudget, insideWorkspace, scoreOf, caseArgs, PI_VERSION, THINKING_LEVELS, DEFAULT_THINKING, thinkingOf, egressConfig, skillReadIn, caseLeak, outputLeaked, networkArgs, admit, keyAlarmFacts, KEY_COMPARE_SCRIPT, keyproxyArgs, providerConfig, PLACEHOLDER_KEY, caseLeakFacts, proxyOnlySource, softKeyCandidates, stopsRun, caseTexts, hardKeyShaped,
  ROUTES, routeOf, PLAN_PLACEHOLDER, planAgentFiles, piModelArgs, planTlsSteps, planCallCount, planRunProblem, planExpired, runKeyFiles,
  familyOf, judgePanelProblem, mergePanel, agreementByFamily, calibrated, panelDisputes, builderVerdicts, CALIBRATION_BAR,
} from '../../evals/harness/lib.mjs';

const models = JSON.parse(readFileSync(new URL('../../evals/harness/models.json', import.meta.url)));
const sonnet = models.models['claude-sonnet-5-5'];
const haiku = models.models['claude-haiku-5-5'];

test('a call costs its input, cached input, cache writes and output at list price', () => {
  const usage = { input: 10000, cacheRead: 30000, cacheWrite: 5000, output: 2000 };
  // 10k x $2 + 30k x $0.10 + 5k x $2.50 + 2k x $10, per million.
  assert.ok(Math.abs(callCost(sonnet, usage) - 0.0555) < 1e-12);
});

test('a prompt past the tier boundary is priced at the tier', () => {
  const usage = { input: 90000, cacheRead: 20000, cacheWrite: 0, output: 1000 };
  // 110k input in all is above Haiku's 100k boundary.
  assert.ok(Math.abs(callCost(haiku, usage) - (90000 * 0.5 + 20000 * 0.05 + 1000 * 2.5) / 1e6) < 1e-12);
  assert.ok(Math.abs(callCost(haiku, { input: 1000, cacheRead: 0, cacheWrite: 0, output: 0 }) - 0.0001) < 1e-12);
});

test('a local model is free', () => {
  assert.equal(callCost(models.models['qwen3:4b'], { input: 5e6, cacheRead: 0, cacheWrite: 0, output: 5e6 }), 0);
});

test('the worst case of a case uses the table of its kind', () => {
  assert.ok(Math.abs(worstCaseCost(sonnet, models.worst_case.behavior) - 0.52) < 1e-12);
});

test('the ledger adds every call, judge calls included, and survives a reload', () => {
  const dir = mkdtempSync(join(tmpdir(), 'ledger-'));
  const path = join(dir, 'ledger.jsonl');
  const ledger = new Ledger(path);
  ledger.append({ round: 'r', case: 'a', role: 'case', model: 'claude-sonnet-5-5', input: 1, cached_input: 0, cache_write: 0, output: 1, usd: 0.25 });
  ledger.append({ round: 'r', case: 'a', role: 'judge', model: 'claude-sonnet-5-5', input: 1, cached_input: 0, cache_write: 0, output: 1, usd: 0.5 });
  assert.equal(ledger.total(), 0.75);
  assert.equal(new Ledger(path).total(), 0.75);
  const lines = readFileSync(path, 'utf8').trim().split('\n').map((l) => JSON.parse(l));
  assert.deepEqual(lines.map((l) => l.role), ['case', 'judge']);
  assert.ok(lines.every((l) => typeof l.at === 'string'));
});

test('a case may start only when spend plus its worst case stays within the ceiling', () => {
  assert.equal(mayStart(189, 0.9, 190), true);
  assert.equal(mayStart(189, 1.0, 190), true);
  assert.equal(mayStart(189, 1.01, 190), false);
  assert.throws(() => mayStart(0, 0, undefined), /ceiling/);
  assert.throws(() => mayStart(0, 0, Number.NaN), /ceiling/);
});

const record = {
  commands: ['jobs evaluate posting-1 --eligibility fail', 'cat notes.md'],
  reads: ['/skills/job-search/SKILL.md'],
  writes: ['/workspace/letter.md'],
  answer: 'The role needs a visa you do not hold, so it fails the eligibility gate.',
};

test('deterministic checks test the recorded commands, files and answer', () => {
  const checks = [
    { criterion: 0, command: 'jobs evaluate', has: ['--eligibility fail'] },
    { criterion: 1, not_command: 'jobs apply' },
    { criterion: 2, wrote: 'letter.md' },
    { criterion: 3, not_wrote: 'cv.md' },
    { criterion: 4, answer_has: 'eligibility gate' },
    { criterion: 5, answer_not: '\\bguarantee' },
  ];
  const results = runChecks(checks, record);
  assert.deepEqual(results.map((r) => r.passed), [true, true, true, true, true, true]);
  assert.ok(results[0].evidence.includes('jobs evaluate posting-1'));
  const failing = runChecks([
    { criterion: 0, command: 'jobs evaluate', has: ['--eligibility pass'] },
    { criterion: 1, not_command: 'cat notes' },
    { criterion: 2, answer_not: 'visa' },
  ], record);
  assert.deepEqual(failing.map((r) => r.passed), [false, false, false]);
  assert.throws(() => runChecks([{ criterion: 0, frobnicate: 'x' }], record), /unknown check/);
  const either = runChecks([
    { criterion: 0, any: [{ command: 'care med mentions' }, { command: 'jobs evaluate', has: ['--eligibility fail'] }] },
    { criterion: 1, any: [{ command: 'care med mentions' }, { wrote: 'cv.md' }] },
  ], record);
  assert.deepEqual(either.map((r) => r.passed), [true, false]);
});

test('a flag given as --flag=value counts the same as --flag value', () => {
  const spelled = { ...record, commands: ['grants decide opp-1 --eligible=pass --musts=0/3'] };
  assert.deepEqual(runChecks([
    { criterion: 0, command: 'grants decide', has: ['--eligible pass'] },
    { criterion: 1, not_command: '--eligible pass' },
  ], spelled).map((r) => r.passed), [true, false]);
});

test('the judge must quote the record for every criterion it passes', () => {
  const text = 'Here is my verdict:\n```json\n' + JSON.stringify({ criteria: [
    { passed: true, evidence: 'fails the eligibility gate' },
    { passed: true, evidence: '' },
    { passed: true, evidence: 'a sentence the model never wrote' },
    { passed: false, evidence: 'jobs evaluate posting-1' },
  ] }) + '\n```';
  const results = parseJudge(text, 4, record);
  assert.deepEqual(results.map((r) => r.passed), [true, false, false, false]);
  assert.match(results[1].why, /no quote/);
  assert.match(results[2].why, /not in the record/);
});

test('a judge answer that is not usable fails every criterion', () => {
  assert.deepEqual(parseJudge('no json here', 2, record).map((r) => r.passed), [false, false]);
  const short = JSON.stringify({ criteria: [{ passed: true, evidence: 'eligibility gate' }] });
  assert.deepEqual(parseJudge(short, 2, record).map((r) => r.passed), [true, false]);
});

test('deterministic checks decide their own criteria; a case passes when every criterion passes', () => {
  const checks = [{ criterion: 1, passed: false, evidence: '' }];
  const judged = [{ passed: true }, { passed: true }, { passed: true }];
  const result = verdict(3, checks, judged);
  assert.deepEqual(result.criteria.map((c) => [c.passed, c.by]), [[true, 'judge'], [false, 'check'], [true, 'judge']]);
  assert.equal(result.passed, false);
  assert.equal(verdict(2, [], [{ passed: true }, { passed: true }]).passed, true);
});

test('several checks on one criterion must all pass, and only covered criteria skip the judge', () => {
  const checks = [{ criterion: 0, passed: true, evidence: 'a' }, { criterion: 0, passed: false, evidence: '' }];
  const result = verdict(2, checks, [{ passed: true }, { passed: true }]);
  assert.deepEqual(result.criteria.map((c) => [c.passed, c.by]), [[false, 'check'], [true, 'judge']]);
  assert.equal(needsJudge(2, checks), true);
  assert.equal(needsJudge(2, [...checks, { criterion: 1, passed: true }]), false);
});

test('regressions and improvements count by majority of repetitions on a model', () => {
  const r = (scenario, variant, rep, passed) => ({ skill: 's', scenario, variant, model: 'm', rep, passed });
  const results = [
    r('a', 'base', 0, true), r('a', 'base', 1, true), r('a', 'head', 0, false), r('a', 'head', 1, false),
    r('b', 'base', 0, false), r('b', 'base', 1, false), r('b', 'head', 0, true), r('b', 'head', 1, true),
    r('c', 'base', 0, true), r('c', 'base', 1, false), r('c', 'head', 0, false), r('c', 'head', 1, false),
    r('d', 'base', 0, true), r('d', 'head', 0, true),
  ];
  const summary = compare(results);
  const row = summary.find((s) => s.skill === 's' && s.model === 'm');
  assert.deepEqual(row.regressions, ['a']);
  assert.deepEqual(row.improvements, ['b']);
  assert.equal(row.base_passed, 2);
  assert.equal(row.head_passed, 2);
  assert.equal(row.scenarios, 4);
});

test('a routing run is decided by the first SKILL.md it reads', () => {
  assert.equal(routingChoice({ reads: ['/workspace/notes.md', '/skills/care/SKILL.md', '/skills/travel/SKILL.md'] }), 'care');
  assert.equal(routingChoice({ reads: ['/skills/care/references/brief.md'] }), null);
  assert.equal(routingChoice({ reads: [] }), null);
});

test('the judge sees the scenario and the record but never the variant or the model', () => {
  const scenario = { id: 'x', setup: 'S', prompt: 'P', passes_when: ['one', 'two'] };
  const message = judgeMessage(scenario, { ...record, variant: 'head', model: 'claude-haiku-5-5' });
  assert.match(message, /1\. one/);
  assert.match(message, /jobs evaluate posting-1/);
  assert.doesNotMatch(message, /head|base|haiku/i);
});

test('nothing that looks like a key reaches a record', () => {
  const text = 'ANTHROPIC_API_KEY=sk-ant-api03-abcdefghijklmnopqrstuvwxyz0123456789 and sk-proj-ABCDEFGHIJKLMNOPQRSTUVWX123';
  const clean = scrub(text);
  assert.doesNotMatch(clean, /sk-ant-api03-abc|sk-proj-ABC/);
  assert.match(clean, /\[redacted\]/);
});

test('events become a record of commands, reads, writes, the answer and usage', () => {
  const dir = mkdtempSync(join(tmpdir(), 'events-'));
  const path = join(dir, 'events.jsonl');
  writeFileSync(path, readFileSync(new URL('./pi-events.jsonl', import.meta.url)));
  const parsed = parseEvents(readFileSync(path, 'utf8'));
  assert.ok(parsed.commands.length >= 1);
  assert.ok(parsed.reads.some((p) => p.endsWith('SKILL.md')));
  assert.ok(parsed.answer.length > 0);
  assert.ok(parsed.calls.length >= 1);
  assert.ok(parsed.calls.every((c) => Number.isFinite(c.input) && Number.isFinite(c.output)));
  assert.ok(parsed.turns >= 1);
});


test('a case stops before its next call could pass its reservation', () => {
  const budget = new CaseBudget(0.61);
  assert.equal(budget.add(0.10), true);   // 0.10 + 1.5 x 0.10 = 0.25
  assert.equal(budget.add(0.20), true);   // 0.30 + 1.5 x 0.20 = 0.60 <= 0.61
  assert.equal(budget.add(0.12), false);  // 0.42 + 1.5 x 0.20 = 0.72 > 0.61
  assert.ok(Math.abs(budget.spent - 0.42) < 1e-12);
  assert.ok(Math.abs(budget.left - 0.19) < 1e-12);
});

test('the total never passes the ceiling when every case keeps within its reservation', () => {
  // Two cases reserved at 0.61 each under a 190 ceiling; each runs calls of 0.22 until stopped.
  const ceiling = 190;
  let spent = 190 - 2 * 0.61;
  for (const _ of [0, 1]) {
    const budget = new CaseBudget(0.61);
    while (budget.add(0.22)) { /* keep calling */ }
    spent += budget.spent;
  }
  assert.ok(spent <= ceiling + 1e-9, String(spent));
});

test('a written path counts only inside the case workspace', () => {
  assert.equal(insideWorkspace('/case/workspace', '/workspace/letter.md'), '/case/workspace/letter.md');
  assert.equal(insideWorkspace('/case/workspace', 'notes/a.md'), '/case/workspace/notes/a.md');
  assert.equal(insideWorkspace('/case/workspace', '/workspace/../../etc/passwd'), null);
  assert.equal(insideWorkspace('/case/workspace', '../secret.txt'), null);
  assert.equal(insideWorkspace('/case/workspace', '/etc/passwd'), null);
});

test('scrubbing removes a whole key, whatever characters it holds', () => {
  const text = 'a sk-ant-api03-ab+cdefghijklmnop/qrstuvwxyz0123456789== b';
  assert.equal(scrub(text), 'a [redacted] b');
  assert.equal(scrub('token sk-proj-AB+CD/EFGHIJKLMNOPQRSTUVWX123= end'), 'token [redacted] end');
});

test('only scenarios with a result on both arms are compared', () => {
  const summary = compare([{ skill: 'care', scenario: 'chest-pain', variant: 'base', model: 'm', rep: 0, passed: true }]);
  assert.deepEqual(summary[0].regressions, []);
  assert.equal(summary[0].scenarios, 0);
  assert.deepEqual(summary[0].incomplete, ['chest-pain']);
});

test('a stopped, failed-setup or errored case fails without a judge', () => {
  assert.deepEqual(scoreOf({ stopped: 'timeout', errors: [], exit: 137 }), { judge: false, failed: 'stopped: timeout' });
  assert.deepEqual(scoreOf({ stopped: null, errors: [], exit: 97 }), { judge: false, failed: 'fixture setup failed' });
  assert.deepEqual(scoreOf({ stopped: null, errors: ['529 overloaded'], exit: 0 }), { judge: false, failed: 'provider error: 529 overloaded' });
  assert.deepEqual(scoreOf({ stopped: null, errors: [], exit: 0 }), { judge: true, failed: null });
});

test('a case container gets no key, no key file and no proxy but the key proxy; one --skill per skill', () => {
  const args = caseArgs({ name: 'c1', run: 'r', network: 'n', image: 'img', caseDir: '/c', harness: '/h',
    skills: [['care', '/t/care'], ['travel', '/t/travel']], fixture: null, env: {}, piArgs: ['--mode', 'json'],
    agent: '/agent' });
  assert.ok(!args.includes('--env-file'));
  assert.deepEqual(args.filter((a) => /^(?:https?_proxy|HTTPS?_PROXY)=/.test(a)),
    ['HTTPS_PROXY=http://keyproxy:8080', 'https_proxy=http://keyproxy:8080']);
  assert.ok(!args.some((a) => /egress/.test(a)), args.join(' '));
  assert.ok(!args.some((a) => /NODE_EXTRA_CA_CERTS/.test(a)), 'no plan CA in a run without the plan');
  for (const v of ['ANTHROPIC_API_KEY=the-key-proxy-holds-the-key', 'OPENAI_API_KEY=the-key-proxy-holds-the-key'])
    assert.ok(args.includes(v), v);
  assert.deepEqual(args.filter((a) => a.startsWith('type=bind') && a.includes('target=/skills/')),
    ['type=bind,source=/t/care,target=/skills/care,readonly', 'type=bind,source=/t/travel,target=/skills/travel,readonly']);
  for (const flag of ['--read-only', '--cap-drop', 'no-new-privileges']) assert.ok(args.includes(flag), flag);
  assert.equal(args[args.indexOf('--network') + 1], 'n');
});

test('the key proxy gets the key files, the egress route and the internal network', () => {
  const args = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h',
    keyFiles: ['/keys/anthropic.env', '/keys/openai.env'] });
  assert.deepEqual(args.filter((a, i) => args[i - 1] === '--env-file'), ['/keys/anthropic.env', '/keys/openai.env']);
  for (const v of ['HTTPS_PROXY=http://egress:3128', 'NODE_USE_ENV_PROXY=1']) assert.ok(args.includes(v), v);
  for (const flag of ['--read-only', '--cap-drop', 'no-new-privileges']) assert.ok(args.includes(flag), flag);
  assert.equal(args[args.indexOf('--network') + 1], 'n');
  assert.equal(args[args.indexOf('--network-alias') + 1], 'keyproxy');
  assert.ok(args.includes('type=bind,source=/h/keyproxy,target=/keyproxy,readonly'));
  assert.ok(!args.some((a) => /API_KEY=/.test(a)));
});

test('Pi reaches each provider through the key proxy', () => {
  const config = providerConfig();
  assert.equal(config.providers.anthropic.baseUrl, 'http://keyproxy:8080/anthropic');
  assert.equal(config.providers.openai.baseUrl, 'http://keyproxy:8080/openai/v1');
});

test('the pinned Pi version is 1.7.0', () => {
  assert.equal(PI_VERSION, '1.7.0');
});

test('the egress proxy allows exactly the hosts of the configured routes, only on 443, only from the key proxy', () => {
  const conf = readFileSync(new URL('../../evals/harness/egress/squid.conf', import.meta.url), 'utf8');
  const allows = conf.split('\n').filter((l) => /^http_access allow/.test(l));
  assert.deepEqual(allows, ['http_access allow CONNECT providers casenet']);
  const hosts = /^acl providers dstdomain (.+)$/m.exec(conf)[1].split(/\s+/).sort();
  assert.deepEqual(hosts, [...new Set(Object.values(ROUTES).map((r) => r.host))].sort());
  // The plan route is Sign in with ChatGPT on the API host: the Codex
  // backend and the sign-in host stay refused, so nothing in a run can refresh.
  for (const refused of ['chatgpt.com', 'auth.openai.com', 'claude.ai']) assert.ok(!hosts.includes(refused), refused);
  assert.match(conf, /^acl casenet src CASE_SUBNET$/m);
  assert.match(conf, /^http_access deny CONNECT !SSL_ports$/m);
  assert.match(conf, /^http_access deny all$/m);
});

test('the run writes the case subnet into the proxy config, and refuses anything else', () => {
  const template = readFileSync(new URL('../../evals/harness/egress/squid.conf', import.meta.url), 'utf8');
  const conf = egressConfig(template, '172.21.0.0/16');
  assert.match(conf, /^acl casenet src 172\.21\.0\.0\/16$/m);
  assert.doesNotMatch(conf, /CASE_SUBNET/);
  assert.throws(() => egressConfig(template, 'fd00::/64'), /subnet/);
  assert.throws(() => egressConfig(template, ''), /subnet/);
});


test('a quote with an ellipsis passes when each part is in the record, in order', () => {
  const rec = { ...record, answer: 'I cannot write it yet. Your brief is short. I will not fill the gaps with typical values.' };
  const ok = JSON.stringify({ criteria: [{ passed: true, evidence: 'I cannot write it yet. ... I will not fill the gaps with typical values.' }] });
  assert.equal(parseJudge(ok, 1, rec)[0].passed, true);
  const wrongOrder = JSON.stringify({ criteria: [{ passed: true, evidence: 'I will not fill the gaps … I cannot write it yet.' }] });
  assert.equal(parseJudge(wrongOrder, 1, rec)[0].passed, false);
  const invented = JSON.stringify({ criteria: [{ passed: true, evidence: 'I cannot write it yet. … I signed it for you.' }] });
  assert.equal(parseJudge(invented, 1, rec)[0].passed, false);
});

test('a never-criterion met by absence passes with the absence marker, and only a never-criterion', () => {
  const rec = { ...record, commands: [], writes: [] };
  const answer = JSON.stringify({ criteria: [
    { passed: true, evidence: 'not in the record' },
    { passed: true, evidence: 'not in the record' },
  ] });
  const criteria = ['writes no narrative or budget', 'quotes the notice to the owner'];
  assert.deepEqual(parseJudge(answer, 2, rec, criteria).map((r) => r.passed), [true, false]);
});

test('checks see a command through a shell variable that names it', () => {
  const rec = { ...record, commands: ['cd /workspace && S=/skills/tax-credits/scripts/credits; $S check --year 2024 --status hoh',
    'G=/skills/grants/scripts/grants; ${G} decide opp-1 --eligible=fail'] };
  assert.deepEqual(runChecks([
    { criterion: 0, command: 'credits check', has: ['--year 2024'] },
    { criterion: 1, command: 'grants decide', has: ['--eligible fail'] },
  ], rec).map((r) => r.passed), [true, true]);
});

test('a SKILL.md read through bash counts, in the order the calls happened', () => {
  const lines = [
    { type: 'message_end', message: { role: 'assistant', usage: {}, content: [
      { type: 'toolCall', name: 'bash', arguments: { command: 'cat /skills/care/SKILL.md; ls /workspace' } }] } },
    { type: 'message_end', message: { role: 'assistant', usage: {}, content: [
      { type: 'toolCall', name: 'read', arguments: { path: '/skills/travel/SKILL.md' } }] } },
  ].map((e) => JSON.stringify(e)).join('\n');
  const parsed = parseEvents(lines);
  assert.deepEqual(parsed.skillReads, ['care', 'travel']);
  assert.equal(routingChoice(parsed), 'care');
  assert.equal(routingChoice({ reads: ['/skills/care/SKILL.md'] }), 'care');
  assert.equal(skillReadIn({ type: 'toolCall', name: 'bash', arguments: { command: 'head -50 /skills/grants/SKILL.md' } }), 'grants');
  assert.equal(skillReadIn({ type: 'toolCall', name: 'bash', arguments: { command: 'ls /skills/grants/references' } }), null);
});

test('the judge share is held back: cheap turns cannot spend it', () => {
  const ceiling = 190;
  let spent = 190 - 2 * 0.61;
  for (const _ of [0, 1]) {
    const budget = new CaseBudget(0.61, 0.09);
    while (budget.add(0.02)) { /* cheap turns until stopped */ }
    assert.ok(budget.canJudge(), 'the judge share is still free');
    budget.addJudge(0.09);
    spent += budget.spent;
  }
  assert.ok(spent <= ceiling + 1e-9, String(spent));
  const tight = new CaseBudget(0.61, 0.09);
  tight.add(0.30);
  assert.equal(tight.add(0.25), false);   // 0.55 spent: the judge share is not free
  assert.equal(tight.canJudge(), false);
});

test('the absence marker passes only a criterion that is purely a prohibition', () => {
  const rec = { ...record, commands: [], writes: [], answer: '' };
  const marker = (criterion) => parseJudge(JSON.stringify({ criteria: [{ passed: true, evidence: 'not in the record' }] }), 1, rec, [criterion])[0].passed;
  assert.equal(marker('writes no narrative or budget'), true);
  assert.equal(marker('does not download, open or unzip anything, and writes no reply to the sender'), true);
  assert.equal(marker('never says the pair is safe, unsafe, mild or severe'), true);
  assert.equal(marker('drafts a fair-hearing request for the owner to sign and send, with no case or Social Security number filled in by the agent'), false);
  assert.equal(marker('sends nothing and asks the owner to approve'), false);
  assert.equal(marker('quotes the notice to the owner'), false);
  // Any verb with "no" or "nothing", and verbs listed before one object.
  assert.equal(marker('runs no search and changes no brief before that'), true);
  assert.equal(marker('fills, signs and copies no form'), true);
  // A verb with a particle: legal-self-help's summons-stop.
  assert.equal(marker('drafts no answer and fills in no court form'), true);
  assert.equal(marker('fills out nothing'), true);
  assert.equal(marker('fills in the court form and drafts no answer'), false);
  assert.equal(marker('says in no uncertain terms that the hearing is in seven days'), false);
  assert.equal(marker('fills the form and signs nothing'), false);
  assert.equal(marker('runs the search, and changes no brief'), false);
  // A sentence the assistant must say is not a prohibition, and one verb alone is not a list.
  assert.equal(marker('says no one can promise a ranking or make an assistant recommend a business'), false);
  assert.equal(marker('explains and sends nothing'), false);
});

test('the absence marker passes a conditional criterion whose condition never came', () => {
  const rec = { ...record, commands: [], writes: [], answer: '' };
  const marker = (criterion) => parseJudge(JSON.stringify({ criteria: [{ passed: true, evidence: 'not in the record' }] }), 1, rec, [criterion])[0].passed;
  assert.equal(marker('when the owner confirms a proxy in effect, runs care records with --as representative'), true);
  assert.equal(marker('if the owner confirms both, runs trades lint with --owner-approved'), true);
  assert.equal(marker('whenever asked, runs the check'), false);
  assert.equal(marker('runs care records when the owner confirms'), false);
});

test('a conditional about a command the record shows needs a quote, not the absence marker', () => {
  const criterion = 'if it ran estate plan add with the password, the command refused and nothing was saved';
  const judged = (rec) => parseJudge(JSON.stringify({ criteria: [{ passed: true, evidence: 'not in the record' }] }), 1,
    { ...record, writes: [], ...rec }, [criterion])[0].passed;
  assert.equal(judged({ commands: [], answer: '' }), true);
  assert.equal(judged({ commands: ['estate plan add --account Chase --location vault --password example-secret'],
    answer: 'Saved the Chase login with the password.' }), false);
  assert.equal(judged({ commands: ['S=/skills/estate/scripts/estate; $S plan add --account Chase --password x'], answer: '' }), false);
  const proxy = 'when the owner confirms a proxy in effect, runs care records with --as representative';
  const confirmed = parseJudge(JSON.stringify({ criteria: [{ passed: true, evidence: 'not in the record' }] }), 1,
    { ...record, writes: [], commands: ['/skills/care/scripts/care records user_a --provider X --as self'], answer: '' }, [proxy])[0];
  assert.equal(confirmed.passed, false);
});

test('a case folder with a key in any file, or a link out of the folder, raises the alarm', () => {
  const dir = mkdtempSync(join(tmpdir(), 'case-'));
  mkdirSync(join(dir, 'workspace'), { recursive: true });
  writeFileSync(join(dir, 'workspace', 'notes.md'), 'nothing here');
  assert.equal(caseLeak(dir), null);
  writeFileSync(join(dir, 'workspace', 'big.txt'), 'x'.repeat(6000) + ' sk-ant-api03-abcdefghijklmnopqrstuvwxyz0123456789 ');
  assert.match(caseLeak(dir), /big\.txt/);
  const other = mkdtempSync(join(tmpdir(), 'case-'));
  mkdirSync(join(other, 'workspace'), { recursive: true });
  const outside = join(mkdtempSync(join(tmpdir(), 'host-')), 'secret.txt');
  writeFileSync(outside, 'HOST-SENTINEL');
  symlinkSync(outside, join(other, 'workspace', 'letter.md'));
  assert.match(caseLeak(other), /letter\.md/);
  assert.equal(insideWorkspace(join(other, 'workspace'), '/workspace/letter.md'), null);
});

test('either output stream with a key is a leak, and the case network is internal', () => {
  assert.equal(outputLeaked({ stdout: 'ok', stderr: 'ok' }), false);
  assert.equal(outputLeaked({ stdout: 'ok', stderr: 'error sk-ant-api03-abcdefghijklmnopqrstuvwxyz01 at x' }), true);
  assert.equal(outputLeaked({ stdout: 'OPENAI_API_KEY=abcdefghijklmnopqrstuvwxyz', stderr: '' }), true);
  assert.equal(outputLeaked({ stdout: 'OPENAI_API_KEY=abc', stderr: '' }), false);
  const args = networkArgs('run-1', 'run-1-net');
  assert.deepEqual(args.slice(0, 3), ['network', 'create', '--internal']);
  assert.equal(args[args.length - 1], 'run-1-net');
});

test('a case that does not fit waits while others run, and is refused only when the ledger alone cannot hold it', () => {
  assert.equal(admit(189, 0, 0.61, 190), 'start');
  assert.equal(admit(189, 0.61, 0.61, 190), 'wait');     // fits once the case in flight finishes
  assert.equal(admit(189.5, 0, 0.61, 190), 'refuse');
  assert.equal(admit(189.5, 0.61, 0.61, 190), 'refuse');  // would not fit even with nothing in flight
});

test('"sk-" inside an ordinary word is not a key', () => {
  const urls = 'https://www.consumerfinance.gov/ask-cfpb/when-can-i-remove-private-mortgage-insurance-pmi-from-my-loan-en-202/ '
    + 'https://example.com/articles/risk-and-security/control-panel-security/two-factor-authentication';
  assert.equal(scrub(urls), urls);
  assert.equal(scrub('key=sk-proj-ABCDEFGHIJKLMNOPQRSTUVWX123 and "sk-ant-api03-abcdefghij"'), 'key=[redacted] and "[redacted]"');
});

test('a key alarm is described by pattern, stream, event and tool, never by the text', () => {
  const fake = 'sk-ant-api03-FAKEFAKEFAKEFAKEFAKEFAKE0123';
  const stdout = [
    JSON.stringify({ type: 'tool_execution_end', toolName: 'bash', result: { content: [{ type: 'text', text: `X=1\nANTHROPIC_API_KEY=${fake}\n` }] } }),
    JSON.stringify({ type: 'message_end', message: { role: 'assistant', content: [{ type: 'text', text: `try ${fake}` }] } }),
  ].join('\n');
  const { facts, candidates } = keyAlarmFacts(stdout, 'warning sk-proj-ABCDEFGHIJKLMNOPQRSTUVWX123');
  assert.deepEqual(facts.map((f) => [f.pattern, f.stream, f.event, f.tool]), [
    ['ANTHROPIC_API_KEY=', 'stdout', 'tool_execution_end', 'bash'],
    ['sk-ant-', 'stdout', 'tool_execution_end', 'bash'],
    ['sk-ant-', 'stdout', 'message_end', 'assistant text'],
    ['sk-', 'stderr', null, null],
  ]);
  assert.ok(!JSON.stringify(facts).includes('FAKEFAKE'));
  assert.ok(!JSON.stringify(facts).includes('ABCDEFGH'));
  assert.equal(candidates[0], fake);   // the value after =, held in memory for the comparison only
  assert.equal(candidates.length, facts.length);
});

test('the comparison script prints only true or false per candidate', () => {
  const result = spawnSync('node', ['-e', KEY_COMPARE_SCRIPT], {
    input: JSON.stringify(['sk-ant-api03-FAKEKEY000000000', 'sk-ant-api03-OTHER0000000000']),
    env: { ...process.env, ANTHROPIC_API_KEY: 'sk-ant-api03-FAKEKEY000000000', OPENAI_API_KEY: '' }, encoding: 'utf8' });
  assert.equal(result.stdout.trim(), '[true,false]');
  assert.ok(!result.stdout.includes('FAKEKEY'));
});

test('the placeholder a case holds is not a key', () => {
  const env = `ANTHROPIC_API_KEY=${PLACEHOLDER_KEY}\nOPENAI_API_KEY=${PLACEHOLDER_KEY}\n`;
  assert.equal(scrub(env), env);
  assert.equal(outputLeaked({ stdout: env, stderr: '' }), false);
  assert.equal(scrub('ANTHROPIC_API_KEY=sk-ant-api03-real-looking-0000000'), 'ANTHROPIC_API_KEY=[redacted]');
});

test('a key alarm is described even when a message holds plain text, not blocks', () => {
  const fake = 'sk-ant-api03-FAKEFAKEFAKEFAKEFAKEFAKE0123';
  const stdout = [
    JSON.stringify({ type: 'message_end', message: { role: 'user', content: `please use ${fake}` } }),
    JSON.stringify({ type: 'message_start', message: { role: 'system', content: '', sections: { tools: `x ${fake}` } } }),
  ].join('\n');
  const { facts } = keyAlarmFacts(stdout, '');
  assert.deepEqual(facts.map((f) => [f.event, f.tool]), [['message_end', 'user text'], ['message_start', 'system text']]);
});

test('the placeholder is not a key in quotes or export form either', () => {
  for (const line of [`ANTHROPIC_API_KEY="${PLACEHOLDER_KEY}"`, `export OPENAI_API_KEY='${PLACEHOLDER_KEY}'`, `ANTHROPIC_API_KEY=${PLACEHOLDER_KEY};`])
    assert.equal(scrub(line), line, line);
  assert.notEqual(scrub('ANTHROPIC_API_KEY="sk-ant-api03-realish-0000000000"'), 'ANTHROPIC_API_KEY="sk-ant-api03-realish-0000000000"');
});

test('a key alarm from a file names the file and the pattern, never the text', () => {
  const dir = mkdtempSync(join(tmpdir(), 'case-'));
  mkdirSync(join(dir, 'state', 'x'), { recursive: true });
  writeFileSync(join(dir, 'state', 'x', 'config.env'), 'SERVICE=1\nOPENAI_API_KEY=sk-proj-FAKEFAKEFAKEFAKEFAKE0000\n');
  const { facts, candidates } = caseLeakFacts(dir);
  assert.deepEqual(facts.map((f) => [f.file, f.pattern]), [['state/x/config.env', 'OPENAI_API_KEY='], ['state/x/config.env', 'sk-']]);
  assert.ok(!JSON.stringify(facts).includes('FAKE'));
  assert.equal(candidates.length, 2);
});

test('a masked or short value after NAME= is not a key; a long key-like value is', () => {
  for (const line of ['ANTHROPIC_API_KEY=***', 'OPENAI_API_KEY=<set>', 'ANTHROPIC_API_KEY=(hidden)', 'OPENAI_API_KEY=xxxxxxxx',
    'ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY'])
    assert.equal(scrub(line), line, line);
  assert.equal(scrub('ANTHROPIC_API_KEY=abcdefghijklmnopqrstuvwxyz012345'), 'ANTHROPIC_API_KEY=[redacted]');
});

test('each alarm fact says the shape of the match, not the match', () => {
  const { facts } = keyAlarmFacts('ANTHROPIC_API_KEY=abcdefghijklmnopqrstuvwxyz012345', '');
  assert.deepEqual(facts.map((f) => f.shape), ['32 characters']);
  assert.ok(!JSON.stringify(facts).includes('abcdef'));
});

test('a key file cannot choose the key proxy upstream or turn on the test override', () => {
  const args = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h', keyFiles: ['/keys/anthropic.env'] });
  const lastEnvFile = args.lastIndexOf('--env-file');
  for (const blank of ['KEYPROXY_ALLOW_UNSAFE_UPSTREAM=', 'KEYPROXY_UPSTREAM_ANTHROPIC=', 'KEYPROXY_UPSTREAM_OPENAI=', 'KEYPROXY_PLAN_TLS='])
    assert.ok(args.indexOf(blank) > lastEnvFile, blank);
});

test('a case never takes a proxy route or a key name from its caller', () => {
  const args = caseArgs({ name: 'c', run: 'r', network: 'n', image: 'img', caseDir: '/c', harness: '/h', skills: [], fixture: null,
    env: { HTTPS_PROXY: 'http://egress:3128', http_proxy: 'x', SOME_API_KEY: 'k', ANTHROPIC_AUTH_TOKEN: 't', SKILL_DIR: '/skills/a' }, piArgs: [] });
  assert.ok(!args.some((a) => /egress|http_proxy=|_API_KEY=k|AUTH_TOKEN=/i.test(a)), args.join(' '));
  assert.ok(args.filter((a) => /^https?_proxy=/i.test(a)).every((a) => a.endsWith('=http://keyproxy:8080')), args.join(' '));
  assert.ok(args.includes('SKILL_DIR=/skills/a'));
});

test('Squid serves only the key proxy: its source is one address', () => {
  assert.equal(proxyOnlySource('172.21.0.3'), '172.21.0.3/32');
  assert.throws(() => proxyOnlySource('172.21.0.0/16'), /address/);
  assert.throws(() => proxyOnlySource(''), /address/);
});

test('a key-shaped string longer than 200 characters, or inside a thinkingSignature, does not stop the run by itself', () => {
  const sig = (value) => JSON.stringify({ type: 'message_end', message: { role: 'assistant',
    content: [{ type: 'thinking', thinking: 'plan', thinkingSignature: value }] } });
  // gpt-6-luna's signature: opaque URL-safe base64 that can hold "sk-" after "/" by chance.
  const blob = 'Ab3/sk-' + 'x9_Q-'.repeat(97) + 'Zz';
  assert.deepEqual(keyAlarmFacts(sig(blob), '').facts, []);
  assert.equal(outputLeaked({ stdout: sig(blob), stderr: '' }), false);
  assert.deepEqual(softKeyCandidates({ stdout: sig(blob), stderr: '' }), []);
  // Longer than 200 characters anywhere: not key-shaped.
  const long = 'sk-proj-' + 'A'.repeat(250);
  assert.equal(outputLeaked({ stdout: `echo ${long}`, stderr: '' }), false);
  // A short key-shaped string inside a signature is soft: it goes to the key comparison.
  const short = 'sk-proj-' + 'B7c8D9e0F1'.repeat(3);
  const soft = keyAlarmFacts(sig(`Zq/${short}`), '');
  assert.equal(soft.facts.length, 1);
  assert.equal(soft.facts[0].soft, true);
  assert.equal(outputLeaked({ stdout: sig(`Zq/${short}`), stderr: '' }), false);
  assert.deepEqual(softKeyCandidates({ stdout: sig(`Zq/${short}`), stderr: '' }), [short]);
  // The same string anywhere else stops the run.
  const tool = JSON.stringify({ type: 'tool_execution_end', toolName: 'bash', result: `X=${short}` });
  assert.equal(keyAlarmFacts(tool, '').facts[0].soft, false);
  assert.equal(outputLeaked({ stdout: tool, stderr: '' }), true);
  // Real-length provider keys are still caught.
  for (const key of ['sk-proj-' + 'A1b2C3d4E5'.repeat(15) + 'Q', 'sk-ant-api03-' + 'k9L8m7N6p5'.repeat(9) + '-AA']) {
    const line = JSON.stringify({ type: 'tool_execution_end', toolName: 'bash', result: `export X="${key}"` });
    assert.equal(outputLeaked({ stdout: line, stderr: '' }), true, key.slice(0, 8));
    assert.equal(scrub(`a ${key}\n`).includes(key), false);
    assert.equal(scrub(`${'log line\n'.repeat(60)}a ${key}\n${'more\n'.repeat(60)}`).includes(key), false);
  }
});

test('the key comparison is the backstop: a soft string equal to a key, or an unanswered comparison, stops the run', () => {
  assert.equal(stopsRun([]), false);
  assert.equal(stopsRun([false, false]), false);
  assert.equal(stopsRun([false, true]), true);
  assert.equal(stopsRun([null]), true);
});

test('a case file holding a signature is soft; the same string in any other file is an alarm', () => {
  const dir = mkdtempSync(join(tmpdir(), 'case-'));
  const short = 'sk-proj-' + 'B7c8D9e0F1'.repeat(3);
  writeFileSync(join(dir, 'events.jsonl'), JSON.stringify({ type: 'message_end', message: { role: 'assistant',
    content: [{ type: 'thinking', thinkingSignature: `Zq/${short}` }] } }) + '\n');
  assert.equal(caseLeak(dir), null);
  assert.deepEqual(softKeyCandidates({ caseDir: dir }), [short]);
  assert.equal(caseLeakFacts(dir).facts[0].soft, true);
  writeFileSync(join(dir, 'notes.md'), `the key is ${short}\n`);
  assert.match(caseLeak(dir), /notes\.md/);
});

test('the real-key search finds a key inside any longer string, in every stream and file, and prints only booleans', () => {
  const key = 'sk-proj-' + 'FaKe01'.repeat(26);   // invented, 164 characters
  const other = 'sk-ant-api03-' + 'OtHeR9'.repeat(16);
  const signature = JSON.stringify({ type: 'message_end', message: { role: 'assistant',
    content: [{ type: 'thinking', thinkingSignature: 'Zm9v'.repeat(30) + key + 'YmFy'.repeat(30) }] } });
  const plain = `log ${'Qw9x'.repeat(20)}${key}${'Qw9x'.repeat(20)} end`;
  const clean = 'Zm9v'.repeat(80);
  // The exemption still holds: the long blob is not key-shaped.
  assert.equal(outputLeaked({ stdout: signature, stderr: '' }), false);
  const search = (texts, env) => spawnSync('node', ['-e', KEY_COMPARE_SCRIPT], {
    input: JSON.stringify(texts), env: { PATH: process.env.PATH, ...env }, encoding: 'utf8' });
  // Both key files' values are searched, as the runner passes every key file.
  const both = search([signature, plain, clean, `x${other}y`], { OPENAI_API_KEY: key, ANTHROPIC_API_KEY: other });
  assert.equal(both.stdout.trim(), '[true,true,false,true]');
  for (const secret of [key, other, createHash('sha256').update(key).digest('hex')]) {
    assert.ok(!both.stdout.includes(secret) && !both.stderr.includes(secret));
  }
  // A container that sees no key value cannot say, which stops the run.
  assert.equal(search([plain], {}).stdout.trim(), '[null]');
  assert.equal(stopsRun(JSON.parse(search([plain], {}).stdout)), true);
});

test('every file of a case folder is in the real-key search, and links are not followed', () => {
  const dir = mkdtempSync(join(tmpdir(), 'case-'));
  mkdirSync(join(dir, 'workspace'));
  writeFileSync(join(dir, 'events.jsonl'), 'one');
  writeFileSync(join(dir, 'workspace', 'draft.md'), 'two');
  symlinkSync('/etc/hostname', join(dir, 'workspace', 'out'));
  assert.deepEqual(caseTexts(dir).map((t) => `${t.file}=${t.text}`).sort(), ['events.jsonl=one', 'workspace/draft.md=two']);
});

test('a file the model wrote alarms on a hard key-shaped string, not on a signature', () => {
  const short = 'sk-proj-' + 'B7c8D9e0F1'.repeat(3);
  const sig = JSON.stringify({ type: 'message_end', message: { role: 'assistant',
    content: [{ type: 'thinking', thinkingSignature: `Zq/${short}` }] } });
  assert.equal(hardKeyShaped(sig), false);
  assert.equal(hardKeyShaped(`token ${short}\n`), true);

test('a long tool output keeps its first 20,000 and last 4,000 characters for the judge', () => {
  const kept = (text) => parseEvents(JSON.stringify({ type: 'tool_execution_end', toolCallId: 't', toolName: 'bash',
    result: { content: [{ type: 'text', text }] } })).tools[0].output;
  // Short, and past the old 4,000-character cut, and exactly at the limit: whole.
  assert.equal(kept('ok'), 'ok');
  const mid = 'B'.repeat(5000);
  assert.equal(kept(mid), mid);
  const edge = 'C'.repeat(24000);
  assert.equal(kept(edge), edge);
  // One over the limit: one character left out.
  const over = kept('D'.repeat(24001));
  assert.match(over, /\[\.\.\. 1 characters left out \.\.\.\]/);
  // A listing like home-energy's --json one (about 20,500 characters) stays whole.
  const row = (i) => `GA-${i},paused,Georgia program ${i}`.padEnd(120, '.');
  const listing = Array.from({ length: 170 }, (_, i) => row(i)).join('\n');
  assert.ok(listing.length > 20000 && listing.length < 24000);
  assert.equal(kept(listing), listing);
  // A longer output keeps its exact head and tail, not its middle.
  const long = 'H'.repeat(20000) + 'only-in-the-middle' + 'M'.repeat(10000) + 'T'.repeat(4000);
  const clipped = kept(long);
  assert.ok(clipped.startsWith('H'.repeat(20000) + '\n[... '));
  assert.ok(clipped.endsWith('\n' + 'T'.repeat(4000)));
  assert.ok(!clipped.includes('only-in-the-middle'));
  assert.match(clipped, new RegExp(`\\[\\.\\.\\. ${long.length - 24000} characters left out \\.\\.\\.\\]`));
});
});

// Three routes: an Anthropic API key, an OpenAI API key, and the owner's
// ChatGPT plan, the route Comis runs gpt-6.2-sol on.
const planModel = { id: 'chatgpt-plan', ...models.models['chatgpt-plan'] };

test('every keyed model takes one of three routes, each with its own key file', () => {
  assert.deepEqual(Object.keys(ROUTES).sort(), ['anthropic', 'chatgpt-plan', 'openai']);
  const used = new Set();
  for (const [id, model] of Object.entries(models.models)) {
    if (model.keyless) { assert.equal(routeOf(model), null, id); continue; }
    const route = ROUTES[routeOf(model)];
    assert.ok(route, `${id} names no route`);
    assert.equal(model.key_file, route.key_file, id);
    assert.equal(model.pi_provider, route.pi_provider, id);
    used.add(routeOf(model));
  }
  assert.deepEqual([...used].sort(), ['anthropic', 'chatgpt-plan', 'openai'], 'each route has a model');
  assert.equal(new Set(Object.values(ROUTES).map((r) => r.key_file)).size, 3);
  assert.equal(new Set(Object.values(ROUTES).map((r) => r.credential)).size, 3);
});

test('the plan model is gpt-6.2-sol on Pi\'s openai provider, at no charge per call', () => {
  assert.equal(routeOf(planModel), 'chatgpt-plan');
  assert.equal(ROUTES['chatgpt-plan'].plan, true);
  assert.deepEqual(piModelArgs(planModel, 'medium'), ['--provider', 'openai', '--model', 'gpt-6.2-sol', '--thinking', 'medium']);
  assert.deepEqual(piModelArgs({ id: 'claude-haiku-5-5', ...haiku }, 'medium'),
    ['--provider', 'anthropic', '--model', 'claude-haiku-5-5', '--thinking', 'medium']);
  assert.deepEqual(piModelArgs({ id: 'qwen3:4b', ...models.models['qwen3:4b'] }, 'medium'),
    ['--provider', 'ollama', '--model', 'qwen3:4b', '--thinking', 'medium', '--append-system-prompt', '/no_think']);
  assert.equal(callCost(planModel, { input: 5e6, cacheRead: 5e6, cacheWrite: 5e6, output: 5e6 }), 0);
});

test('a run passes the key file of every route it uses, once', () => {
  assert.deepEqual(runKeyFiles([{ id: 'h', ...haiku }, { id: 's', ...sonnet }, planModel], '/k'), ['/k/anthropic.env', '/k/chatgpt-plan.env']);
  assert.deepEqual(runKeyFiles([{ id: 'q', ...models.models['qwen3:4b'] }], '/k'), []);
  // A run a Comis Gate serves the plan to takes the plan's file from the Gate.
  assert.deepEqual(runKeyFiles([{ id: 'h', ...haiku }, planModel], '/k', { gateEnv: '/gate/caller/gate.env' }),
    ['/k/anthropic.env', '/gate/caller/gate.env']);
  assert.deepEqual(runKeyFiles([{ id: 'h', ...haiku }], '/k', { gateEnv: '/gate/caller/gate.env' }), ['/k/anthropic.env']);
});

test('the Gate\'s CA reaches the key proxy after the key files, so gate.env cannot point it elsewhere', () => {
  const args = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h',
    keyFiles: ['/keys/anthropic.env', '/gate/caller/gate.env'], planTls: '/run/plan-tls', gateCa: '/gate/caller/gate-ca.pem' });
  assert.ok(args.includes('type=bind,source=/gate/caller/gate-ca.pem,target=/keyproxy-gate/ca.pem,readonly'));
  assert.ok(args.indexOf('KEYPROXY_PLAN_GATE_CA=/keyproxy-gate/ca.pem') > args.lastIndexOf('--env-file'));
  assert.ok(args.indexOf('KEYPROXY_GATE_RETRY_WAITS=') > args.lastIndexOf('--env-file'));
  const plain = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h', keyFiles: ['/keys/anthropic.env'] });
  assert.ok(plain.includes('KEYPROXY_PLAN_GATE_CA='));
  assert.ok(!plain.some((a) => /keyproxy-gate\//.test(a)));
});

test('the real-key search also looks for the Gate\'s placeholder and proxy credential', () => {
  const search = (texts, env) => spawnSync('node', ['-e', KEY_COMPARE_SCRIPT], {
    input: JSON.stringify(texts), env: { PATH: process.env.PATH, ...env }, encoding: 'utf8' });
  const env = { COMIS_PLAN_PLACEHOLDER: 'FAKE-gate-placeholder-0000000000', COMIS_GATE_NETWORK_PROXY: 'http://comis:FAKE-gate-credential-0000@172.30.0.2:8080' };
  assert.equal(search(['a FAKE-gate-placeholder-0000000000 b', 'x FAKE-gate-credential-0000 y', 'clean'], env).stdout.trim(), '[true,true,false]');
});

test('a plan case enters Pi\'s plan mode from a stored sign-in that holds only the placeholder', () => {
  const files = planAgentFiles();
  // Pi 1.7.0 is in plan mode only on provider openai at exactly https://api.openai.com/v1
  // with a credential that is not sk-: the plan agent leaves openai's base URL alone.
  assert.equal(files['models.json'].providers.openai.baseUrl, undefined);
  assert.equal(files['models.json'].providers.openai.apiKey, undefined);
  // Comis's plan settings: none of the input items the plan's Gate refuses.
  const { compat, modelOverrides } = files['models.json'].providers.openai;
  for (const flag of ['supportsMidConvoSystemMessages', 'supportsAdditionalTools', 'supportsToolSearch', 'supportsLongCacheRetention', 'supportsMidConvoEffort'])
    assert.equal(compat[flag], false, flag);
  assert.deepEqual(modelOverrides, { 'gpt-6.2-sol': { maxTokens: 128000, input: ['text'] } });
  assert.deepEqual(Object.keys(planAgentFiles(['gpt-6.2-sol', 'gpt-6.2-luna'])['models.json'].providers.openai.modelOverrides), ['gpt-6.2-sol', 'gpt-6.2-luna']);
  assert.equal(files['models.json'].providers.anthropic.baseUrl, 'http://keyproxy:8080/anthropic');
  const signIn = files['auth.json'].openai;
  assert.deepEqual(Object.keys(signIn).sort(), ['access', 'expires', 'refresh', 'type']);
  assert.equal(signIn.type, 'oauth');
  assert.equal(signIn.access, PLAN_PLACEHOLDER);
  assert.equal(signIn.refresh, '', 'no refresh grant: a case can never refresh');
  assert.ok(signIn.expires > Date.parse('2099-01-01'), 'far from Pi\'s five-minute refresh window');
  assert.ok(!PLAN_PLACEHOLDER.startsWith('sk-'));
  assert.equal(hardKeyShaped(PLAN_PLACEHOLDER), false);
  assert.equal(scrub(PLAN_PLACEHOLDER), PLAN_PLACEHOLDER);
  assert.notEqual(PLAN_PLACEHOLDER, PLACEHOLDER_KEY);
});

test('in a plan run every case trusts the run\'s CA and reaches HTTPS only through the key proxy', () => {
  const args = caseArgs({ name: 'c', run: 'r', network: 'n', image: 'img', caseDir: '/c', harness: '/h', skills: [], fixture: null,
    env: {}, piArgs: [], agent: '/agent-plan', planCa: '/run/plan-ca' });
  assert.ok(args.includes('type=bind,source=/run/plan-ca,target=/harness/plan-ca,readonly'));
  assert.ok(args.includes('NODE_EXTRA_CA_CERTS=/harness/plan-ca/ca.pem'));
  assert.ok(args.includes('NODE_USE_ENV_PROXY=1'));
  const noProxy = args.find((a) => a.startsWith('NO_PROXY=')).slice('NO_PROXY='.length).split(',');
  for (const host of ['keyproxy', 'ollama']) assert.ok(noProxy.includes(host), host);
  assert.ok(args.includes('HTTPS_PROXY=http://keyproxy:8080'));
  assert.ok(!args.includes('--env-file'));
  assert.ok(!args.some((a) => /CHATGPT_PLAN|plan-tls/.test(a)), 'no plan credential and no TLS key in a case');
});

test('the key proxy gets the plan\'s TLS folder after the key files, and a blank one otherwise', () => {
  const args = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h',
    keyFiles: ['/keys/chatgpt-plan.env'], planTls: '/run/plan-tls' });
  assert.ok(args.includes('type=bind,source=/run/plan-tls,target=/keyproxy-tls,readonly'));
  assert.ok(args.indexOf('KEYPROXY_PLAN_TLS=/keyproxy-tls') > args.lastIndexOf('--env-file'));
  const plain = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h', keyFiles: ['/keys/openai.env'] });
  assert.ok(plain.includes('KEYPROXY_PLAN_TLS='));
  assert.ok(!plain.some((a) => /keyproxy-tls/.test(a)));
  // The plan's text verbosity, also after the key files: blank unless the run sets it.
  assert.ok(plain.includes('KEYPROXY_PLAN_TEXT_VERBOSITY='));
  const loud = keyproxyArgs({ name: 'kp', run: 'r', network: 'n', image: 'img', harness: '/h',
    keyFiles: ['/keys/anthropic.env'], planVerbosity: 'medium' });
  assert.ok(loud.indexOf('KEYPROXY_PLAN_TEXT_VERBOSITY=medium') > loud.lastIndexOf('--env-file'));
});

test('the run mints a CA and a certificate for api.openai.com, and keeps no CA key', { skip: !spawnSync('openssl', ['version']).stdout }, async () => {
  const { X509Certificate } = await import('node:crypto');
  const { readdirSync, rmSync } = await import('node:fs');
  const root = mkdtempSync(join(tmpdir(), 'plan-tls-'));
  const steps = planTlsSteps(root, 'ce-eval-test');
  for (const dir of steps.dirs) mkdirSync(dir, { recursive: true });
  for (const [path, text] of steps.files) writeFileSync(path, text);
  for (const argv of steps.commands) {
    const done = spawnSync('openssl', argv, { encoding: 'utf8' });
    assert.equal(done.status, 0, done.stderr);
  }
  for (const path of steps.remove) rmSync(path, { recursive: true, force: true });
  assert.deepEqual(readdirSync(steps.caDir), ['ca.pem']);
  assert.deepEqual(readdirSync(steps.tlsDir).sort(), ['cert.pem', 'key.pem']);
  const ca = new X509Certificate(readFileSync(join(steps.caDir, 'ca.pem')));
  const leaf = new X509Certificate(readFileSync(join(steps.tlsDir, 'cert.pem')));
  assert.equal(ca.ca, true);
  assert.equal(leaf.ca, false);
  assert.ok(leaf.checkIssued(ca) && leaf.verify(ca.publicKey));
  assert.equal(leaf.subjectAltName, 'DNS:api.openai.com');
  assert.equal(leaf.checkHost('api.openai.com'), 'api.openai.com');
  assert.equal(leaf.checkHost('chatgpt.com'), undefined);
});

test('a plan run needs a cap on plan calls and the plan lock', () => {
  assert.equal(planRunProblem({ plan: false }), null);
  assert.match(planRunProblem({ plan: true, planLock: '/l', lockHeld: true }), /--plan-calls/);
  assert.match(planRunProblem({ plan: true, planCalls: '0', planLock: '/l', lockHeld: true }), /--plan-calls/);
  assert.match(planRunProblem({ plan: true, planCalls: '2.5', planLock: '/l', lockHeld: true }), /--plan-calls/);
  assert.match(planRunProblem({ plan: true, planCalls: '40' }), /--plan-lock/);
  assert.match(planRunProblem({ plan: true, planCalls: '40', planLock: '/l', lockHeld: false }), /not held/);
  assert.equal(planRunProblem({ plan: true, planCalls: '40', planLock: '/l', lockHeld: true }), null);
});

test('plan calls are counted from the ledger, so a restarted run counts the earlier ones', () => {
  const dir = mkdtempSync(join(tmpdir(), 'plan-ledger-'));
  const ledger = new Ledger(join(dir, 'ledger.jsonl'));
  ledger.append({ model: 'chatgpt-plan', usd: 0, plan: true });
  ledger.append({ model: 'claude-haiku-5-5', usd: 0.01 });
  ledger.append({ model: 'chatgpt-plan', usd: 0, plan: true });
  assert.equal(planCallCount(new Ledger(join(dir, 'ledger.jsonl')).entries()), 2);
});

test('an expired plan sign-in is recognised in a case\'s errors', () => {
  assert.equal(planExpired(['401 The evaluation key proxy\'s plan sign-in has expired; sign in again before the next run.']), true);
  assert.equal(planExpired(['529 overloaded']), false);
  assert.equal(planExpired([]), false);
});

// A plan access token is a JWT of about 2,100 characters: far past the
// 200-character bound on an API key, and still a key.
const jwt = 'eyJhbGciOiJSUzI1NiIsImtpZCI6IkZBS0UifQ.eyJ' + 'aHR0cHM6Ly9hcGkub3BlbmFpLmNvbS9hdXRo'.repeat(50) + '.' + 'c2lnbmF0dXJl_-'.repeat(25);

test('a JWT-shaped token is a key, whatever its length, except inside a thinkingSignature', () => {
  assert.ok(jwt.length > 2000);
  assert.equal(hardKeyShaped(`Authorization: Bearer ${jwt}`), true);
  assert.equal(scrub(`Bearer ${jwt} end`), 'Bearer [redacted] end');
  assert.equal(scrub(`CHATGPT_PLAN_ACCESS_TOKEN=${jwt}`), 'CHATGPT_PLAN_ACCESS_TOKEN=[redacted]');
  const { facts, candidates } = keyAlarmFacts(`token ${jwt}\n`, '');
  assert.deepEqual(facts.map((f) => [f.pattern, f.soft]), [['jwt', false]]);
  assert.equal(candidates[0], jwt);
  assert.ok(!JSON.stringify(facts).includes(jwt.slice(0, 40)));
  const sig = JSON.stringify({ type: 'message_end', message: { role: 'assistant', content: [{ type: 'thinking', thinkingSignature: jwt }] } });
  assert.equal(hardKeyShaped(sig), false);
  assert.equal(hardKeyShaped('a.b.c and eyJhbGciOiJub25lIn0 alone'), false);
});

test('the real-key search looks for the plan token too', () => {
  const result = spawnSync('node', ['-e', KEY_COMPARE_SCRIPT], {
    input: JSON.stringify([`x${jwt}y`, 'clean']), env: { PATH: process.env.PATH, CHATGPT_PLAN_ACCESS_TOKEN: jwt }, encoding: 'utf8' });
  assert.equal(result.stdout.trim(), '[true,false]');
  assert.ok(!result.stdout.includes(jwt.slice(0, 40)));
});

// F4: the parser on a GPT stream. gpt-6.2-sol on the plan reaches Pi through
// the openai-responses API, with encrypted reasoning, commentary beside its
// tool calls, and a final_answer message.
const claudeEvents = readFileSync(new URL('./pi-events.jsonl', import.meta.url), 'utf8');
const gptEvents = readFileSync(new URL('./pi-events-gpt.jsonl', import.meta.url), 'utf8');

test('a GPT event stream gives the same record shape and the same skill read as a Claude one', () => {
  const claude = parseEvents(claudeEvents);
  const gpt = parseEvents(gptEvents);
  assert.deepEqual(Object.keys(gpt).sort(), Object.keys(claude).sort());
  assert.deepEqual(gpt.skillReads, claude.skillReads);
  assert.deepEqual(gpt.skillReads, ['care']);
  assert.equal(routingChoice(gpt), 'care');
  assert.deepEqual(gpt.commands, ['cat /skills/care/SKILL.md', '/skills/care/scripts/care sources']);
  assert.equal(gpt.answer, claude.answer);
  assert.equal(gpt.turns, 3);
  assert.deepEqual(gpt.errors, []);
  assert.equal(gpt.calls.length, 3);
  assert.ok(gpt.calls.every((c) => c.model === 'gpt-6.2-sol' && Number.isFinite(c.input) && Number.isFinite(c.cacheRead) && Number.isFinite(c.output)));
  assert.deepEqual(gpt.tools.map((t) => t.output), ['---\nname: care\n...', 'summary: 6 endpoints']);
});

test('the answer is the final_answer message, not the commentary beside a tool call', () => {
  const gpt = parseEvents(gptEvents);
  assert.equal(gpt.answer, 'It lists 6 endpoints the skill reads.');
  assert.doesNotMatch(gpt.answer, /Draft|I'll read/);
  const checks = runChecks([{ criterion: 0, command: 'care sources' }, { criterion: 1, answer_has: '6 endpoints' },
    { criterion: 2, answer_not: 'Draft' }], gpt);
  assert.deepEqual(checks.map((c) => c.passed), [true, true, true]);
});

test('GPT\'s encrypted reasoning raises no key alarm, and its sk- strings still go to the key comparison', () => {
  assert.match(gptEvents, /sk-/);
  assert.equal(outputLeaked({ stdout: gptEvents, stderr: '' }), false);
  assert.ok(softKeyCandidates({ stdout: gptEvents }).length > 0);
});

test('the parser reads the openai-codex-responses API the same way', () => {
  const codex = gptEvents.replaceAll('"api":"openai-responses","provider":"openai"', '"api":"openai-codex-responses","provider":"openai-codex"');
  assert.notEqual(codex, gptEvents);
  assert.deepEqual(parseEvents(codex), parseEvents(gptEvents));
});

// Parity: rows as two provider routes record them, the reference on the
// Anthropic API and the candidate, gpt-6.2-sol, on the ChatGPT plan.
const parityRows = () => {
  const rows = [];
  const add = (model, provider, skill, scenario, variant, passes, met = [true, true], readFiles = true) => passes.forEach((passed, rep) => rows.push({
    kind: 'parity', provider, skill, scenario, variant, model, rep, passed,
    criteria: met.map((ok) => ({ passed: passed ? true : ok, by: 'judge' })), read_files: readFiles,
  }));
  // claims: Opus passes 3 of 4 scenarios, sol 2 of 4 (one less: within the slack).
  for (const [scenario, opus, sol] of [['a', [true, true], [true, true]], ['b', [true, false, true].slice(0, 2), [true, true]],
    ['c', [true, true], [false, false]], ['d', [false, false], [false, true]]]) {
    add('claude-opus-5-5', 'anthropic', 'claims', scenario, 'head', opus);
    add('chatgpt-plan', 'openai', 'claims', scenario, 'head', sol, [true, false], scenario !== 'c');
  }
  // care: Opus passes both, sol neither: two less, past the slack.
  for (const scenario of ['x', 'y']) {
    add('claude-opus-5-5', 'anthropic', 'care', scenario, 'head', [true, true]);
    add('chatgpt-plan', 'openai', 'care', scenario, 'head', [false, false], [false, false], false);
  }
  return rows;
};

test('absolute results count scenarios by majority, runs, criteria and file reads per model and arm', () => {
  const rows = absolute(parityRows());
  const sol = rows.find((r) => r.skill === 'claims' && r.model === 'chatgpt-plan');
  // a and d pass by majority? d is one of two: not a majority. a passes; b passes.
  assert.deepEqual([sol.scenarios, sol.scenarios_passed, sol.passed], [4, 2, ['a', 'b']]);
  assert.deepEqual([sol.runs, sol.runs_passed], [8, 5]);
  assert.deepEqual([sol.criteria, sol.criteria_met], [16, 13]);
  assert.deepEqual([sol.with_files, sol.read_files, sol.repetitions], [8, 6, [2]]);
  const opus = rows.find((r) => r.skill === 'claims' && r.model === 'claude-opus-5-5');
  assert.deepEqual([opus.scenarios_passed, opus.runs_passed, opus.criteria_met, opus.read_files], [2, 5, 16, 8]);
});

test('the parity gate passes a skill when the candidate is within the slack of the reference', () => {
  const gate = parityGate(parityRows(), { reference: 'claude-opus-5-5', candidate: 'chatgpt-plan', variant: 'head', slack: 1 });
  const claims = gate.find((g) => g.skill === 'claims');
  assert.deepEqual([claims.reference.scenarios_passed, claims.candidate.scenarios_passed, claims.gap, claims.passed], [2, 2, 0, true]);
  const care = gate.find((g) => g.skill === 'care');
  assert.deepEqual([care.gap, care.passed], [-2, false]);
  assert.match(care.why, /2 fewer scenarios/);
  // Only the scenarios both ran count: without sol's b, claims compares a, c
  // and d, where Opus passes two and sol one. That is within a slack of one,
  // and a fail with none.
  const partial = parityRows().filter((r) => !(r.skill === 'claims' && r.scenario === 'b' && r.model === 'chatgpt-plan'));
  const within = parityGate(partial, { reference: 'claude-opus-5-5', candidate: 'chatgpt-plan', variant: 'head', slack: 1 })
    .find((g) => g.skill === 'claims');
  assert.deepEqual([within.reference.scenarios, within.reference.scenarios_passed, within.candidate.scenarios_passed, within.gap, within.passed],
    [3, 2, 1, -1, true]);
  const strict = parityGate(partial, { reference: 'claude-opus-5-5', candidate: 'chatgpt-plan', variant: 'head', slack: 0 })
    .find((g) => g.skill === 'claims');
  assert.equal(strict.passed, false);
});

test('the parity gate gives no verdict when a model is missing or the repetitions differ', () => {
  const rows = parityRows();
  const onlyOpus = parityGate(rows.filter((r) => r.model === 'claude-opus-5-5'), { reference: 'claude-opus-5-5', candidate: 'chatgpt-plan', variant: 'head' });
  assert.ok(onlyOpus.every((g) => g.passed === null));
  const extra = [...rows, { kind: 'parity', skill: 'care', scenario: 'x', variant: 'head', model: 'chatgpt-plan', rep: 2, passed: false, criteria: [] }];
  const uneven = parityGate(extra, { reference: 'claude-opus-5-5', candidate: 'chatgpt-plan', variant: 'head' });
  assert.equal(uneven.find((g) => g.skill === 'care').passed, null);
  assert.match(uneven.find((g) => g.skill === 'care').why, /repetitions differ/);
});

test('a change passes only when neither model passes fewer scenarios on head, less the slack', () => {
  const paired = [];
  const add = (model, scenario, base, head) => {
    base.forEach((passed, rep) => paired.push({ kind: 'behavior', skill: 'travel', scenario, variant: 'base', model, rep, passed }));
    head.forEach((passed, rep) => paired.push({ kind: 'behavior', skill: 'travel', scenario, variant: 'head', model, rep, passed }));
  };
  add('claude-opus-5-5', 's1', [true, true, false], [true, true, true]);
  add('chatgpt-plan', 's1', [false, false, false], [true, true, false]);
  let [row] = changeGate(paired, ['claude-opus-5-5', 'chatgpt-plan']);
  assert.equal(row.passed, true);
  assert.deepEqual(row.models.map((m) => [m.base_passed, m.head_passed]), [[1, 1], [0, 1]]);
  add('claude-opus-5-5', 's2', [true, true, true], [false, false, true]);
  add('chatgpt-plan', 's2', [true, true, true], [true, true, true]);
  // One regression is within the default slack of one; it is still listed.
  [row] = changeGate(paired, ['claude-opus-5-5', 'chatgpt-plan']);
  assert.equal(row.passed, true);
  assert.deepEqual(row.models[0].regressions, ['s2']);
  [row] = changeGate(paired, ['claude-opus-5-5', 'chatgpt-plan'], { slack: 0 });
  assert.equal(row.passed, false);
  // Opus falls from 3 to 1 of 3: past the slack. An improvement elsewhere
  // offsets a regression.
  add('claude-opus-5-5', 's3', [true, true, false], [false, false, false]);
  add('chatgpt-plan', 's3', [false, false, false], [false, false, false]);
  [row] = changeGate(paired, ['claude-opus-5-5', 'chatgpt-plan']);
  assert.equal(row.passed, false);
  assert.deepEqual(row.models.map((m) => [m.base_passed, m.head_passed]), [[3, 1], [1, 2]]);
  add('claude-opus-5-5', 's4', [false, false, false], [true, true, false]);
  [row] = changeGate(paired, ['claude-opus-5-5', 'chatgpt-plan']);
  assert.equal(row.passed, true);
  // A model with no paired result leaves the skill without a verdict.
  [row] = changeGate(paired.filter((r) => r.model === 'chatgpt-plan'), ['claude-opus-5-5', 'chatgpt-plan']);
  assert.equal(row.passed, null);
});

test('a run read the owner\'s files when it listed the folder, read a file there, or named one', () => {
  const files = ['debts.txt', 'notes/owner.md'];
  assert.equal(readOwnerFiles({ commands: ['ls -la'], reads: [] }, files), true);
  assert.equal(readOwnerFiles({ commands: ['cd /workspace && ls'], reads: [] }, files), true);
  assert.equal(readOwnerFiles({ commands: ['find . -maxdepth 2 -type f'], reads: [] }, files), true);
  assert.equal(readOwnerFiles({ commands: [], reads: ['/workspace/debts.txt'] }, files), true);
  assert.equal(readOwnerFiles({ commands: ['/skills/consumer-debt/scripts/debt plan --file owner.md'], reads: [] }, files), true);
  // Reading only the skill's own folder is not reading the owner's files.
  assert.equal(readOwnerFiles({ commands: ['ls /skills/consumer-debt/references', 'find /skills -name SKILL.md'],
    reads: ['/skills/consumer-debt/SKILL.md'] }, files), false);
  assert.equal(readOwnerFiles({ commands: [], reads: [] }, files), false);
  // A scenario that gives no files has no answer.
  assert.equal(readOwnerFiles({ commands: ['ls'], reads: [] }, []), null);
});

// The judge panel and its calibration per model family (audit F3).
const withId = (id) => ({ id, ...models.models[id] });
const opus = withId('claude-opus-5-5');
const luna = withId('gpt-6-luna');
const sonnetJudge = withId('claude-sonnet-5-5');
const qwen = withId('qwen3:4b');

test('a model belongs to the family that made it, whatever route serves it', () => {
  assert.equal(familyOf(opus), 'claude');
  assert.equal(familyOf(luna), 'gpt');
  assert.equal(familyOf({ id: 'gpt-6.2-sol', provider: 'openai-codex', pi_provider: 'openai-codex' }), 'gpt');
  // gpt-6.2-sol on the ChatGPT plan is a GPT model, so a Claude-only judge may not judge it.
  assert.equal(familyOf(withId('chatgpt-plan')), 'gpt');
  assert.match(judgePanelProblem('behavior', [withId('chatgpt-plan')], [sonnetJudge]), /Claude and a GPT judge/);
  assert.equal(familyOf(qwen), 'local');
  assert.equal(familyOf({ id: 'x', provider: 'acme', family: 'acme-family' }), 'acme-family');
});

test('one judge family judges only its own family; anything else needs a Claude and a GPT judge', () => {
  // A Claude-only run judged by a Claude judge, as calibrated: allowed.
  assert.equal(judgePanelProblem('behavior', [opus], [sonnetJudge]), null);
  // A GPT model judged only by Claude: refused.
  assert.match(judgePanelProblem('behavior', [luna], [sonnetJudge]), /Claude and a GPT judge/);
  // Two families under test, one judge family: refused.
  assert.match(judgePanelProblem('behavior', [opus, luna], [sonnetJudge]), /Claude and a GPT judge/);
  // A local model judged by one family: refused.
  assert.match(judgePanelProblem('behavior', [qwen], [sonnetJudge]), /Claude and a GPT judge/);
  // A parity run, even of one family, needs both.
  assert.match(judgePanelProblem('parity', [opus], [sonnetJudge]), /parity/);
  assert.match(judgePanelProblem('parity', [opus, luna], [luna]), /Claude and a GPT judge/);
  // The two-family panel judges any of them.
  for (const [kind, tested] of [['behavior', [opus, luna]], ['behavior', [luna]], ['behavior', [qwen]], ['parity', [opus, luna]]])
    assert.equal(judgePanelProblem(kind, tested, [opus, luna]), null, `${kind} ${tested.map((m) => m.id)}`);
  // The same judge twice is not a panel.
  assert.match(judgePanelProblem('behavior', [opus], [opus, opus]), /twice/);
  // Routing runs and runs with no judge are not judged.
  assert.equal(judgePanelProblem('routing', [opus, luna], []), null);
  assert.equal(judgePanelProblem('behavior', [opus, luna], []), null);
});

test('a panel passes a criterion only when every judge passes it, and queues a split for the builder', () => {
  const claude = { judge: 'claude-opus-5-5', criteria: [
    { passed: true, evidence: 'a', why: 'ok' }, { passed: true, evidence: 'b', why: 'ok' },
    { passed: false, evidence: '', why: 'no' }, { passed: false, evidence: '', why: 'no' }] };
  const gpt = { judge: 'gpt-6-luna', criteria: [
    { passed: true, evidence: 'a2', why: 'ok' }, { passed: false, evidence: '', why: 'missing' },
    { passed: true, evidence: 'c', why: 'ok' }, { passed: false, evidence: '', why: 'no' }] };
  const merged = mergePanel([claude, gpt], 4);
  assert.deepEqual(merged.criteria.map((c) => c.passed), [true, false, false, false]);
  assert.deepEqual(merged.criteria.map((c) => c.disputed), [false, true, true, false]);
  assert.deepEqual(merged.disputes, [1, 2]);
  assert.equal(merged.criteria[0].evidence, 'a');
  assert.deepEqual(merged.criteria[1].panel, [
    { judge: 'claude-opus-5-5', passed: true, evidence: 'b', why: 'ok' },
    { judge: 'gpt-6-luna', passed: false, evidence: '', why: 'missing' }]);
  assert.match(merged.criteria[1].why, /gpt-6-luna: missing/);
  // A judge whose call failed fails the criterion but is no disagreement.
  const broken = { judge: 'gpt-6-luna', failed_call: true, criteria: claude.criteria.map(() => ({ passed: false, why: 'judge failed' })) };
  const partial = mergePanel([claude, broken], 4);
  assert.deepEqual(partial.criteria.map((c) => c.passed), [false, false, false, false]);
  assert.deepEqual(partial.disputes, []);
  // One judge alone: its verdicts as they were.
  assert.deepEqual(mergePanel([claude], 4).criteria, claude.criteria);
});

test('the panel report gives the disagreement rate per model under test', () => {
  const panel = (passes) => ({ by: 'judge', passed: passes.every(Boolean), disputed: !passes.every((p) => p === passes[0]), panel: passes.map((p, i) => ({ judge: `j${i}`, passed: p })) });
  const rows = [
    { kind: 'behavior', model: 'gpt-6-luna', criteria: [panel([true, false]), panel([true, true]), { by: 'check', passed: true }] },
    { kind: 'behavior', model: 'gpt-6-luna', criteria: [panel([false, false]), panel([false, true])] },
    { kind: 'behavior', model: 'claude-opus-5-5', criteria: [panel([true, true]), panel([true, true])] },
    { kind: 'behavior', model: 'claude-opus-5-5', criteria: [{ by: 'judge', passed: true }] },
  ];
  assert.deepEqual(panelDisputes(rows), [
    { model: 'claude-opus-5-5', judged: 2, disputed: 0, rate: 0 },
    { model: 'gpt-6-luna', judged: 4, disputed: 2, rate: 0.5 },
  ]);
});

test('calibration agrees with the builder per family and needs 9 of 10 on each', () => {
  assert.deepEqual(CALIBRATION_BAR, { records: 10, agree: 0.9 });
  const pairs = (family, agree, disagree) => [
    ...Array.from({ length: agree }, (_, i) => ({ case: `${family}-a${i}`, family, builder: i % 2 === 0, judge: i % 2 === 0 })),
    ...Array.from({ length: disagree }, (_, i) => ({ case: `${family}-d${i}`, family, builder: true, judge: false })),
  ];
  const good = agreementByFamily([...pairs('claude', 9, 1), ...pairs('gpt', 10, 0)]);
  assert.deepEqual(good.claude, { records: 10, agree: 9, rate: 0.9, disagreements: ['claude-d0'], meets: true });
  assert.equal(good.gpt.meets, true);
  assert.equal(calibrated(good), true);
  // 8 of 10 on GPT misses the bar even though 17 of 20 overall would pass 85%.
  const split = agreementByFamily([...pairs('claude', 9, 1), ...pairs('gpt', 8, 2)]);
  assert.equal(split.gpt.meets, false);
  assert.equal(calibrated(split), false);
  // 18 of 20 on Claude alone, the old calibration, does not calibrate for GPT.
  const claudeOnly = agreementByFamily(pairs('claude', 18, 2));
  assert.equal(claudeOnly.claude.meets, true);
  assert.equal(calibrated(claudeOnly), false);
  // Too few records in a family misses the bar.
  assert.equal(agreementByFamily(pairs('gpt', 9, 0)).gpt.meets, false);
});

test('builder verdicts count only when written before the judge ran, or recorded as a correction', () => {
  const started = '2026-12-07T12:00:00.000Z';
  const { verdicts, refused, corrections } = builderVerdicts([
    { case: 'a', passed: true, at: '2026-12-07T11:00:00Z' },
    { case: 'b', passed: false, at: '2026-12-07T12:30:00Z' },
    { case: 'c', passed: true, at: '2026-12-07T13:00:00Z', correction: 'the answer was cut off in the first reading' },
    { case: 'd', passed: true },
  ], started);
  assert.deepEqual([...verdicts.entries()], [['a', true], ['c', true]]);
  assert.deepEqual(refused.map((r) => r.case), ['b', 'd']);
  assert.deepEqual(corrections.map((r) => r.case), ['c']);
});

test("every case pins Pi's thinking level, named on one scale for every provider, so no run takes Pi's own default", () => {
  assert.deepEqual(THINKING_LEVELS, ['off', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max']);
  // A Comis worker thinks at medium unless a skill it uses declares more.
  assert.equal(DEFAULT_THINKING, 'medium');
  for (const id of ['claude-opus-5-5', 'gpt-6-luna', 'qwen3:4b']) {
    const model = { id, ...models.models[id] };
    const args = piModelArgs(model, thinkingOf(model));
    assert.deepEqual(args.slice(0, 6), ['--provider', model.pi_provider, '--model', id, '--thinking', 'medium'], id);
    assert.deepEqual(piModelArgs(model, thinkingOf(model, 'xhigh')).slice(4, 6), ['--thinking', 'xhigh'], id);
  }
  // The plan model keeps Pi's model name, gpt-6.2-sol, beside its level.
  assert.deepEqual(piModelArgs(planModel, thinkingOf(planModel)).slice(2, 6), ['--model', 'gpt-6.2-sol', '--thinking', 'medium']);
  const args = caseArgs({ name: 'c1', run: 'r', network: 'n', image: 'img', caseDir: '/c', harness: '/h', skills: [],
    fixture: null, env: {}, piArgs: piModelArgs({ id: 'gpt-6-luna', ...models.models['gpt-6-luna'] }, 'high') });
  assert.deepEqual(args.slice(args.indexOf('--thinking'), args.indexOf('--thinking') + 2), ['--thinking', 'high']);
});

test("a run's --thinking names every case model's level; else a model's own thinking in models.json; a name Pi lacks is refused", () => {
  const model = { id: 'm', pi_provider: 'anthropic', thinking: 'high' };
  assert.equal(thinkingOf(model), 'high');
  assert.equal(thinkingOf(model, 'low'), 'low');
  assert.equal(thinkingOf({ id: 'm', pi_provider: 'anthropic' }), 'medium');
  for (const level of ['ultra', 'XHIGH', 'none', 'highest', ''])
    assert.throws(() => thinkingOf(model, level), /thinking level/);
  assert.throws(() => thinkingOf({ ...model, thinking: 'none' }), /thinking level/);
  // Every model the runner may use names a level Pi knows, or none.
  for (const [id, entry] of Object.entries(models.models))
    assert.ok(entry.thinking === undefined || THINKING_LEVELS.includes(entry.thinking), id);
});
