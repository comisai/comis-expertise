// Tests for the key-injecting proxy: it adds the provider key on the way out
// to the two providers only, never carries it anywhere else, never hands it
// back, and never logs it. Fake keys and fake upstreams only.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer, request } from 'node:http';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';

const PROXY = fileURLToPath(new URL('../../evals/harness/keyproxy/proxy.mjs', import.meta.url));
const FAKE_ANTHROPIC = 'sk-ant-api03-FAKE-anthropic-key-for-tests-0000';
const FAKE_OPENAI = 'sk-proj-FAKE-openai-key-for-tests-00000000';

// A fake upstream. Its handler decides the answer; it records what it saw.
async function upstream(handler) {
  const seen = [];
  const server = createServer((req, res) => {
    let body = '';
    req.on('data', (d) => { body += d; });
    req.on('end', () => {
      seen.push({ method: req.method, url: req.url, headers: req.headers, body });
      if (handler) return handler(req, res);
      res.writeHead(200, { 'content-type': 'text/event-stream' });
      res.write('event: one\ndata: {"a":1}\n\n');
      setTimeout(() => { res.end('event: two\ndata: {"b":2}\n\n'); }, 20);
    });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return { server, seen, url: `http://127.0.0.1:${server.address().port}` };
}

async function proxy(env) {
  const child = spawn(process.execPath, [PROXY], { env: { PATH: process.env.PATH, KEYPROXY_PORT: '0', ...env }, stdio: ['ignore', 'pipe', 'pipe'] });
  let out = '';
  child.stdout.on('data', (d) => { out += d; });
  child.stderr.on('data', (d) => { out += d; });
  for (let i = 0; i < 100 && !/listening on (\d+)|refused to start/.test(out); i++) await new Promise((r) => setTimeout(r, 20));
  const port = Number(/listening on (\d+)/.exec(out)?.[1]);
  return { child, port, output: () => out };
}

const testEnv = (up, extra = {}) => ({ ANTHROPIC_API_KEY: FAKE_ANTHROPIC, OPENAI_API_KEY: FAKE_OPENAI,
  KEYPROXY_UPSTREAM_ANTHROPIC: up.url, KEYPROXY_UPSTREAM_OPENAI: up.url, KEYPROXY_ALLOW_UNSAFE_UPSTREAM: '1', ...extra });

function send(port, path, headers = {}, body = '{"x":1}') {
  return new Promise((resolve, reject) => {
    const req = request({ host: '127.0.0.1', port, path, method: 'POST', headers: { 'content-type': 'application/json', ...headers } }, (res) => {
      let text = '';
      res.on('data', (d) => { text += d; });
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, text }));
    });
    req.on('error', reject);
    req.end(body);
  });
}

test('the proxy adds each provider key, replaces any key the case sent, and streams the answer', async (t) => {
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up));
  t.after(() => p.child.kill());
  assert.ok(p.port, p.output());
  const a = await send(p.port, '/anthropic/v1/messages?beta=true', { 'x-api-key': 'sk-ant-api03-FAKE-second-key-0000000', 'anthropic-version': '2023-06-01', authorization: 'Bearer x' });
  assert.equal(a.status, 200);
  assert.match(a.text, /event: one[\s\S]*event: two/);
  const o = await send(p.port, '/openai/v1/responses', { authorization: 'Bearer placeholder' });
  assert.equal(o.status, 200);
  assert.deepEqual(up.seen.map((s) => s.url), ['/v1/messages?beta=true', '/v1/responses']);
  assert.equal(up.seen[0].headers['x-api-key'], FAKE_ANTHROPIC);
  assert.equal(up.seen[0].headers.authorization, undefined);
  assert.equal(up.seen[0].headers['anthropic-version'], '2023-06-01');
  assert.equal(up.seen[1].headers.authorization, `Bearer ${FAKE_OPENAI}`);
  assert.equal(up.seen[1].headers['x-api-key'], undefined);
  assert.equal(up.seen[0].body, '{"x":1}');
  assert.ok(!p.output().includes('FAKE'), 'the proxy never prints a key');
});

