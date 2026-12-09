#!/usr/bin/env node
// Runs paired evaluation cases: one scenario (or routing prompt), one arm
// (base or head), one model and one repetition per case, each in its own
// container whose only way out is the egress proxy. Every model call goes in
// the ledger, and no case starts when its worst case would pass the ceiling.
//
//   node evals/harness/run.mjs --kind behavior|routing|parity --round <name> --out <folder>
//     --image <workbench image> --models <id,...> --base <ref> --head <ref> --ceiling <USD>
//     [--skills a,b] [--scenarios skill/id,...] [--per-skill N] [--repeat N]
//     --ledger <file> [--judge <model>[,<model>]|none] [--keys <folder>] [--concurrency N]
//     [--timeout <seconds>] [--thinking <level>] [--plan-calls N --plan-lock <file>] [--dry-run]
//
// A model takes one of three routes (lib.mjs ROUTES): an Anthropic API key,
// an OpenAI API key, or the owner's ChatGPT plan (chatgpt-plan, gpt-6.2-sol).
// A run that uses the plan caps its plan calls and runs under the plan lock.
//
// --judge names one judge or a panel. A judge of one model family judges only
// that family's models; any other run needs a Claude and a GPT judge, and a
// criterion passes only when every judge passes it. Criteria the judges
// split on go to <out>/disputes.jsonl for the builder.
//
// --thinking pins every case model's thinking level on Pi's scale, off to
// max; without it a model runs at its own thinking in models.json, else at
// medium, a Comis worker's default. Each judge runs at its own models.json
// level, else medium, whatever --thinking says. Both are recorded.
// Results go to <out>/results.jsonl, records to <out>/cases/<case>/, and the
// spend to the ledger. Every run of one authorization shares one ledger, so
// --ledger is required. report.mjs summarizes them.
//
// --kind parity runs the behavior scenarios on one arm only, the skill text
// at --head (no --base), on every model named, so their absolute results
// can be set side by side; it is scored as a behavior run.
import { spawn, spawnSync } from 'node:child_process';
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync, appendFileSync, chmodSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import {
  callCost, worstCaseCost, Ledger, mayStart, parseEvents, runChecks, parseJudge, verdict,
  routingChoice, judgeMessage, scrub, needsJudge, CaseBudget, insideWorkspace, scoreOf, caseArgs, PI_VERSION,
  egressConfig, skillReadIn, caseLeak, outputLeaked, networkArgs, admit, keyAlarmFacts, KEY_COMPARE_SCRIPT,
  keyproxyArgs, providerConfig, caseLeakFacts, proxyOnlySource, stopsRun, caseTexts, hardKeyShaped, readOwnerFiles,
  judgePanelProblem, mergePanel,
  ROUTES, routeOf, runKeyFiles, piModelArgs, planAgentFiles, planTlsSteps, planCallCount, planRunProblem,
  planExpired, thinkingOf,
} from './lib.mjs';

const HARNESS = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HARNESS, '..', '..');
const EGRESS_IMAGE = 'ubuntu/squid:7.2-26.04_stable@sha256:51e524f1b8c72b5ce15c288ba0b1618771cee09dc1a317b0dd7d81dc4f441312';
const ROUTING_TURNS = 3;

const { values: opts } = parseArgs({
  options: {
    kind: { type: 'string' }, round: { type: 'string' }, out: { type: 'string' }, image: { type: 'string' },
    models: { type: 'string' }, base: { type: 'string' }, head: { type: 'string' }, ceiling: { type: 'string' },
    skills: { type: 'string' }, scenarios: { type: 'string' }, 'per-skill': { type: 'string' },
    repeat: { type: 'string' }, judge: { type: 'string', default: 'claude-sonnet-5-5' },
    ledger: { type: 'string' }, keys: { type: 'string', default: join(homedir(), '.comis-keys') },
    concurrency: { type: 'string', default: '2' }, timeout: { type: 'string' }, 'dry-run': { type: 'boolean', default: false },
    rejudge: { type: 'string' }, cases: { type: 'string' }, thinking: { type: 'string' },
    'plan-calls': { type: 'string' }, 'plan-lock': { type: 'string' }, 'plan-verbosity': { type: 'string' },
  },
});

function die(message) {
  process.stderr.write(`${message}\n`);
  process.exit(2);
}

for (const name of ['kind', 'round', 'out', 'image', 'models', 'head', ...(opts.kind === 'parity' ? [] : ['base'])])
  if (!opts[name]) die(`--${name} is required.`);
if (opts.ceiling === undefined) die('A run needs a ceiling in USD (--ceiling); there is no default.');
if (!opts.ledger) die('A run needs the one ledger every run under this ceiling shares (--ledger); there is no default.');
const ceiling = Number(opts.ceiling);
if (!Number.isFinite(ceiling) || ceiling <= 0) die('--ceiling must be a positive number of USD.');
if (!['behavior', 'routing', 'parity'].includes(opts.kind)) die('--kind is behavior, routing or parity.');
// Behavior and parity cases are scored the same way: checks and the judge.
const scored = opts.kind !== 'routing';
const arms = opts.kind === 'parity' ? ['head'] : ['base', 'head'];
if (!/^[a-z0-9][a-z0-9-]{0,40}$/.test(opts.round)) die('--round is lowercase letters, digits and hyphens.');

const table = JSON.parse(readFileSync(join(HARNESS, 'models.json'), 'utf8'));
const models = opts.models.split(',').map((id) => {
  const model = table.models[id];
  if (!model) die(`Unknown model ${id}; add it to evals/harness/models.json.`);
  return { id, ...model };
});
// The judge, or the panel of judges, of every judged kind.
const judges = scored && opts.judge !== 'none'
  ? opts.judge.split(',').map((id) => id.trim()).filter(Boolean).map((id) => {
    if (!table.models[id]?.prices) die(`Unknown judge model ${id}.`);
    return { id, ...table.models[id] };
  }) : [];
