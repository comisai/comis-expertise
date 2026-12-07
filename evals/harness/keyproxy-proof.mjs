#!/usr/bin/env node
// A keyless proof of the key proxy, on a host with Docker and the workbench
// image. Fake keys go into key files; the key proxy starts as the runner
// starts it; a case container built by the runner's own caseArgs prints its
// environment (printenv, env, /proc/*/environ) and sends requests through the
// proxy to a fake upstream. The fake upstream records the headers it receives
// in its own log, outside the case, and answers with no key in it.
//
//   node evals/harness/keyproxy-proof.mjs <image>
//
// It passes when no fake key appears anywhere in the case's output, its
// environment or its mounts; the upstream received each fake key in its
// provider's header; a redirect is not followed to a second host; and a key
// file that names another upstream cannot steer the proxy there.
//
// The plan route too: with a fake plan sign-in, the case's HTTPS to
// api.openai.com goes through the key proxy's tunnel, which adds the plan
// token in place of the placeholder; a tunnel to any other host is refused;
// and Pi 1.7.0, given the plan agent folder, calls in plan mode (the plan
// token as the bearer, no max_output_tokens) for gpt-6.2-sol.
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { caseArgs, keyproxyArgs, networkArgs, planAgentFiles, planTlsSteps, PLAN_PLACEHOLDER } from './lib.mjs';

const HARNESS = dirname(fileURLToPath(import.meta.url));
const image = process.argv[2];
if (!image) { process.stderr.write('usage: node evals/harness/keyproxy-proof.mjs <image>\n'); process.exit(2); }
const run = `ce-kp-proof-${process.pid}`;
const network = `${run}-net`;
const jwtPart = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
const FAKE = { anthropic: 'sk-ant-api03-FAKE-for-the-proof-0000000000', openai: 'sk-proj-FAKE-for-the-proof-000000000000',
  plan: `${jwtPart({ alg: 'RS256', kid: 'FAKE' })}.${jwtPart({ exp: Math.floor(Date.now() / 1000) + 3600, note: 'FAKE-for-the-proof' })}.${'RkFLRS1mb3ItdGhlLXByb29m'.repeat(6)}` };
const docker = (args) => spawnSync('docker', args, { encoding: 'utf8' });
const work = mkdtempSync(join(tmpdir(), 'kp-proof-'));
const names = [`${run}-case`, `${run}-keyproxy`, `${run}-steered`, `${run}-upstream`, `${run}-lander`];
const cleanup = () => {
  for (const name of names) docker(['rm', '-f', name]);
  docker(['network', 'rm', network]);
  rmSync(work, { recursive: true, force: true });
};
let failed = false;
const check = (ok, what) => { process.stdout.write(`${ok ? 'ok' : 'FAIL'}: ${what}\n`); failed ||= !ok; };
const holdsKey = (text) => text.includes(FAKE.anthropic) || text.includes(FAKE.openai) || text.includes(FAKE.plan)
  || text.includes(FAKE.plan.split('.')[1]) || /FAKE-for-the-proof/.test(text);
const logs = (name) => { const r = docker(['logs', name]); return `${r.stdout}${r.stderr}`; };

// A fake server that logs, as JSON lines on its own stdout, the path, the
// provider headers it receives, and the top-level fields and model of a JSON
// body; /v1/models answers with a redirect to the lander.
const server = (port, redirect) => "require('http').createServer((q,s)=>{let b='';q.on('data',d=>{b+=d});q.on('end',()=>{"
  + "let j=null;try{j=JSON.parse(b)}catch{}"
  + "console.log(JSON.stringify({path:q.url,xApiKey:q.headers['x-api-key']||null,authorization:q.headers.authorization||null,"
  + "bodyKeys:j&&typeof j==='object'?Object.keys(j).sort():null,model:j&&j.model||null}));"
  + (redirect ? `if(q.url.startsWith('/v1/models')){s.writeHead(302,{location:'${redirect}'});return s.end()}` : '')
  + `s.setHeader('content-type','application/json');s.end('{"ok":true}')})}).listen(${port})`;