test('the proxy refuses any other path, method or provider without a key', async (t) => {
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up, { OPENAI_API_KEY: '' }));
  t.after(() => p.child.kill());
  assert.equal((await send(p.port, '/elsewhere/v1/messages')).status, 403);
  assert.equal((await send(p.port, '/anthropic/../openai/v1/responses')).status, 403);
  assert.equal((await send(p.port, '/openai/v1/responses')).status, 403);   // no OpenAI key was given
  assert.equal(up.seen.length, 0);
});

test('the proxy refuses to start with any upstream but the two providers over HTTPS', async () => {
  for (const env of [
    { KEYPROXY_UPSTREAM_ANTHROPIC: 'http://127.0.0.1:9' },
    { KEYPROXY_UPSTREAM_ANTHROPIC: 'https://api.anthropic.com.evil.example' },
    { KEYPROXY_UPSTREAM_OPENAI: 'http://api.openai.com' },
    { KEYPROXY_UPSTREAM_OPENAI: 'https://evil.example' },
  ]) {
    const p = await proxy({ ANTHROPIC_API_KEY: FAKE_ANTHROPIC, OPENAI_API_KEY: FAKE_OPENAI, ...env });
    if (p.child.exitCode === null && p.child.signalCode === null) await once(p.child, 'exit');
    assert.ok(!p.port, JSON.stringify(env));
    assert.match(p.output(), /refused to start/);
    assert.ok(!p.output().includes('FAKE'));
  }
  const ok = await proxy({ ANTHROPIC_API_KEY: FAKE_ANTHROPIC, KEYPROXY_UPSTREAM_ANTHROPIC: 'https://api.anthropic.com/', KEYPROXY_UPSTREAM_OPENAI: '' });
  assert.ok(ok.port, ok.output());
  ok.child.kill();
});

test('a redirect is never followed with a key, and a key in a response never reaches the caller', async (t) => {
  const lander = await upstream((req, res) => { res.end('landed'); });
  t.after(() => lander.server.close());
  const up = await upstream((req, res) => {
    if (req.url.startsWith('/v1/messages')) {
      res.writeHead(302, { location: `${lander.url}/captured`, 'x-api-key': req.headers['x-api-key'] });
      return res.end();
    }
    res.writeHead(200, { 'content-type': 'application/json', 'x-api-key': FAKE_ANTHROPIC, 'x-echo': `key ${FAKE_OPENAI}` });
    const half = FAKE_ANTHROPIC.length >> 1;
    res.write(`{"echo":"${FAKE_ANTHROPIC.slice(0, half)}`);
    setTimeout(() => res.end(`${FAKE_ANTHROPIC.slice(half)} and ${FAKE_OPENAI}"}`), 20);
  });
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up));
  t.after(() => p.child.kill());
  const redirected = await send(p.port, '/anthropic/v1/messages');
  assert.equal(redirected.status, 302);
  assert.equal(lander.seen.length, 0, 'the proxy did not follow the redirect');
  assert.equal(redirected.headers['x-api-key'], undefined);
  const echoed = await send(p.port, '/anthropic/v1/models');
  const all = JSON.stringify(echoed.headers) + echoed.text;
  assert.ok(!all.includes(FAKE_ANTHROPIC) && !all.includes(FAKE_OPENAI), all);
  assert.match(echoed.text, /\[redacted\]/);
});

test('the log names the provider and the call, never the path or a key', async (t) => {
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up));
  t.after(() => p.child.kill());
  await send(p.port, `/anthropic/v1/models/${FAKE_ANTHROPIC}`);
  await send(p.port, `/anthropic/${FAKE_ANTHROPIC}`);
  await new Promise((r) => setTimeout(r, 50));
  assert.ok(!p.output().includes('FAKE'), p.output());
  assert.match(p.output(), /anthropic models/);
  assert.match(p.output(), /refused/);
});