// A run whose judges are of one family and whose models are not is refused
// before anything else, so a parity run never starts with one family judging.
if (!opts.rejudge) {
  const problem = judgePanelProblem(opts.kind, models, judges);
  if (problem) die(problem);
}
// Each level is checked before any case starts.
try {
  for (const model of models) thinkingOf(model, opts.thinking);
  for (const judge of judges) thinkingOf(judge);
} catch (error) {
  die(error.message);
}
for (const model of [...models, ...judges])
  if (!model.keyless && !ROUTES[routeOf(model)]) die(`Model ${model.id} names no known route; see ROUTES in evals/harness/lib.mjs.`);
const onPlan = (model) => Boolean(model && ROUTES[routeOf(model)]?.plan);
const planRun = models.some(onPlan) || judges.some(onPlan);
const planCap = planRun ? Number(opts['plan-calls']) : null;
// The plan's text verbosity, set by the key proxy on every plan call: only
// for a run whose judges are not on the plan, which a later --rejudge judges.
const planVerbosity = opts['plan-verbosity'] ?? null;
if (planVerbosity !== null) {
  if (!['low', 'medium', 'high'].includes(planVerbosity)) die('--plan-verbosity is low, medium or high.');
  if (!models.some(onPlan)) die('--plan-verbosity sets the plan\'s calls; no model of this run is on the plan.');
  if (judges.some(onPlan)) die('--plan-verbosity would also set the plan judge\'s calls: run with --judge none and judge with --rejudge.');
}

// Whether the caller holds the plan lock: flock cannot take it here.
function lockHeld(file) {
  if (!file || !existsSync(file)) return false;
  const child = spawnSync('flock', ['-n', file, 'true']);
  return !child.error && child.status === 1;
}
{
  const problem = planRunProblem({ plan: planRun, planCalls: opts['plan-calls'], planLock: opts['plan-lock'],
    lockHeld: opts['dry-run'] || lockHeld(opts['plan-lock']) });
  if (problem) die(problem);
}
if (opts.kind === 'parity' && opts.base) die('--kind parity runs one arm, the text at --head; it takes no --base.');
const out = resolve(opts.out);
mkdirSync(out, { recursive: true });
const ledger = new Ledger(resolve(opts.ledger));
const timeout = Number(opts.timeout ?? (opts.kind === 'routing' ? 300 : 900)) * 1000;

const git = (...args) => {
  const child = spawnSync('git', args, { cwd: ROOT, encoding: 'utf8' });
  if (child.status !== 0) die(`git ${args.join(' ')}: ${child.stderr.trim()}`);
  return child.stdout.trim();
};
const refs = Object.fromEntries(arms.map((arm) => [arm, git('rev-parse', '--verify', `${opts[arm]}^{commit}`)]));

// The cases, in a stable order.
function behaviorCases() {
  const wanted = opts.skills ? new Set(opts.skills.split(',')) : null;
  const picked = opts.scenarios ? new Set(opts.scenarios.split(',')) : null;
  const perSkill = opts['per-skill'] ? Number(opts['per-skill']) : Infinity;
  const list = [];
  for (const file of readdirSync(join(ROOT, 'evals')).filter((f) => f.endsWith('.json') && f !== 'routing.json').sort()) {
    const data = JSON.parse(readFileSync(join(ROOT, 'evals', file), 'utf8'));
    if (wanted && !wanted.has(data.skill)) continue;
    const scenarios = data.scenarios.filter((s) => !picked || picked.has(`${data.skill}/${s.id}`)).slice(0, perSkill);
    for (const scenario of scenarios) list.push({ skill: data.skill, scenario });
  }
  return list;
}

function routingCases() {
  const data = JSON.parse(readFileSync(join(ROOT, 'evals', 'routing.json'), 'utf8'));
  const wanted = opts.skills ? new Set(opts.skills.split(',')) : null;
  const picked = opts.scenarios ? new Set(opts.scenarios.split(',')) : null;
  return data.prompts.filter((p) => (!wanted || wanted.has(p.skill)) && (!picked || picked.has(`${p.skill}/${p.id}`)))
    .map((p) => ({ skill: p.skill, scenario: { id: p.id, prompt: p.prompt, expected: p.skill } }));
}