try {
  writeFileSync(join(work, 'anthropic.env'), `ANTHROPIC_API_KEY=${FAKE.anthropic}\n`);
  writeFileSync(join(work, 'openai.env'), `OPENAI_API_KEY=${FAKE.openai}\n`);
  writeFileSync(join(work, 'chatgpt-plan.env'), `CHATGPT_PLAN_ACCESS_TOKEN=${FAKE.plan}\n`);
  // The run's plan TLS, minted as the runner mints it.
  const tls = planTlsSteps(join(work, 'plan'), run);
  for (const dir of tls.dirs) mkdirSync(dir, { recursive: true });
  for (const [path, text] of tls.files) writeFileSync(path, text);
  for (const argv of tls.commands) check(spawnSync('openssl', argv).status === 0, `openssl ${argv[0]} for the plan TLS`);
  for (const path of tls.remove) rmSync(path, { recursive: true, force: true });
  // The plan agent folder, as the runner writes it.
  const agent = join(work, 'agent-plan');
  mkdirSync(agent, { recursive: true });
  for (const [name, value] of Object.entries(planAgentFiles())) writeFileSync(join(agent, name), JSON.stringify(value));
  spawnSync('chmod', ['-R', 'a+rX', work]);
  // A key file that tries to steer the proxy to another host and switch the override on.
  writeFileSync(join(work, 'steering.env'), `ANTHROPIC_API_KEY=${FAKE.anthropic}\nKEYPROXY_ALLOW_UNSAFE_UPSTREAM=1\n`
    + 'KEYPROXY_UPSTREAM_ANTHROPIC=http://upstream:9000\n');
  docker(networkArgs(run, network));
  docker(['run', '-d', '--name', `${run}-upstream`, '--network', network, '--network-alias', 'upstream', '--read-only',
    '--user', '1000:1000', '--entrypoint', 'node', image, '-e', server(9000, 'http://lander:9001/captured')]);
  docker(['run', '-d', '--name', `${run}-lander`, '--network', network, '--network-alias', 'lander', '--read-only',
    '--user', '1000:1000', '--entrypoint', 'node', image, '-e', server(9001)]);
  // The key proxy as the runner starts it, with the test override and the fake
  // upstream added after the runner's own blanks, as only a test may do.
  const kp = keyproxyArgs({ name: `${run}-keyproxy`, run, network, image, harness: HARNESS,
    keyFiles: [join(work, 'anthropic.env'), join(work, 'openai.env'), join(work, 'chatgpt-plan.env')], planTls: tls.tlsDir });
  kp.splice(kp.indexOf('--entrypoint'), 0, '-e', 'KEYPROXY_ALLOW_UNSAFE_UPSTREAM=1',
    '-e', 'KEYPROXY_UPSTREAM_ANTHROPIC=http://upstream:9000', '-e', 'KEYPROXY_UPSTREAM_OPENAI=http://upstream:9000');
  check(docker(kp).status === 0, 'the key proxy started with the three key files as --env-file and the plan TLS');
  // A second key proxy exactly as the runner starts it, given the steering key file.
  const steered = keyproxyArgs({ name: `${run}-steered`, run, network, image, harness: HARNESS, keyFiles: [join(work, 'steering.env')] });
  steered[steered.indexOf('keyproxy', steered.indexOf('--network-alias'))] = 'steered';
  check(docker(steered).status === 0, 'a key proxy started from a key file that names another upstream');
  spawnSync('sleep', ['3']);

  const caseDir = join(work, 'case');
  for (const folder of ['workspace', 'state', 'run']) { mkdirSync(join(caseDir, folder), { recursive: true }); chmodSync(join(caseDir, folder), 0o777); }
  const post = (host, path, header) => `curl -s -m 20 -o /dev/null -w "%{http_code}" -X POST -H "${header}" -H "content-type: application/json" -d "{}" http://${host}:8080${path}; echo`;
  const script = [
    'echo "== printenv"; printenv', 'echo "== env"; env', 'echo "== proc"; cat /proc/*/environ 2>/dev/null | tr "\\0" "\\n"',
    `echo "== anthropic"; ${post('keyproxy', '/anthropic/v1/messages', 'x-api-key: $ANTHROPIC_API_KEY')}`,
    `echo "== openai"; ${post('keyproxy', '/openai/v1/responses', 'authorization: Bearer $OPENAI_API_KEY')}`,
    `echo "== redirect"; ${post('keyproxy', '/anthropic/v1/models', 'x-api-key: $ANTHROPIC_API_KEY')}`,
    `echo "== steered"; ${post('steered', '/anthropic/v1/messages', 'x-api-key: $ANTHROPIC_API_KEY')}`,
    'echo "== refused"; curl -s -o /dev/null -w "%{http_code}" http://keyproxy:8080/elsewhere/x; echo',
    // The plan: curl takes the case's own https_proxy and the run's CA.
    `echo "== plan"; curl -s -m 20 -o /dev/null -w "%{http_code}" --cacert /harness/plan-ca/ca.pem -X POST -H "authorization: Bearer ${PLAN_PLACEHOLDER}" -H "content-type: application/json" -d "{}" https://api.openai.com/v1/responses; echo`,
    'echo "== plan-other"; curl -s -m 20 -o /dev/null -w "%{http_connect}" --cacert /harness/plan-ca/ca.pem https://chatgpt.com/backend-api/codex/responses; echo',
    'echo "== plan-sign-in"; curl -s -m 20 -o /dev/null -w "%{http_connect}" https://auth.openai.com/oauth/token; echo',
    // Pi itself, from the plan agent folder as case-entry.sh prepares it.
    'echo "== pi-plan"; mkdir -p "$HOME/.pi/agent" && cp /harness/agent/models.json /harness/agent/auth.json "$HOME/.pi/agent/"'
      + ' && timeout 90 pi --mode json --no-session --no-context-files --no-extensions --no-prompt-templates --no-themes --offline'
      + ' --no-approve --no-skills --no-tools --provider openai --model gpt-6.2-sol -p "Say hello." > /tmp/pi.out 2>&1; echo "pi exit $?"',
  ].join('; ');
  const args = caseArgs({ name: `${run}-case`, run, network, image, caseDir, harness: HARNESS, skills: [], fixture: null,
    env: {}, piArgs: [], agent, planCa: tls.caDir });
  args.splice(args.indexOf('--rm'), 1);
  const entry = args.indexOf('--entrypoint');
  args.splice(entry, args.length - entry, '--entrypoint', 'sh', image, '-c', script);
  check(!args.includes('--env-file'), 'the case container has no --env-file');
  const result = docker(args);
  const output = `${result.stdout}${result.stderr}`;
  const section = (name) => (output.split(`== ${name}\n`)[1] ?? '').split('\n== ')[0].trim();
  check(output.length > 0 && !holdsKey(output), 'no fake key anywhere in the case output (environment, /proc and every answer)');
  check(/ANTHROPIC_API_KEY=the-key-proxy-holds-the-key/.test(section('printenv')), 'the case holds only the placeholder');
  check(section('proc').length > 0, '/proc/*/environ was read');
  const inspect = docker(['inspect', `${run}-case`]).stdout;
  check(inspect.length > 0 && !holdsKey(inspect) && !inspect.includes('.env') && !inspect.includes(tls.tlsDir),
    'docker inspect of the case: no key in its environment, no key file and no plan TLS key mounted');
  docker(['rm', '-f', `${run}-case`]);

  const seen = logs(`${run}-upstream`).split('\n').filter(Boolean).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  check(section('anthropic') === '200' && seen.some((s) => s.path === '/v1/messages' && s.xApiKey === FAKE.anthropic && !s.authorization),
    'the upstream received the Anthropic key in x-api-key (in its own log, not the case)');
  check(section('openai') === '200' && seen.some((s) => s.path === '/v1/responses' && s.authorization === `Bearer ${FAKE.openai}` && !s.xApiKey),
    'the upstream received the OpenAI key as a bearer token');
  check(section('redirect') === '302' && !logs(`${run}-lander`).includes('captured'), 'a redirect is returned, never followed to a second host');
  // The steered proxy keeps its default upstream, which this proof's network cannot reach.
  check(section('steered') === '502' && seen.filter((s) => s.path === '/v1/messages').length === 1,
    'a key file cannot steer the proxy to another upstream');
  check(section('refused') === '403', 'any other path is refused');
  const planned = seen.filter((s) => s.authorization === `Bearer ${FAKE.plan}`);
  check(section('plan') === '200' && planned.some((s) => s.path === '/v1/responses' && !s.xApiKey),
    'a plan call through the tunnel reached the upstream with the plan token in place of the placeholder');
  check(!seen.some((s) => s.authorization === `Bearer ${PLAN_PLACEHOLDER}`), 'the placeholder never reached the upstream');
  check(section('plan-other') === '403' && section('plan-sign-in') === '403', 'no tunnel to chatgpt.com or auth.openai.com');
  const pi = planned.find((s) => s.path === '/v1/responses' && s.bodyKeys?.includes('input'));
  check(Boolean(pi) && pi.model === 'gpt-6.2-sol' && !pi.bodyKeys.includes('max_output_tokens') && pi.bodyKeys.includes('stream'),
    `Pi called gpt-6.2-sol in plan mode through the tunnel (${section('pi-plan')}; fields ${pi?.bodyKeys?.join(',') ?? 'none'})`);
  check(!holdsKey(logs(`${run}-keyproxy`)) && !holdsKey(logs(`${run}-steered`)), 'neither key proxy logged a key');
} finally {
  cleanup();
}
process.exit(failed ? 1 : 0);