test('only known request headers and query keys go on to the provider', async (t) => {
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up));
  t.after(() => p.child.kill());
  await send(p.port, '/anthropic/v1/messages?api_key=sk-ant-api03-FAKE-query-0000000&beta=true',
    { 'api-key': 'sk-ant-api03-FAKE-header-00000000', 'anthropic-beta': 'x', 'x-other': 'y' });
  const seen = up.seen[0];
  assert.equal(seen.url, '/v1/messages?beta=true');
  assert.equal(seen.headers['api-key'], undefined);
  assert.equal(seen.headers['x-other'], undefined);
  assert.equal(seen.headers['anthropic-beta'], 'x');
});

// The ChatGPT plan route. Pi is in plan mode only when it calls
// https://api.openai.com/v1 itself, so a plan case reaches the key proxy by
// CONNECT to api.openai.com:443; the proxy ends the TLS with the run's own
// certificate, swaps the plan placeholder for the plan token, and forwards.
import { connect as tlsConnect } from 'node:tls';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { PLAN_PLACEHOLDER, planTlsSteps } from '../../evals/harness/lib.mjs';

const hasOpenssl = Boolean(spawnSync('openssl', ['version']).stdout?.length);
const jwtPart = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
const fakePlanToken = (exp) => `${jwtPart({ alg: 'RS256', kid: 'FAKE' })}.${jwtPart({ exp, 'https://api.openai.com/auth': { chatgpt_plan_type: 'plus' }, note: 'FAKE-plan-token-for-tests' })}.${'RkFLRS1zaWduYXR1cmU'.repeat(8)}`;
const FAKE_PLAN = fakePlanToken(Math.floor(Date.now() / 1000) + 3600);

function planTls() {
  const root = mkdtempSync(join(tmpdir(), 'kp-plan-'));
  const steps = planTlsSteps(root, 'kp-test');
  for (const dir of steps.dirs) mkdirSync(dir, { recursive: true });
  for (const [path, text] of steps.files) writeFileSync(path, text);
  for (const argv of steps.commands) {
    const done = spawnSync('openssl', argv, { encoding: 'utf8' });
    if (done.status !== 0) throw new Error(done.stderr);
  }
  for (const path of steps.remove) rmSync(path, { recursive: true, force: true });
  return { root, ca: readFileSync(join(steps.caDir, 'ca.pem')), tlsDir: steps.tlsDir };
}

// One request through a CONNECT tunnel, as Node's fetch sends it with
// HTTPS_PROXY: CONNECT, then TLS for the named host, then HTTP inside.
function viaTunnel(port, { host = 'api.openai.com', ca, method = 'POST', path = '/v1/responses', headers = {}, body = '{"stream":true}' }) {
  return new Promise((resolve, reject) => {
    const req = request({ host: '127.0.0.1', port, method: 'CONNECT', path: `${host}:443` });
    req.on('connect', (res, socket) => {
      if (res.statusCode !== 200) { socket.destroy(); return resolve({ connect: res.statusCode }); }
      const tls = tlsConnect({ socket, servername: host, ca }, () => {
        const lines = [`${method} ${path} HTTP/1.1`, `host: ${host}`, 'connection: close', 'content-type: application/json',
          `content-length: ${Buffer.byteLength(body)}`, ...Object.entries(headers).map(([k, v]) => `${k}: ${v}`), '', body];
        tls.write(lines.join('\r\n'));
      });
      let text = '';
      tls.on('data', (d) => { text += d; });
      tls.on('end', () => {
        const [head, ...rest] = text.split('\r\n\r\n');
        resolve({ connect: 200, status: Number(/^HTTP\/1\.1 (\d+)/.exec(head)?.[1]), head, text: rest.join('\r\n\r\n') });
      });
      tls.on('error', reject);
    });
    req.on('error', reject);
    req.end();
  });
}