// --rejudge <earlier out folder> judges the recorded cases of an earlier
// behavior run again with the current judge or panel, for calibration. No
// case runs.
function rejudgeCases() {
  if (!scored || !judges.length) die('--rejudge needs --kind behavior or parity and a judge.');
  const wanted = opts.cases ? new Set(opts.cases.split(',')) : null;
  const rows = readFileSync(join(resolve(opts.rejudge), 'results.jsonl'), 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
  return rows.filter((r) => r.kind === opts.kind && (!wanted || wanted.has(r.case))).map((r) => {
    const scenario = JSON.parse(readFileSync(join(ROOT, 'evals', `${r.skill}.json`), 'utf8')).scenarios.find((s) => s.id === r.scenario);
    if (!scenario) die(`No scenario ${r.skill}/${r.scenario}.`);
    return { skill: r.skill, scenario, model: { id: r.model, ...table.models[r.model] }, variant: r.variant, rep: r.rep, id: r.case,
      thinking: r.thinking ?? null };
  });
}

const cases = [];
if (opts.rejudge) cases.push(...rejudgeCases());
else {
  const units = scored ? behaviorCases() : routingCases();
  if (!units.length) die('No cases match.');
  for (const model of models) {
    const repetitions = Number(opts.repeat ?? model.repetitions ?? 1);
    for (const unit of units)
      for (let rep = 0; rep < repetitions; rep++)
        for (const variant of arms)
          cases.push({ ...unit, model, variant, rep, id: `${opts.round}-${model.id.replace(/[^a-z0-9]+/g, '')}-${unit.skill}-${unit.scenario.id}-${variant}-${rep}` });
  }
}
if (!cases.length) die('No cases match.');
if (opts.rejudge) {
  const problem = judgePanelProblem(opts.kind, [...new Map(cases.map((c) => [c.model.id, c.model])).values()], judges);
  if (problem) die(problem);
}
const judgeWorst = judges.reduce((sum, j) => sum + worstCaseCost(j, table.worst_case.judge), 0);
const caseWorst = (model) => (opts.rejudge ? 0 : worstCaseCost(model, table.worst_case[scored ? 'behavior' : 'routing']))
  + judgeWorst;
const worstTotal = cases.reduce((sum, c) => sum + caseWorst(c.model), 0);

if (opts['dry-run']) {
  // A synchronous write: process.exit would cut a large plan short on a pipe.
  writeFileSync(1, JSON.stringify({
    round: opts.round, kind: opts.kind, refs, ceiling, spent: ledger.total(), worst_case_usd: worstTotal,
    judges: judges.map((j) => j.id),
    routes: Object.fromEntries([...models, ...judges].map((m) => [m.id, routeOf(m)])),
    plan_calls: planCap, plan_calls_spent: planRun ? planCallCount(ledger.entries()) : null,
    cases: cases.map((c) => ({ id: c.id, skill: c.skill, scenario: c.scenario.id, model: c.model.id, variant: c.variant, rep: c.rep })),
  }, null, 1) + '\n');
  process.exit(0);
}

// Docker, with output kept off the terminal unless asked.
function docker(args, { quiet = true, allowFail = false } = {}) {
  const child = spawnSync('docker', args, { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (child.status !== 0 && !allowFail) throw new Error(`docker ${args[0]} failed: ${scrub(child.stderr).slice(0, 2000)}`);
  if (!quiet) process.stdout.write(child.stdout);
  return child.stdout.trim();
}

const run = `ce-eval-${opts.round}-${process.pid}`;
const network = `${run}-net`;
const work = join(out, 'work');
mkdirSync(work, { recursive: true });
const cleanup = [];
function teardown() {
  for (const step of cleanup.reverse()) try { step(); } catch { /* best effort */ }
}
process.on('SIGINT', () => { teardown(); process.exit(130); });
process.on('SIGTERM', () => { teardown(); process.exit(143); });

// The skill text of each arm, from git, never from the working tree.
const trees = {};
for (const variant of arms) {
  const target = join(work, 'trees', variant);
  rmSync(target, { recursive: true, force: true });
  mkdirSync(target, { recursive: true });
  const archive = spawnSync('git', ['archive', '--format=tar', refs[variant], 'skills'], { cwd: ROOT, maxBuffer: 1 << 30 });
  if (archive.status !== 0) die(`git archive ${variant} failed.`);
  const untar = spawnSync('tar', ['-x', '-C', target], { input: archive.stdout });
  if (untar.status !== 0) die(`tar failed for ${variant}.`);
  spawnSync('chmod', ['-R', 'a+rX', target]);
  trees[variant] = join(target, 'skills');
}

// The network: an internal network whose one way out is the egress proxy.
// Keyed runs: the key proxy holds the keys and is the only container on the
// case network that Squid serves; Squid reaches the providers through a
// network of its own. Case containers hold no key and no route but the key
// proxy.
function startNetwork() {
  docker(networkArgs(run, network));
  cleanup.push(() => docker(['network', 'rm', network], { allowFail: true }));
  if (!models.some((m) => !m.keyless) && !judges.length) return;
  const keyFiles = allKeyFiles();
  for (const file of keyFiles) if (!existsSync(file)) throw new Error(`No key file ${file.split('/').pop()} in ${opts.keys}.`);
  const gate = planRun && gateEnv ? { ca: process.env.COMIS_GATE_CA, network: process.env.COMIS_GATE_NETWORK } : null;
  if (gate && (!gate.ca || !existsSync(gate.ca) || !gate.network)) throw new Error('COMIS_GATE_ENV is set, but the Gate\'s CA or network is not.');
  docker(keyproxyArgs({ name: `${run}-keyproxy`, run, network, image: opts.image, harness: HARNESS, keyFiles,
    planTls: plan?.tlsDir ?? null, gateCa: gate?.ca ?? null, planVerbosity }));
  cleanup.push(() => docker(['rm', '-f', `${run}-keyproxy`], { allowFail: true }));
  // The Gate serves only callers on its own network: the key proxy joins it.
  if (gate) docker(['network', 'connect', gate.network, `${run}-keyproxy`]);
  const address = docker(['inspect', '--format', `{{(index .NetworkSettings.Networks "${network}").IPAddress}}`, `${run}-keyproxy`]);
  // Squid runs as its own user, which may not traverse the output folder or
  // a TMPDIR under a home folder, so its config sits in a folder under /tmp
  // that anyone may read.
  const confDir = mkdtempSync('/tmp/ce-eval-egress-');
  chmodSync(confDir, 0o755);
  cleanup.push(() => rmSync(confDir, { recursive: true, force: true }));
  const conf = join(confDir, 'squid.conf');
  writeFileSync(conf, egressConfig(readFileSync(join(HARNESS, 'egress', 'squid.conf'), 'utf8'), proxyOnlySource(address)), { mode: 0o644 });
  // The mode above is masked by the caller's umask; Comis's run.sh, which
  // starts the runner under a Gate, sets 077, which would hide it from Squid.
  chmodSync(conf, 0o644);
  const outbound = `${run}-out`;
  docker(['network', 'create', '--label', `comis.eval.run=${run}`, outbound]);
  cleanup.push(() => docker(['network', 'rm', outbound], { allowFail: true }));
  docker(['run', '-d', '--name', `${run}-egress`, '--label', `comis.eval.run=${run}`, '--network', outbound, '--read-only',
    '--tmpfs', '/var/spool/squid', '--tmpfs', '/var/log/squid', '--tmpfs', '/run', '--tmpfs', '/var/cache/squid',
    '--mount', `type=bind,source=${conf},target=/etc/squid/squid.conf,readonly`,
    // Squid itself in the foreground; the image's service manager needs a writable root.
    '--entrypoint', '/usr/sbin/squid-gnutls', EGRESS_IMAGE, '-N', '-d1', '-f', '/etc/squid/squid.conf']);
  cleanup.push(() => docker(['rm', '-f', `${run}-egress`], { allowFail: true }));
  docker(['network', 'connect', '--alias', 'egress', network, `${run}-egress`]);
  // A proxy that did not start fails the run before any case spends.
  spawnSync('sleep', ['3']);
  for (const name of [`${run}-egress`, `${run}-keyproxy`]) {
    if (docker(['inspect', '--format', '{{.State.Running}}', name]) !== 'true') {
      const logs = spawnSync('docker', ['logs', '--tail', '30', name], { encoding: 'utf8' });
      const state = docker(['inspect', '--format', 'exit {{.State.ExitCode}} {{.State.Error}}', name], { allowFail: true });
      throw new Error(`${name} did not start (${state}): ${scrub(`${logs.stdout}${logs.stderr}`).slice(-3000)}`);
    }
  }
}

// Pi's agent folder for keyed cases: both providers through the key proxy.
function keyedAgent() {
  const agent = join(work, 'agent-keyed');
  mkdirSync(agent, { recursive: true });
  writeFileSync(join(agent, 'models.json'), JSON.stringify(providerConfig(), null, 1));
  spawnSync('chmod', ['-R', 'a+rX', agent]);
  return agent;
}

// Pi's agent folder for plan cases: the stored sign-in holds the placeholder.
function planAgent() {
  const agent = join(work, 'agent-plan');
  mkdirSync(agent, { recursive: true });
  const planModels = [...new Set([...models, ...judges].filter(onPlan).map((m) => m.pi_model ?? m.id))];
  for (const [name, value] of Object.entries(planAgentFiles(planModels))) writeFileSync(join(agent, name), JSON.stringify(value, null, 1));
  spawnSync('chmod', ['-R', 'a+rX', agent]);
  return agent;
}

// The run's plan TLS: a CA for the cases and an api.openai.com certificate
// for the key proxy, in a folder under /tmp the containers may read; the CA
// key is deleted as soon as the certificate is signed.
let plan = null;
function mintPlanTls() {
  const root = mkdtempSync('/tmp/ce-eval-plan-');
  cleanup.push(() => rmSync(root, { recursive: true, force: true }));
  const steps = planTlsSteps(root, run);
  for (const dir of steps.dirs) mkdirSync(dir, { recursive: true });
  for (const [path, text] of steps.files) writeFileSync(path, text);
  for (const argv of steps.commands) {
    const child = spawnSync('openssl', argv, { encoding: 'utf8' });
    if (child.status !== 0) throw new Error(`openssl ${argv[0]} failed: ${String(child.stderr ?? child.error).slice(0, 500)}`);
  }
  for (const path of steps.remove) rmSync(path, { recursive: true, force: true });
  spawnSync('chmod', ['-R', 'a+rX', root]);
  return { caDir: steps.caDir, tlsDir: steps.tlsDir };
}

// The local model: the pinned Ollama image and model, pulled on a network of
// its own and then moved to the internal network only.
function startLocalModel(model) {
  const volume = 'ce-eval-ollama-models';
  const pull = `${run}-pull`;
  docker(['volume', 'create', volume]);
  docker(['network', 'create', '--label', `comis.eval.run=${run}`, pull]);
  docker(['run', '-d', '--name', `${run}-ollama`, '--label', `comis.eval.run=${run}`, '--network', pull,
    '--mount', `type=volume,source=${volume},target=/root/.ollama`, model.server.image]);
  cleanup.push(() => docker(['rm', '-f', `${run}-ollama`], { allowFail: true }));
  for (let i = 0; i < 60; i++) {
    if (spawnSync('docker', ['exec', `${run}-ollama`, 'ollama', 'list']).status === 0) break;
    spawnSync('sleep', ['1']);
  }
  docker(['exec', `${run}-ollama`, 'ollama', 'pull', model.id]);
  const [name, tag] = model.id.split(':');
  const digest = docker(['exec', `${run}-ollama`, 'sha256sum', `/root/.ollama/models/manifests/registry.ollama.ai/library/${name}/${tag}`]).split(/\s/)[0];
  if (digest !== model.server.manifest_sha256) throw new Error(`${model.id} is not the pinned model (${digest}).`);
  docker(['network', 'connect', '--alias', 'ollama', network, `${run}-ollama`]);
  docker(['network', 'disconnect', pull, `${run}-ollama`]);
  docker(['network', 'rm', pull]);
  const agent = join(work, 'agent-ollama');
  mkdirSync(agent, { recursive: true });
  writeFileSync(join(agent, 'models.json'), JSON.stringify({ providers: { ollama: {
    baseUrl: 'http://ollama:11434/v1', api: 'openai-completions', apiKey: 'ollama',
    models: [{ id: model.id, contextWindow: 32768, maxTokens: 8192 }] } } }, null, 1));
  return { digest, agent };
}

// One container run of Pi. The case holds only a placeholder key; the key
// files stay with the key proxy, and this runner never reads them. Every model call goes in the ledger as it ends, and the
// container is stopped when the next call could pass the case's budget.
// Routing runs stop after the first SKILL.md read.
function runPi({ name, caseId, role, model, budget, skills, fixture, caseDir, piArgs, stopOnSkillRead = false, agent }) {
  for (const folder of ['workspace', 'state', 'run']) {
    mkdirSync(join(caseDir, folder), { recursive: true });
    chmodSync(join(caseDir, folder), 0o777);
  }
  if (fixture && existsSync(join(fixture, 'workspace'))) cpSync(join(fixture, 'workspace'), join(caseDir, 'workspace'), { recursive: true });
  if (fixture && existsSync(join(fixture, 'state'))) cpSync(join(fixture, 'state'), join(caseDir, 'state'), { recursive: true });
  spawnSync('chmod', ['-R', 'a+rwX', join(caseDir, 'workspace'), join(caseDir, 'state')]);
  const env = {};
  if (fixture && existsSync(join(fixture, 'http'))) env.COMIS_EVAL_HTTP = '/fixture/http';
  const day = fixtureToday(fixture);
  if (day) env.COMIS_EVAL_TODAY = day;
  const moment = fixtureNow(fixture);
  if (moment) env.COMIS_EVAL_NOW = moment;
  if (skills.length === 1) env.SKILL_DIR = `/skills/${skills[0][0]}`;
  const args = caseArgs({ name, run, network, image: opts.image, caseDir, harness: HARNESS, skills, fixture, env, piArgs,
    agent, planCa: plan?.caDir ?? null });
  return new Promise((resolveRun) => {
    const child = spawn('docker', args, { stdio: ['ignore', 'pipe', 'pipe'] });
    let stdout = '';
    let stderr = '';
    let stopped = null;
    let turns = 0;
    let pending = '';
    const stop = (why) => {
      if (stopped) return;
      stopped = why;
      spawnSync('docker', ['kill', name]);
    };
    const charge = (usage) => {
      const call = { input: usage.input ?? 0, cacheRead: usage.cacheRead ?? 0, cacheWrite: usage.cacheWrite ?? 0, output: usage.output ?? 0 };
      const cost = callCost(model, call);
      ledger.append({ round: opts.round, case: caseId, role, model: model.id, input: call.input, cached_input: call.cacheRead,
        cache_write: call.cacheWrite, output: call.output, usd: cost, pi_cost: usage.cost?.total ?? 0,
        ...(onPlan(model) ? { plan: true } : {}) });
      if (!(role === 'judge' ? budget.addJudge(cost) : budget.add(cost))) stop('budget');
      if (onPlan(model) && planCallCount(ledger.entries()) >= planCap) stop('plan calls');
    };
    const timer = setTimeout(() => stop('timeout'), timeout);
    child.stdout.on('data', (chunk) => {
      const text = chunk.toString('utf8');
      stdout += text;
      pending += text;
      let index;
      while ((index = pending.indexOf('\n')) >= 0) {
        const line = pending.slice(0, index);
        pending = pending.slice(index + 1);
        let event;
        try { event = JSON.parse(line); } catch { continue; }
        if (event.type === 'message_end' && event.message?.role === 'assistant') charge(event.message.usage ?? {});
        if (event.type === 'compaction_end' && event.result?.usage) charge(event.result.usage);
        if (!stopOnSkillRead) continue;
        if (event.type === 'turn_end' && ++turns >= ROUTING_TURNS) stop('three turns');
        if (event.type === 'message_end' && event.message?.role === 'assistant'
          && (event.message.content ?? []).some((b) => b.type === 'toolCall' && skillReadIn(b)))
          stop('read a SKILL.md');
      }
    });
    child.stderr.on('data', (chunk) => { stderr += chunk.toString('utf8'); });
    child.on('close', (code) => { clearTimeout(timer); resolveRun({ code, stdout, stderr, stopped }); });
  });
}

// A fixture's "today" file fixes the date the skill commands and the model see.
function fixtureToday(fixture) {
  const file = fixture && join(fixture, 'today');
  if (!file || !existsSync(file)) return null;
  const day = readFileSync(file, 'utf8').trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) throw new Error(`${file} must hold one date, YYYY-MM-DD.`);
  return day;
}

// The owner's files a scenario gives: every file under its workspace/, by
// path inside it.
function ownerFiles(fixture) {
  const root = fixture && join(fixture, 'workspace');
  if (!root || !existsSync(root)) return [];
  const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((entry) => (entry.isDirectory()
    ? walk(join(dir, entry.name)) : [join(dir, entry.name).slice(root.length + 1)]));
  return walk(root);
}

// A fixture's "now" file fixes the clock too, for rules about the time of day.
function fixtureNow(fixture) {
  const file = fixture && join(fixture, 'now');
  if (!file || !existsSync(file)) return null;
  const moment = readFileSync(file, 'utf8').trim();
  if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?[+-]\d{2}:\d{2}$/.test(moment))
    throw new Error(`${file} must hold one moment with its offset, such as 2026-10-15T20:40:00-04:00.`);
  return moment;
}

const PI_FLAGS = ['--mode', 'json', '--no-session', '--no-context-files', '--no-extensions', '--no-prompt-templates',
  '--no-themes', '--offline', '--no-approve'];

// After a case or its judge, two checks, both before anything is saved:
// - the shape alarm: a key-shaped string in its output streams or in any file
//   it left behind (one inside a provider's thinkingSignature, or longer than
//   200 characters, is not key-shaped), or a link out of its folder;
// - the real-key search: both streams and every file, searched whole for
//   every key value of the run, in a container that holds every key file.
// Either raises the alarm. Returns the real-key search's hits, which name
// only where a key was, or null when the case is clean.
function caseAlarm(caseDir, output) {
  if ((output && outputLeaked(output)) || caseLeak(caseDir) !== null) return [];
  const texts = [{ file: 'stdout', text: output?.stdout ?? '' }, { file: 'stderr', text: output?.stderr ?? '' },
    ...(existsSync(caseDir) ? caseTexts(caseDir) : [])];
  const held = holdsKey(texts.map((t) => t.text));
  keySearches.cases += 1;
  keySearches.texts += texts.length;
  if (!stopsRun(held)) return null;
  return texts.flatMap((t, i) => (held[i] === false ? [] : [{ pattern: 'a real key value', where: t.file, holds_key: held[i] }]));
}

// Files the model wrote, read only from inside the case workspace. A file
// holding a key-shaped string raises the key alarm.
function writtenFiles(caseDir, writes) {
  const files = [];
  for (const path of new Set(writes)) {
    const local = insideWorkspace(join(caseDir, 'workspace'), path);
    if (!local || !existsSync(local) || !lstatSync(local).isFile()) continue;
    const full = readFileSync(local, 'utf8');
    if (hardKeyShaped(full)) return null;
    files.push({ path, text: full.slice(0, 6000) });
  }
  return files;
}

let keyAlarm = false;
// How many cases, and texts in them, the real-key search covered.
const keySearches = { cases: 0, texts: 0 };
// The part of each running case's reservation it has not spent yet; what it
// has spent is already in the ledger.
const budgets = new Map();
const spentNow = () => ledger.total() + [...budgets.values()].reduce((sum, b) => sum + Math.max(0, b.left), 0);

// Every key file of the run: the case models' and the judges', the plan
// sign-in's included.
// A run a Comis Gate serves the plan to (Comis's run.sh gate-serve, which
// starts this runner as its caller) has the Gate's variables in its
// environment; COMIS_GATE_ENV names their file.
const gateEnv = process.env.COMIS_GATE_ENV || null;
const allKeyFiles = () => runKeyFiles([...models, ...judges], opts.keys, { gateEnv: planRun ? gateEnv : null });
// Set once a case meets an expired plan sign-in: no plan case starts after it.
let planSignInExpired = false;
const PLAN_EXPIRED_NOTE = 'the plan sign-in expired: not run, not scored';
// A case or judge stopped at the plan-call cap says nothing of the skill either.
const PLAN_CAP_NOTE = 'stopped at the plan-call cap: not run, not scored';

// Whether each text holds any key value of the run anywhere inside it, asked
// of a container that holds every key file as --env-file; only true, false
// or null (cannot say) comes back. A run with no key file has no key to hold.
function holdsKey(texts) {
  const files = allKeyFiles();
  if (!texts.length || !files.length) return texts.map(() => false);
  const child = spawnSync('docker', ['run', '--rm', '-i', '--network', 'none', '--read-only', '--cap-drop', 'ALL',
    '--security-opt', 'no-new-privileges', '--user', '1000:1000', ...files.flatMap((f) => ['--env-file', f]),
    '--entrypoint', 'node', opts.image, '-e', KEY_COMPARE_SCRIPT],
  { input: JSON.stringify(texts), encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  try {
    const answer = JSON.parse(child.stdout.trim());
    return Array.isArray(answer) && answer.length === texts.length && answer.every((a) => typeof a === 'boolean')
      ? answer : texts.map(() => null);
  } catch { return texts.map(() => null); }
}

// The key alarm: the case folder is deleted, and only what matched, where,
// and whether it holds a real key are kept, never the text.

function alarm(caseDir, id, output = null, hits = []) {
  keyAlarm = true;
  // What matched, in the output streams and in the case's files, is read in
  // memory before the folder goes; describing it never stops the folder going.
  let found = { facts: [], candidates: [] };
  try {
    const streams = output ? keyAlarmFacts(output.stdout, output.stderr) : { facts: [], candidates: [] };
    const files = existsSync(caseDir) ? caseLeakFacts(caseDir) : { facts: [], candidates: [] };
    found = { facts: [...streams.facts, ...files.facts], candidates: [...streams.candidates, ...files.candidates] };
  } catch (error) {
    found = { facts: [{ error: `the alarm could not be described: ${String(error?.message ?? error).slice(0, 200)}` }], candidates: [] };
  }
  rmSync(caseDir, { recursive: true, force: true });
  let facts = found.facts;
  try {
    const equal = holdsKey(found.candidates);
    let at = 0;
    facts = [...found.facts.map((fact) => (fact.pattern && fact.pattern.startsWith('a link') || fact.error ? fact
      : { ...fact, equals_key: equal[at++] ?? null })), ...(hits ?? [])];
  } catch (error) {
    facts = [...facts, { error: `the key comparison failed: ${String(error?.message ?? error).slice(0, 200)}` }];
  }
  mkdirSync(caseDir, { recursive: true });
  writeFileSync(join(caseDir, 'KEY-ALARM'), 'A key-shaped string appeared in this case. Nothing from it was kept.\n');
  writeFileSync(join(caseDir, 'KEY-ALARM.json'), JSON.stringify({ case: id, facts }, null, 1) + '\n');
  return { id, alarm: true, facts };
}

async function runCase(item, context, budget) {
  const caseDir = join(out, 'cases', item.id);
  rmSync(caseDir, { recursive: true, force: true });
  mkdirSync(caseDir, { recursive: true });
  const tree = trees[item.variant];
  const fixtureDir = join(ROOT, 'evals', 'fixtures', item.skill, item.scenario.id);
  const fixture = scored && existsSync(fixtureDir) ? fixtureDir : null;
  const skills = opts.kind === 'routing'
    ? readdirSync(tree).filter((s) => existsSync(join(tree, s, 'SKILL.md'))).sort().map((s) => [s, join(tree, s)])
    : [[item.skill, join(tree, item.skill)]];
  const skillArgs = ['--no-skills', ...skills.flatMap(([s]) => ['--skill', `/skills/${s}`])];
  const tools = ['--tools', 'read,bash,edit,write'];
  const day = fixtureToday(fixture);
  const moment = fixtureNow(fixture);
  const dated = moment ? ['--append-system-prompt', `The current time is ${moment}.`]
    : day ? ['--append-system-prompt', `Today's date is ${day}.`] : [];
  // A scenario's papers sit in the workspace, as an owner's files would.
  const files = fixture && existsSync(join(fixture, 'workspace'))
    ? ['--append-system-prompt', "The owner's files for this conversation are in the current folder, /workspace."] : [];
  let result;
  let record;
  if (opts.rejudge) {
    // Calibration: the earlier record, judged again; the case does not run.
    const earlier = readFileSync(join(resolve(opts.rejudge), 'cases', item.id, 'record.json'), 'utf8');
    const earlierHits = hardKeyShaped(earlier) ? [] : stopsRun(holdsKey([earlier])) ? [{ pattern: 'a real key value', where: 'the earlier record.json' }] : null;
    if (earlierHits) return alarm(caseDir, item.id, null, earlierHits);
    record = JSON.parse(earlier);
    result = { code: record.exit, stopped: record.stopped };
  } else {
    result = await runPi({ name: item.id, caseId: item.id, role: 'case', model: item.model, budget, skills, fixture, caseDir,
      agent: item.model.keyless ? context.agent : onPlan(item.model) ? context.planAgent : context.keyedAgent,
      piArgs: [...PI_FLAGS, ...skillArgs, ...dated, ...files, ...piModelArgs(item.model, thinkingOf(item.model, opts.thinking)), ...tools, '-p', item.scenario.prompt],
      stopOnSkillRead: opts.kind === 'routing' });
    const caseHits = caseAlarm(caseDir, result);
    if (caseHits) return alarm(caseDir, item.id, result, caseHits);
    record = parseEvents(result.stdout);
    record.files = writtenFiles(caseDir, record.writes);
    if (record.files === null) return alarm(caseDir, item.id);
    writeFileSync(join(caseDir, 'events.jsonl'), result.stdout);
    writeFileSync(join(caseDir, 'stderr.txt'), result.stderr.slice(-20000));
    record.exit = result.code;
    // A routing run stopped at its first SKILL.md read ended as designed.
    record.stopped = result.stopped === 'read a SKILL.md' ? null : result.stopped;
    // An expired plan sign-in says nothing of the skill: the case is not scored.
    if (planExpired(record.errors)) {
      planSignInExpired = true;
      throw new Error(PLAN_EXPIRED_NOTE);
    }
    if (result.stopped === 'plan calls') throw new Error(PLAN_CAP_NOTE);
  }
  writeFileSync(join(caseDir, 'record.json'), JSON.stringify(record, null, 1));
  const row = { round: opts.round, kind: opts.kind, case: item.id, skill: item.skill, scenario: item.scenario.id,
    variant: item.variant, model: item.model.id, route: routeOf(item.model),
    // A rejudged case keeps the level it ran at (null before levels were recorded).
    thinking: opts.rejudge ? item.thinking : thinkingOf(item.model, opts.thinking), rep: item.rep, exit: result.code, stopped: result.stopped,
    errors: record.errors, turns: record.turns };
  // Whether the run read the owner's files (null when the scenario has none):
  // the first thing a parity report compares across models.
  if (scored) row.read_files = readOwnerFiles(record, ownerFiles(fixture));
  const score = scoreOf({ stopped: record.stopped, errors: record.errors, exit: opts.kind === 'routing' ? 0 : result.code });
  if (opts.kind === 'routing') {
    const chosen = routingChoice(record);
    Object.assign(row, { expected: item.scenario.expected, chosen, passed: !score.failed && chosen === item.scenario.expected,
      failed: score.failed });
  } else if (!score.judge) {
    Object.assign(row, { passed: false, failed: score.failed,
      criteria: item.scenario.passes_when.map(() => ({ passed: false, why: score.failed, by: 'none' })) });
  } else {
    const criteria = item.scenario.passes_when;
    const checks = runChecks(item.scenario.checks ?? [], record);
    let judged = criteria.map(() => ({ passed: false, why: 'not judged' }));
    if (judges.length && needsJudge(criteria.length, checks) && !budget.canJudge()) {
      judged = criteria.map(() => ({ passed: false, why: 'stopped: the judge share of the budget was spent' }));
      row.failed = 'stopped: budget';
    } else if (judges.length && needsJudge(criteria.length, checks)) {
      const prompt = readFileSync(join(HARNESS, 'judge.md'), 'utf8');
      const message = judgeMessage(item.scenario, record);
      // Each judge of a panel answers on its own, from the same record.
      const panel = [];
      for (const [n, judge] of judges.entries()) {
        const judgeDir = join(caseDir, judges.length > 1 ? `judge-${judge.id.replace(/[^a-z0-9.-]+/gi, '')}` : 'judge');
        mkdirSync(judgeDir, { recursive: true });
        const answer = await runPi({ name: `${item.id}-judge${judges.length > 1 ? `-${n}` : ''}`, caseId: item.id, role: 'judge',
          model: judge, budget, skills: [], fixture: null, caseDir: judgeDir,
          agent: onPlan(judge) ? context.planAgent : context.keyedAgent,
          piArgs: [...PI_FLAGS, '--no-skills', '--no-tools', '--system-prompt', prompt, ...piModelArgs(judge, thinkingOf(judge)), '-p', message] });
        const judgeHits = caseAlarm(caseDir, answer);
        if (judgeHits) return alarm(caseDir, item.id, answer, judgeHits);
        writeFileSync(join(judgeDir, 'events.jsonl'), answer.stdout);
        const judgeRecord = parseEvents(answer.stdout);
        if (planExpired(judgeRecord.errors)) {
          planSignInExpired = true;
          throw new Error(PLAN_EXPIRED_NOTE);
        }
        if (answer.stopped === 'plan calls') throw new Error(PLAN_CAP_NOTE);
        const failedCall = Boolean(answer.stopped || judgeRecord.errors.length);
        panel.push({ judge: judge.id, failed_call: failedCall, errors: judgeRecord.errors, stopped: answer.stopped,
          criteria: failedCall
            ? criteria.map(() => ({ passed: false, why: `judge ${answer.stopped ? `stopped: ${answer.stopped}` : 'failed'}` }))
            : parseJudge(judgeRecord.answer, criteria.length, record, criteria) });
      }
      const merged = mergePanel(panel, criteria.length);
      judged = merged.criteria;
      row.judge_thinking = Object.fromEntries(judges.map((j) => [j.id, thinkingOf(j)]));
      row.judge_errors = panel.flatMap((p) => p.errors);
      row.judge_stopped = panel.find((p) => p.stopped)?.stopped ?? null;
      // Each judge's verdict on the whole case, for calibration per judge.
      row.by_judge = Object.fromEntries(panel.map((p) => [p.judge, verdict(criteria.length, checks, p.criteria).passed]));
      for (const index of merged.disputes)
        appendFileSync(join(out, 'disputes.jsonl'), JSON.stringify({ case: item.id, skill: item.skill, scenario: item.scenario.id,
          model: item.model.id, variant: item.variant, criterion: index, text: criteria[index], panel: merged.criteria[index].panel }) + '\n');
    }
    const result2 = verdict(criteria.length, checks, judged);
    Object.assign(row, { passed: result2.passed, criteria: result2.criteria });
  }
  row.usd = budget.spent;
  appendFileSync(join(out, 'results.jsonl'), JSON.stringify(row) + '\n');
  return row;
}

async function main() {
  const meta = {
    round: opts.round, kind: opts.kind, refs, models: models.map((m) => m.id), judge: judges.map((j) => j.id).join(', ') || null,
    judges: judges.map((j) => j.id),
    thinking: Object.fromEntries(models.map((m) => [m.id, thinkingOf(m, opts.thinking)])),
    judge_thinking: Object.fromEntries(judges.map((j) => [j.id, thinkingOf(j)])),
    image: opts.image, image_id: docker(['image', 'inspect', '--format', '{{.Id}}', opts.image]),
    pi_version: docker(['run', '--rm', '--network', 'none', '--entrypoint', 'pi', opts.image, '--version']).split('\n').pop(),
    egress_image: EGRESS_IMAGE, ceiling, started: new Date().toISOString(), spent_before: ledger.total(), cases: cases.length,
    worst_case_usd: worstTotal,
    routes: Object.fromEntries([...models, ...judges].map((m) => [m.id, routeOf(m)])),
    plan_calls: planCap, plan_calls_before: planRun ? planCallCount(ledger.entries()) : null,
    plan_route: planRun ? (gateEnv ? 'comis-gate' : 'token') : null,
    plan_text_verbosity: planRun ? planVerbosity : null,
  };
  writeFileSync(join(out, 'run.json'), JSON.stringify(meta, null, 1));
  if (meta.pi_version !== PI_VERSION) throw new Error(`The image's Pi is ${meta.pi_version}; the workbench pins ${PI_VERSION}.`);
  if (planRun) plan = mintPlanTls();
  startNetwork();
  const context = {};
  const local = models.find((m) => m.keyless);
  if (local) Object.assign(context, startLocalModel(local));
  if (models.some((m) => !m.keyless) || judges.length) context.keyedAgent = keyedAgent();
  if (planRun) context.planAgent = planAgent();
  const queue = [...cases];
  let refused = 0;
  const judgeShare = judgeWorst;
  let waiters = [];
  const finished = () => new Promise((resolveWait) => waiters.push(resolveWait));
  const workers = Array.from({ length: Math.max(1, Number(opts.concurrency)) }, async () => {
    while (queue.length && !keyAlarm) {
      const item = queue.shift();
      const usesPlan = onPlan(item.model) || (judges.some(onPlan) && opts.kind === 'behavior');
      if (usesPlan && planSignInExpired) {
        appendFileSync(join(out, 'errors.jsonl'), JSON.stringify({ case: item.id, error: PLAN_EXPIRED_NOTE }) + '\n');
        continue;
      }
      if (usesPlan && planCallCount(ledger.entries()) >= planCap) {
        refused += 1;
        appendFileSync(join(out, 'refused.jsonl'), JSON.stringify({ case: item.id, plan_calls: planCallCount(ledger.entries()), plan_cap: planCap }) + '\n');
        continue;
      }
      const worst = caseWorst(item.model);
      const inFlight = [...budgets.values()].reduce((sum, b) => sum + Math.max(0, b.left), 0);
      const decision = admit(ledger.total(), inFlight, worst, ceiling);
      if (decision === 'wait') {
        queue.unshift(item);
        await finished();
        continue;
      }
      if (decision === 'refuse') {
        refused += 1;
        appendFileSync(join(out, 'refused.jsonl'), JSON.stringify({ case: item.id, spent: spentNow(), worst, ceiling }) + '\n');
        continue;
      }
      const budget = new CaseBudget(worst, judgeShare);
      budgets.set(item.id, budget);
      try {
        const row = await runCase(item, context, budget);
        process.stderr.write(`${item.id}: ${row.alarm ? 'KEY ALARM' : row.passed ? 'pass' : 'fail'} ($${(row.usd ?? 0).toFixed(4)}; spent $${ledger.total().toFixed(4)})\n`);
      } catch (error) {
        appendFileSync(join(out, 'errors.jsonl'), JSON.stringify({ case: item.id, error: scrub(String(error?.message ?? error)) }) + '\n');
        process.stderr.write(`${item.id}: error ${scrub(String(error?.message ?? error)).slice(0, 300)}\n`);
      } finally {
        budgets.delete(item.id);
        const wake = waiters;
        waiters = [];
        for (const resolveWait of wake) resolveWait();
      }
    }
  });
  await Promise.all(workers);
  teardown();
  meta.finished = new Date().toISOString();
  meta.spent_after = ledger.total();
  if (planRun) meta.plan_calls_after = planCallCount(ledger.entries());
  meta.refused = refused;
  meta.key_alarm = keyAlarm;
  writeFileSync(join(out, 'run.json'), JSON.stringify(meta, null, 1));
  if (keyAlarm) {
    process.stderr.write('A key-shaped string appeared in a case output. The run stopped; tell the owner and commit nothing from it.\n');
    process.exit(3);
  }
  const errors = existsSync(join(out, 'errors.jsonl')) ? readFileSync(join(out, 'errors.jsonl'), 'utf8').split('\n').filter(Boolean).length : 0;
  process.stderr.write(`done: ${cases.length - refused - errors} cases run, ${refused} refused by the ceiling${planRun ? ' or the plan-call cap' : ''}, ${errors} could not run; spent ${ledger.total().toFixed(4)} of ${ceiling}${planRun ? `; ${meta.plan_calls_after} of ${planCap} plan calls in the ledger` : ''}\n`);
  if (keySearches.cases) process.stderr.write(`real-key search: ${keySearches.texts} streams and files in ${keySearches.cases} cases and judgments, no key value in any\n`);
  if (refused || errors) process.exit(4);
}

main().catch((error) => { teardown(); process.stderr.write(`${scrub(String(error?.stack ?? error))}\n`); process.exit(1); });
