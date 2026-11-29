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
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { caseArgs, keyproxyArgs, networkArgs } from './lib.mjs';

const HARNESS = dirname(fileURLToPath(import.meta.url));
const image = process.argv[2];
if (!image) { process.stderr.write('usage: node evals/harness/keyproxy-proof.mjs <image>\n'); process.exit(2); }
const run = `ce-kp-proof-${process.pid}`;
const network = `${run}-net`;
const FAKE = { anthropic: 'sk-ant-api03-FAKE-for-the-proof-0000000000', openai: 'sk-proj-FAKE-for-the-proof-000000000000' };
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
const holdsKey = (text) => text.includes(FAKE.anthropic) || text.includes(FAKE.openai) || /FAKE-for-the-proof/.test(text);
const logs = (name) => { const r = docker(['logs', name]); return `${r.stdout}${r.stderr}`; };

// A fake server that logs, as JSON lines on its own stdout, the path and the
// provider headers it receives; /v1/models answers with a redirect to the lander.
const server = (port, redirect) => "require('http').createServer((q,s)=>{console.log(JSON.stringify({path:q.url,"
  + "xApiKey:q.headers['x-api-key']||null,authorization:q.headers.authorization||null}));"
  + (redirect ? `if(q.url.startsWith('/v1/models')){s.writeHead(302,{location:'${redirect}'});return s.end()}` : '')
  + `s.setHeader('content-type','application/json');s.end('{"ok":true}')}).listen(${port})`;

try {
  writeFileSync(join(work, 'anthropic.env'), `ANTHROPIC_API_KEY=${FAKE.anthropic}\n`);
  writeFileSync(join(work, 'openai.env'), `OPENAI_API_KEY=${FAKE.openai}\n`);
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
    keyFiles: [join(work, 'anthropic.env'), join(work, 'openai.env')] });
  kp.splice(kp.indexOf('--entrypoint'), 0, '-e', 'KEYPROXY_ALLOW_UNSAFE_UPSTREAM=1',
    '-e', 'KEYPROXY_UPSTREAM_ANTHROPIC=http://upstream:9000', '-e', 'KEYPROXY_UPSTREAM_OPENAI=http://upstream:9000');
  check(docker(kp).status === 0, 'the key proxy started with both key files as --env-file');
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
  ].join('; ');
  const args = caseArgs({ name: `${run}-case`, run, network, image, caseDir, harness: HARNESS, skills: [], fixture: null,
    env: {}, piArgs: [] });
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
  check(inspect.length > 0 && !holdsKey(inspect) && !inspect.includes('.env'), 'docker inspect of the case: no key in its environment, no key file mounted');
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
  check(!holdsKey(logs(`${run}-keyproxy`)) && !holdsKey(logs(`${run}-steered`)), 'neither key proxy logged a key');
} finally {
  cleanup();
}
process.exit(failed ? 1 : 0);