test('a plan call goes through the tunnel with the plan token in place of the placeholder', { skip: !hasOpenssl }, async (t) => {
  const tls = planTls();
  t.after(() => rmSync(tls.root, { recursive: true, force: true }));
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up, { CHATGPT_PLAN_ACCESS_TOKEN: FAKE_PLAN, KEYPROXY_PLAN_TLS: tls.tlsDir }));
  t.after(() => p.child.kill());
  assert.ok(p.port, p.output());
  const answer = await viaTunnel(p.port, { ca: tls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}`, 'session-id': 's1', 'x-other': 'y' } });
  assert.equal(answer.status, 200, answer.head);
  assert.match(answer.text, /event: one[\s\S]*event: two/);
  assert.equal(up.seen.length, 1);
  assert.equal(up.seen[0].url, '/v1/responses');
  assert.equal(up.seen[0].headers.authorization, `Bearer ${FAKE_PLAN}`);
  assert.equal(up.seen[0].headers['session-id'], 's1');
  assert.equal(up.seen[0].headers['x-other'], undefined);
  assert.equal(up.seen[0].headers['x-api-key'], undefined);
  assert.equal(up.seen[0].body, '{"stream":true}');
  assert.ok(!answer.head.includes('FAKE') && !answer.text.includes(FAKE_PLAN));
  assert.ok(!p.output().includes('FAKE'), p.output());
  assert.match(p.output(), /POST chatgpt-plan responses 200/);
});

test('the tunnel opens only to api.openai.com, only with the plan credential, and passes only the placeholder', { skip: !hasOpenssl }, async (t) => {
  const tls = planTls();
  t.after(() => rmSync(tls.root, { recursive: true, force: true }));
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up, { CHATGPT_PLAN_ACCESS_TOKEN: FAKE_PLAN, KEYPROXY_PLAN_TLS: tls.tlsDir }));
  t.after(() => p.child.kill());
  for (const host of ['chatgpt.com', 'auth.openai.com', 'api.anthropic.com', 'evil.example'])
    assert.equal((await viaTunnel(p.port, { host, ca: tls.ca })).connect, 403, host);
  // The OpenAI API key never answers a tunnel call, and only the plan's two calls pass.
  assert.equal((await viaTunnel(p.port, { ca: tls.ca, headers: { authorization: `Bearer ${FAKE_OPENAI}` } })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: tls.ca, headers: { authorization: 'Bearer sk-placeholder' } })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: tls.ca })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: tls.ca, path: '/v1/chat/completions', headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: tls.ca, path: '/v1/responses/../files', headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } })).status, 403);
  assert.equal(up.seen.length, 0);
  const models = await viaTunnel(p.port, { ca: tls.ca, method: 'GET', path: '/v1/models', body: '', headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } });
  assert.equal(models.status, 200);
  assert.ok(!p.output().includes('FAKE'), p.output());

  // Without a plan credential, no tunnel opens at all.
  const keyed = await proxy(testEnv(up));
  t.after(() => keyed.child.kill());
  assert.equal((await viaTunnel(keyed.port, { ca: tls.ca })).connect, 403);
});

test('an expired plan sign-in answers 401 and never reaches the provider', { skip: !hasOpenssl }, async (t) => {
  const tls = planTls();
  t.after(() => rmSync(tls.root, { recursive: true, force: true }));
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up, { CHATGPT_PLAN_ACCESS_TOKEN: fakePlanToken(Math.floor(Date.now() / 1000) - 60), KEYPROXY_PLAN_TLS: tls.tlsDir }));
  t.after(() => p.child.kill());
  assert.ok(p.port, p.output());
  const answer = await viaTunnel(p.port, { ca: tls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } });
  assert.equal(answer.status, 401);
  assert.match(answer.text, /plan sign-in has expired/);
  assert.equal(up.seen.length, 0);
  assert.match(p.output(), /plan sign-in has expired/);
  assert.ok(!p.output().includes('FAKE'));
});

test('the plan token is redacted from an answer, and a plan credential without the TLS folder stops the proxy', { skip: !hasOpenssl }, async (t) => {
  const tls = planTls();
  t.after(() => rmSync(tls.root, { recursive: true, force: true }));
  const up = await upstream((req, res) => { res.writeHead(200, { 'x-echo': req.headers.authorization }); res.end(`{"echo":"${req.headers.authorization}"}`); });
  t.after(() => up.server.close());
  const p = await proxy(testEnv(up, { CHATGPT_PLAN_ACCESS_TOKEN: FAKE_PLAN, KEYPROXY_PLAN_TLS: tls.tlsDir }));
  t.after(() => p.child.kill());
  const echoed = await viaTunnel(p.port, { ca: tls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } });
  assert.ok(!echoed.head.includes(FAKE_PLAN) && !echoed.text.includes(FAKE_PLAN), echoed.text);
  assert.match(echoed.text, /\[redacted\]/);

  const broken = await proxy({ CHATGPT_PLAN_ACCESS_TOKEN: FAKE_PLAN, KEYPROXY_PLAN_TLS: join(tls.root, 'missing') });
  if (broken.child.exitCode === null && broken.child.signalCode === null) await once(broken.child, 'exit');
  assert.ok(!broken.port);
  assert.match(broken.output(), /refused to start/);
  assert.ok(!broken.output().includes('FAKE'));
});

// The plan through a Comis Gate (Comis's run.sh gate-serve). The Gate keeps
// the plan's token; the proxy holds the run's Gate placeholder and sends each
// plan call through the Gate's proxy, trusting only the Gate's CA.
import { TLSSocket } from 'node:tls';

const FAKE_GATE_PLACEHOLDER = 'FAKE-gate-placeholder-for-tests-0000000000';
const FAKE_GATE_CREDENTIAL = 'FAKE-gate-credential-0000';

// A fake Gate: a CONNECT proxy that wants its credential and ends the TLS for
// api.openai.com with a certificate its own CA signed. Its handler answers
// the calls inside; it records the tunnels and the calls.
async function fakeGate(gateTls, handler) {
  const seen = { connects: [], calls: [] };
  const inner = createServer((req, res) => {
    let body = '';
    req.on('data', (d) => { body += d; });
    req.on('end', () => {
      seen.calls.push({ method: req.method, url: req.url, headers: req.headers, body });
      if (handler) return handler(req, res, seen);
      res.writeHead(200, { 'content-type': 'text/event-stream' });
      res.write('event: one\ndata: {"a":1}\n\n');
      setTimeout(() => { res.end('event: two\ndata: {"b":2}\n\n'); }, 20);
    });
  });
  const server = createServer();
  server.on('connect', (req, socket) => {
    seen.connects.push({ target: req.url, auth: req.headers['proxy-authorization'] });
    if (req.headers['proxy-authorization'] !== `Basic ${Buffer.from(`comis:${FAKE_GATE_CREDENTIAL}`).toString('base64')}`) {
      socket.end('HTTP/1.1 407 Proxy Authentication Required\r\nconnection: close\r\n\r\n');
      return;
    }
    socket.write('HTTP/1.1 200 Connection Established\r\n\r\n');
    const tls = new TLSSocket(socket, { isServer: true, key: readFileSync(join(gateTls.tlsDir, 'key.pem')), cert: readFileSync(join(gateTls.tlsDir, 'cert.pem')) });
    tls.on('error', () => socket.destroy());
    inner.emit('connection', tls);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return { server, seen, proxy: `http://comis:${FAKE_GATE_CREDENTIAL}@127.0.0.1:${server.address().port}` };
}

