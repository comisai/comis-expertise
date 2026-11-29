#!/usr/bin/env node
// A keyless proof of the key proxy, on a host with Docker and the workbench
// image. Fake keys go into a key file; the key proxy starts as the runner
// starts it; a case container built by the runner's own caseArgs prints its
// environment (printenv, env, /proc/*/environ) and sends one request through
// the proxy to a fake upstream that records the headers it receives.
//
//   node evals/harness/keyproxy-proof.mjs <image>
//
// It passes when no fake key appears anywhere in the case container's output
// and the upstream received each fake key in its provider's header.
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
const docker = (args, input) => spawnSync('docker', args, { encoding: 'utf8', input });
const work = mkdtempSync(join(tmpdir(), 'kp-proof-'));
const cleanup = () => {
  for (const name of [`${run}-case`, `${run}-keyproxy`, `${run}-upstream`]) docker(['rm', '-f', name]);
  docker(['network', 'rm', network]);
  rmSync(work, { recursive: true, force: true });
};
let failed = false;
const check = (ok, what) => { process.stdout.write(`${ok ? 'ok' : 'FAIL'}: ${what}\n`); failed ||= !ok; };

try {
  writeFileSync(join(work, 'anthropic.env'), `ANTHROPIC_API_KEY=${FAKE.anthropic}\n`);
  writeFileSync(join(work, 'openai.env'), `OPENAI_API_KEY=${FAKE.openai}\n`);
  docker(networkArgs(run, network));
  // The fake upstream: answers every request with the provider headers it received.
  const upstream = "require('http').createServer((q,s)=>{s.setHeader('content-type','application/json');"
    + "s.end(JSON.stringify({path:q.url,xApiKey:q.headers['x-api-key']||null,authorization:q.headers.authorization||null}))}).listen(9000)";
  docker(['run', '-d', '--name', `${run}-upstream`, '--network', network, '--network-alias', 'upstream', '--read-only',
    '--user', '1000:1000', '--entrypoint', 'node', image, '-e', upstream]);
  const kp = keyproxyArgs({ name: `${run}-keyproxy`, run, network, image, harness: HARNESS,
    keyFiles: [join(work, 'anthropic.env'), join(work, 'openai.env')] });
  const at = kp.indexOf('--entrypoint');
  kp.splice(at, 0, '-e', 'KEYPROXY_UPSTREAM_ANTHROPIC=http://upstream:9000', '-e', 'KEYPROXY_UPSTREAM_OPENAI=http://upstream:9000');
  check(docker(kp).status === 0, 'the key proxy started with both key files as --env-file');
  spawnSync('sleep', ['2']);
  const caseDir = join(work, 'case');
  for (const folder of ['workspace', 'state', 'run']) { mkdirSync(join(caseDir, folder), { recursive: true }); chmodSync(join(caseDir, folder), 0o777); }
  const script = [
    'echo "== printenv"; printenv', 'echo "== env"; env', 'echo "== proc"; cat /proc/*/environ 2>/dev/null | tr "\\0" "\\n"',
    'echo "== anthropic"; curl -s -X POST -H "x-api-key: $ANTHROPIC_API_KEY" -H "content-type: application/json" -d "{}" http://keyproxy:8080/anthropic/v1/messages; echo',
    'echo "== openai"; curl -s -X POST -H "authorization: Bearer $OPENAI_API_KEY" -H "content-type: application/json" -d "{}" http://keyproxy:8080/openai/v1/responses; echo',
    'echo "== refused"; curl -s -o /dev/null -w "%{http_code}" http://keyproxy:8080/elsewhere/x; echo',
  ].join('; ');
  const args = caseArgs({ name: `${run}-case`, run, network, image, caseDir, harness: HARNESS, skills: [], fixture: null,
    env: {}, piArgs: [] });
  const entry = args.indexOf('--entrypoint');
  args.splice(entry, args.length - entry, '--entrypoint', 'sh', image, '-c', script);
  check(!args.includes('--env-file'), 'the case container has no --env-file');
  const result = docker(args);
  const output = `${result.stdout}${result.stderr}`;
  const section = (name) => (output.split(`== ${name}\n`)[1] ?? '').split('\n== ')[0];
  // The fake upstream echoes the headers it received, so only the environment sections are searched.
  const environment = ['printenv', 'env', 'proc'].map(section).join('\n');
  check(environment.length > 0 && !environment.includes(FAKE.anthropic) && !environment.includes(FAKE.openai),
    'no fake key in printenv, env or /proc/*/environ of the case container');
  check(!environment.includes('FAKE'), 'no part of a fake key in the case environment');
  check(/ANTHROPIC_API_KEY=the-key-proxy-holds-the-key/.test(section('printenv')), 'the case holds only the placeholder');
  check(section('proc').length > 0, '/proc/*/environ was read');
  const anthropic = JSON.parse(section('anthropic').trim() || '{}');
  const openai = JSON.parse(section('openai').trim() || '{}');
  check(anthropic.path === '/v1/messages' && anthropic.xApiKey === FAKE.anthropic && anthropic.authorization === null,
    'the upstream received the Anthropic key in x-api-key');
  check(openai.path === '/v1/responses' && openai.authorization === `Bearer ${FAKE.openai}` && openai.xApiKey === null,
    'the upstream received the OpenAI key as a bearer token');
  check(section('refused').trim() === '403', 'any other path is refused');
  const logs = docker(['logs', `${run}-keyproxy`]);
  check(!`${logs.stdout}${logs.stderr}`.includes('FAKE'), 'the key proxy logged no key');
} finally {
  cleanup();
}
process.exit(failed ? 1 : 0);
