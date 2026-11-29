// Tests for the key-injecting proxy: it adds the provider key on the way out
// and the case container never holds it. Fake keys and a fake upstream only.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer, request } from 'node:http';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';

const PROXY = fileURLToPath(new URL('../../evals/harness/keyproxy/proxy.mjs', import.meta.url));
const FAKE_ANTHROPIC = 'sk-ant-api03-FAKE-anthropic-key-for-tests-0000';
const FAKE_OPENAI = 'sk-proj-FAKE-openai-key-for-tests-00000000';

async function upstream() {
  const seen = [];
  const server = createServer((req, res) => {
    let body = '';
    req.on('data', (d) => { body += d; });
    req.on('end', () => {
      seen.push({ method: req.method, url: req.url, headers: req.headers, body });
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
  for (let i = 0; i < 100 && !/listening on (\d+)/.test(out); i++) await new Promise((r) => setTimeout(r, 20));
  const port = Number(/listening on (\d+)/.exec(out)?.[1]);
  if (!port) child.kill();
  assert.ok(port, `the proxy did not start: ${out}`);
  return { child, port, output: () => out };
}

function send(port, path, headers = {}, body = '{"x":1}') {
  return new Promise((resolve, reject) => {
    const req = request({ host: '127.0.0.1', port, path, method: 'POST', headers: { 'content-type': 'application/json', ...headers } }, (res) => {
      let text = '';
      res.on('data', (d) => { text += d; });
      res.on('end', () => resolve({ status: res.statusCode, text }));
    });
    req.on('error', reject);
    req.end(body);
  });
}

test('the proxy adds each provider key, replaces any key the case sent, and streams the answer', async (t) => {
  const up = await upstream();
  t.after(() => up.server.close());
  const p = await proxy({ ANTHROPIC_API_KEY: FAKE_ANTHROPIC, OPENAI_API_KEY: FAKE_OPENAI,
    KEYPROXY_UPSTREAM_ANTHROPIC: up.url, KEYPROXY_UPSTREAM_OPENAI: up.url });
  t.after(() => p.child.kill());
  const a = await send(p.port, '/anthropic/v1/messages', { 'x-api-key': 'placeholder', 'anthropic-version': '2023-06-01' });
  assert.equal(a.status, 200);
  assert.match(a.text, /event: one[\s\S]*event: two/);
  const o = await send(p.port, '/openai/v1/responses', { authorization: 'Bearer placeholder' });
  assert.equal(o.status, 200);
  assert.deepEqual(up.seen.map((s) => s.url), ['/v1/messages', '/v1/responses']);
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
  const p = await proxy({ ANTHROPIC_API_KEY: FAKE_ANTHROPIC, KEYPROXY_UPSTREAM_ANTHROPIC: up.url, KEYPROXY_UPSTREAM_OPENAI: up.url });
  t.after(() => p.child.kill());
  assert.equal((await send(p.port, '/elsewhere/v1/messages')).status, 403);
  assert.equal((await send(p.port, '/anthropic/../openai/v1/responses')).status, 403);
  assert.equal((await send(p.port, '/openai/v1/responses')).status, 403);   // no OpenAI key was given
  assert.equal(up.seen.length, 0);
});