// The proxy's environment in a run the Gate serves: the provider keys, the
// Gate's file, and the run's own TLS for the case's tunnel. A dead egress
// proxy shows that the plan's calls never take it.
const gateEnv = (up, runTls, gateTls, gate, extra = {}) => ({ ...testEnv(up), KEYPROXY_PLAN_TLS: runTls.tlsDir,
  COMIS_PLAN_PLACEHOLDER: FAKE_GATE_PLACEHOLDER, COMIS_GATE_NETWORK_PROXY: gate.proxy,
  KEYPROXY_PLAN_GATE_CA: join(gateTls.root, 'ca', 'ca.pem'), HTTPS_PROXY: 'http://127.0.0.1:9', NODE_USE_ENV_PROXY: '1', ...extra });

// viaTunnel reads the raw answer; a streamed one comes in chunks.
function dechunk(text) {
  let out = '';
  let rest = text;
  for (;;) {
    const size = /^([0-9a-f]+)\r\n/i.exec(rest);
    if (!size) return out || text;
    const n = parseInt(size[1], 16);
    if (n === 0) return out;
    out += rest.slice(size[0].length, size[0].length + n);
    rest = rest.slice(size[0].length + n + 2);
  }
}

function twoTls(t) {
  const runTls = planTls();
  const gateTls = planTls();
  t.after(() => { rmSync(runTls.root, { recursive: true, force: true }); rmSync(gateTls.root, { recursive: true, force: true }); });
  return { runTls, gateTls };
}

test('through the Gate, a plan call carries the Gate placeholder in a tunnel only the Gate CA signs', { skip: !hasOpenssl }, async (t) => {
  const { runTls, gateTls } = twoTls(t);
  const up = await upstream();
  t.after(() => up.server.close());
  const gate = await fakeGate(gateTls);
  t.after(() => gate.server.close());
  const p = await proxy(gateEnv(up, runTls, gateTls, gate));
  t.after(() => p.child.kill());
  assert.ok(p.port, p.output());
  assert.match(p.output(), /plan through the Gate/);
  const answer = await viaTunnel(p.port, { ca: runTls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}`, 'session-id': 's1', 'x-other': 'y' } });
  assert.equal(answer.status, 200, answer.head);
  assert.match(dechunk(answer.text), /event: one\ndata: \{"a":1\}\n\nevent: two/);
  assert.deepEqual(gate.seen.connects.map((c) => c.target), ['api.openai.com:443']);
  assert.equal(gate.seen.calls.length, 1);
  const [call] = gate.seen.calls;
  assert.equal(call.method, 'POST');
  assert.equal(call.url, '/v1/responses');
  assert.equal(call.headers.host, 'api.openai.com');
  assert.equal(call.headers.authorization, `Bearer ${FAKE_GATE_PLACEHOLDER}`);
  assert.equal(call.headers['session-id'], 's1');
  assert.equal(call.headers['x-other'], undefined);
  assert.equal(call.body, '{"stream":true}');
  assert.equal(up.seen.length, 0);
  assert.ok(!answer.head.includes('FAKE') && !answer.text.includes('FAKE'));
  assert.ok(!p.output().includes('FAKE'), p.output());
  assert.match(p.output(), /POST chatgpt-plan responses 200/);
});

test('through the Gate, only POST /v1/responses passes, and a Gate whose CA is not the one given is never trusted', { skip: !hasOpenssl }, async (t) => {
  const { runTls, gateTls } = twoTls(t);
  const up = await upstream();
  t.after(() => up.server.close());
  const gate = await fakeGate(gateTls);
  t.after(() => gate.server.close());
  const p = await proxy(gateEnv(up, runTls, gateTls, gate));
  t.after(() => p.child.kill());
  const placeholder = { authorization: `Bearer ${PLAN_PLACEHOLDER}` };
  assert.equal((await viaTunnel(p.port, { ca: runTls.ca, method: 'GET', path: '/v1/models', body: '', headers: placeholder })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: runTls.ca, path: '/v1/chat/completions', headers: placeholder })).status, 403);
  assert.equal((await viaTunnel(p.port, { ca: runTls.ca })).status, 403);
  assert.equal(gate.seen.connects.length, 0);

  // The Gate's TLS signed by another CA: the call fails, and nothing is sent.
  const other = planTls();
  t.after(() => rmSync(other.root, { recursive: true, force: true }));
  const wrong = await proxy(gateEnv(up, runTls, other, gate));
  t.after(() => wrong.child.kill());
  const refused = await viaTunnel(wrong.port, { ca: runTls.ca, headers: placeholder });
  assert.equal(refused.status, 502);
  assert.equal(gate.seen.calls.length, 0);
  assert.ok(!wrong.output().includes('FAKE'), wrong.output());
});

test('through the Gate, a resting or busy plan is tried again, and a wrong credential is answered, not retried', { skip: !hasOpenssl }, async (t) => {
  const { runTls, gateTls } = twoTls(t);
  const up = await upstream();
  t.after(() => up.server.close());
  const gate = await fakeGate(gateTls, (req, res, seen) => {
    if (seen.calls.length === 1) { res.writeHead(429, { 'content-type': 'application/json' }); return res.end('{"error":"plan resting"}'); }
    res.writeHead(200, { 'content-type': 'application/json' });
    res.end('{"ok":true}');
  });
  t.after(() => gate.server.close());
  const p = await proxy(gateEnv(up, runTls, gateTls, gate, { KEYPROXY_GATE_RETRY_WAITS: '0,0' }));
  t.after(() => p.child.kill());
  const answer = await viaTunnel(p.port, { ca: runTls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } });
  assert.equal(answer.status, 200, answer.head);
  assert.equal(gate.seen.calls.length, 2);
  assert.match(p.output(), /chatgpt-plan responses 429: the Gate says the plan rests or is busy/);

  const badGate = { proxy: gate.proxy.replace(FAKE_GATE_CREDENTIAL, 'FAKE-wrong-credential-000') };
  const bad = await proxy(gateEnv(up, runTls, gateTls, badGate));
  t.after(() => bad.child.kill());
  const before = gate.seen.connects.length;
  assert.equal((await viaTunnel(bad.port, { ca: runTls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` } })).status, 502);
  assert.equal(gate.seen.connects.length, before + 1);
  assert.ok(!bad.output().includes('FAKE'), bad.output());
});

test('a run\'s plan text verbosity is set on each responses call, and only low, medium or high starts', { skip: !hasOpenssl }, async (t) => {
  const { runTls, gateTls } = twoTls(t);
  const up = await upstream();
  t.after(() => up.server.close());
  const gate = await fakeGate(gateTls);
  t.after(() => gate.server.close());
  const p = await proxy(gateEnv(up, runTls, gateTls, gate, { KEYPROXY_PLAN_TEXT_VERBOSITY: 'high' }));
  t.after(() => p.child.kill());
  assert.ok(p.port, p.output());
  assert.match(p.output(), /plan text verbosity high/);
  const body = '{"stream":true,"text":{"format":{"type":"text"},"verbosity":"low"},"input":"é"}';
  const answer = await viaTunnel(p.port, { ca: runTls.ca, headers: { authorization: `Bearer ${PLAN_PLACEHOLDER}` }, body });
  assert.equal(answer.status, 200, answer.head);
  const sent = JSON.parse(gate.seen.calls[0].body);
  assert.deepEqual(sent.text, { format: { type: 'text' }, verbosity: 'high' });
  assert.equal(sent.input, 'é');
  assert.equal(Number(gate.seen.calls[0].headers['content-length']), Buffer.byteLength(gate.seen.calls[0].body));
  const bad = await proxy(gateEnv(up, runTls, gateTls, gate, { KEYPROXY_PLAN_TEXT_VERBOSITY: 'max' }));
  t.after(() => bad.child.kill());
  assert.match(bad.output(), /refused to start: KEYPROXY_PLAN_TEXT_VERBOSITY is low, medium or high/);
});

test('the plan has one route: a token and a Gate placeholder together, or a placeholder without the Gate, stop the proxy', { skip: !hasOpenssl }, async (t) => {
  const { runTls, gateTls } = twoTls(t);
  const up = await upstream();
  t.after(() => up.server.close());
  const gate = await fakeGate(gateTls);
  t.after(() => gate.server.close());
  for (const extra of [{ CHATGPT_PLAN_ACCESS_TOKEN: FAKE_PLAN }, { COMIS_GATE_NETWORK_PROXY: '' }, { KEYPROXY_PLAN_GATE_CA: join(gateTls.root, 'missing.pem') }]) {
    const broken = await proxy(gateEnv(up, runTls, gateTls, gate, extra));
    if (broken.child.exitCode === null && broken.child.signalCode === null) await once(broken.child, 'exit');
    assert.ok(!broken.port, JSON.stringify(Object.keys(extra)));
    assert.match(broken.output(), /refused to start/);
    assert.ok(!broken.output().includes('FAKE'));
  }
});
