// The evaluation's key-injecting proxy. It holds the provider keys, which it
// gets from docker run --env-file, so a case container never does: a case
// sends plain HTTP here with a placeholder key, and the proxy forwards the
// request over HTTPS to the provider with the real key in the provider's own
// header.
//
// The key goes nowhere else and never comes back:
// - the only upstreams are https://api.anthropic.com and https://api.openai.com;
//   another one is refused at start, unless KEYPROXY_ALLOW_UNSAFE_UPSTREAM=1,
//   which only the proxy's own tests set;
// - a redirect is returned to the case, never followed with the key;
// - key headers are dropped from every answer, and either key in an answer's
//   headers or body is replaced with [redacted];
// - only known request headers and query keys are forwarded;
// - the log names the provider and the call, never the path, a header or a body.
//
// The owner's ChatGPT plan (the chatgpt-plan route) is different: Pi is in
// plan mode only when it calls https://api.openai.com/v1 itself, as Comis's
// workbench does through its Gate. So a plan case sends CONNECT
// api.openai.com:443 here; the proxy ends that TLS with the run's own
// certificate (KEYPROXY_PLAN_TLS, which the case's CA alone trusts), takes
// only the plan placeholder as the bearer, puts the plan token
// (CHATGPT_PLAN_ACCESS_TOKEN) in its place and forwards to the same
// https://api.openai.com upstream. It opens no tunnel to any other host and
// none without the plan sign-in, never refreshes the sign-in, and answers
// 401 once the token's own expiry has passed.
//
// The plan can also come from a Comis Gate (Comis's run.sh gate-serve), which
// keeps the plan's token in its own store. Then the proxy holds only the
// run's Gate placeholder (COMIS_PLAN_PLACEHOLDER) in the token's place and
// sends each plan call through the Gate's proxy (COMIS_GATE_NETWORK_PROXY),
// over a tunnel to api.openai.com that only the Gate's CA may sign
// (KEYPROXY_PLAN_GATE_CA); the Gate swaps in the token. It carries only
// POST /v1/responses, the one call the Gate serves, and waits and tries again
// when the Gate answers that the plan is resting or busy (429 or 503).
// Standard library only.
import { readFileSync } from 'node:fs';
import { createServer, request as httpRequest } from 'node:http';
import { connect as netConnect } from 'node:net';
import { join } from 'node:path';
import { Transform } from 'node:stream';
import { Readable } from 'node:stream';
import { TLSSocket, connect as tlsConnect } from 'node:tls';

const ALLOWED = { anthropic: 'api.anthropic.com', openai: 'api.openai.com' };
const unsafe = process.env.KEYPROXY_ALLOW_UNSAFE_UPSTREAM === '1';

function upstreamFor(name, configured) {
  const value = configured || `https://${ALLOWED[name]}`;
  let url;
  try { url = new URL(value); } catch { return null; }
  if (unsafe) return url.origin;
  return url.protocol === 'https:' && url.hostname === ALLOWED[name] && !url.port && url.pathname.replace(/\/$/, '') === ''
    ? url.origin : null;
}

const PROVIDERS = {
  anthropic: {
    upstream: upstreamFor('anthropic', process.env.KEYPROXY_UPSTREAM_ANTHROPIC),
    key: process.env.ANTHROPIC_API_KEY || '',
    calls: { '/v1/messages': 'messages', '/v1/messages/count_tokens': 'count_tokens', '/v1/models': 'models' },
    prefixes: { '/v1/models/': 'models' },
    header: (key) => ({ 'x-api-key': key }),
  },
  openai: {
    upstream: upstreamFor('openai', process.env.KEYPROXY_UPSTREAM_OPENAI),
    key: process.env.OPENAI_API_KEY || '',
    calls: { '/v1/responses': 'responses', '/v1/chat/completions': 'chat', '/v1/models': 'models' },
    prefixes: { '/v1/models/': 'models', '/v1/responses/': 'responses' },
    header: (key) => ({ authorization: `Bearer ${key}` }),
  },
};

for (const [name, provider] of Object.entries(PROVIDERS)) {
  if (!provider.upstream) {
    process.stdout.write(`refused to start: the ${name} upstream must be https://${ALLOWED[name]}\n`);
    process.exit(2);
  }
}

// The plan route. Its placeholder is lib.mjs's PLAN_PLACEHOLDER; the proxy
// is mounted alone, so it keeps its own copy, and the tests send lib's.
const PLAN_PLACEHOLDER = 'comis-eval-plan-the-key-proxy-holds-the-sign-in';
const planToken = process.env.CHATGPT_PLAN_ACCESS_TOKEN || '';
const gatePlaceholder = process.env.COMIS_PLAN_PLACEHOLDER || '';
if (planToken && gatePlaceholder) {
  process.stdout.write('refused to start: a plan token and a Gate placeholder; the plan has one route\n');
  process.exit(2);
}
let gate = null;
if (gatePlaceholder) {
  try {
    const proxy = new URL(process.env.COMIS_GATE_NETWORK_PROXY || '');
    if (proxy.protocol !== 'http:') throw new Error('not http');
    gate = { proxy, ca: readFileSync(process.env.KEYPROXY_PLAN_GATE_CA || '/nonexistent') };
  } catch {
    process.stdout.write('refused to start: the Gate placeholder needs the Gate\'s proxy (COMIS_GATE_NETWORK_PROXY) and CA (KEYPROXY_PLAN_GATE_CA)\n');
    process.exit(2);
  }
}
const PLAN = {
  upstream: gate ? `https://${ALLOWED.openai}` : PROVIDERS.openai.upstream,
  key: planToken || gatePlaceholder,
  gate,
  calls: gate ? { '/v1/responses': 'responses' } : { '/v1/responses': 'responses', '/v1/models': 'models' },
  methods: gate ? ['POST'] : ['GET', 'POST'],
  prefixes: {},
  header: (key) => ({ authorization: `Bearer ${key}` }),
};
// When the sign-in's own token says it expires (a JWT's exp), less a minute.
function expiryOf(token) {
  try {
    const exp = JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString('utf8')).exp;
    return Number.isFinite(exp) ? exp * 1000 - 60000 : null;
  } catch { return null; }
}
const planExpires = planToken ? expiryOf(planToken) : null;
const PLAN_EXPIRED = "The evaluation key proxy's plan sign-in has expired; sign in again before the next run.";
let planTls = null;
if (PLAN.key) {
  try {
    const dir = process.env.KEYPROXY_PLAN_TLS || '';
    if (!dir) throw new Error('none');
    planTls = { key: readFileSync(join(dir, 'key.pem')), cert: readFileSync(join(dir, 'cert.pem')) };
  } catch {
    process.stdout.write('refused to start: the plan sign-in needs the run\'s TLS folder (KEYPROXY_PLAN_TLS)\n');
    process.exit(2);
  }
  process.stdout.write(gate ? 'plan through the Gate\n' : planExpires === null ? 'plan sign-in loaded; its expiry is not known\n'
    : planExpires > Date.now() ? `plan sign-in loaded, valid for ${Math.floor((planExpires - Date.now()) / 60000)} minutes\n`
      : 'plan sign-in has expired\n');
}

// A run may set the text verbosity of the plan's responses calls (low,
// medium or high), which Pi's openai-responses provider never sends; Comis
// sends low for its OpenAI workers. It applies to every plan call, so a run
// that sets it judges its cases in a later --rejudge run without it.
const PLAN_VERBOSITY = process.env.KEYPROXY_PLAN_TEXT_VERBOSITY || '';
if (PLAN_VERBOSITY && !['low', 'medium', 'high'].includes(PLAN_VERBOSITY)) {
  process.stdout.write('refused to start: KEYPROXY_PLAN_TEXT_VERBOSITY is low, medium or high\n');
  process.exit(2);
}
if (PLAN_VERBOSITY) process.stdout.write(`plan text verbosity ${PLAN_VERBOSITY}\n`);
function withVerbosity(body) {
  try {
    const request = JSON.parse(body.toString('utf8'));
    request.text = { ...(request.text ?? {}), verbosity: PLAN_VERBOSITY };
    return Buffer.from(JSON.stringify(request));
  } catch { return body; }
}

// Request headers that may go on to a provider, and query keys.
const FORWARDED = new Set(['content-type', 'accept', 'anthropic-version', 'anthropic-beta', 'openai-beta', 'user-agent']);
const QUERY = new Set(['beta', 'limit', 'after_id', 'before_id']);
// Plan requests also carry Pi's session headers, which name no credential.
const PLAN_FORWARDED = new Set([...FORWARDED, 'session-id', 'x-client-request-id']);
const KEYS = [PROVIDERS.anthropic.key, PROVIDERS.openai.key, PLAN.key, decodeURIComponent(gate?.proxy.password ?? '')]
  .filter((k) => k.length >= 8);
const redact = (text) => KEYS.reduce((out, key) => out.split(key).join('[redacted]'), text);

// Replaces either key in a streamed body, holding back a tail as long as the
// longest key so a key split across chunks is still found.
function redactor() {
  const hold = Math.max(0, ...KEYS.map((k) => k.length)) - 1;
  let pending = '';
  return new Transform({
    transform(chunk, _encoding, done) {
      pending += chunk.toString('latin1');
      const clean = redact(pending);
      const keep = Math.min(hold, clean.length);
      pending = clean.slice(clean.length - keep);
      done(null, Buffer.from(clean.slice(0, clean.length - keep), 'latin1'));
    },
    flush(done) { done(null, Buffer.from(redact(pending), 'latin1')); },
  });
}

function call(provider, path) {
  if (path.split('/').includes('..')) return null;
  if (provider.calls[path]) return provider.calls[path];
  const prefix = Object.keys(provider.prefixes).find((p) => path.startsWith(p) && /^[A-Za-z0-9._-]+$/.test(path.slice(p.length)));
  return prefix ? provider.prefixes[prefix] : null;
}

function refuse(res, status, why) {
  res.writeHead(status, { 'content-type': 'text/plain' });
  res.end(`${why}\n`);
}

// One call through the Gate: CONNECT api.openai.com:443 at the Gate's proxy
// with its credential, TLS that only the Gate's CA may sign, then the call.
// Its own sockets, so no egress proxy setting applies. Answers as fetch does.
function gateCall(gateRoute, { method, target, headers, body }) {
  return new Promise((resolve, reject) => {
    const { proxy, ca } = gateRoute;
    const auth = proxy.username ? { 'proxy-authorization': `Basic ${Buffer.from(
      `${decodeURIComponent(proxy.username)}:${decodeURIComponent(proxy.password)}`).toString('base64')}` } : {};
    const port = Number(proxy.port || 80);
    const tunnel = httpRequest({ method: 'CONNECT', path: `${ALLOWED.openai}:443`, host: proxy.hostname, port,
      headers: { host: `${ALLOWED.openai}:443`, ...auth }, createConnection: () => netConnect(port, proxy.hostname) });
    tunnel.on('error', reject);
    tunnel.on('connect', (answer, socket) => {
      if (answer.statusCode !== 200) {
        socket.destroy();
        return reject(Object.assign(new Error('Gate tunnel refused'), { cause: { code: `GATE_CONNECT_${answer.statusCode}` } }));
      }
      const tls = tlsConnect({ socket, servername: ALLOWED.openai, ca });
      tls.on('error', reject);
      tls.once('secureConnect', () => {
        const call = httpRequest({ method, path: target, host: ALLOWED.openai, createConnection: () => tls,
          headers: { ...headers, host: ALLOWED.openai, ...(body ? { 'content-length': body.length } : {}) } }, (reply) => {
          const out = new Headers();
          for (const [header, value] of Object.entries(reply.headers)) for (const one of [].concat(value)) out.append(header, one);
          resolve({ status: reply.statusCode, headers: out, body: Readable.toWeb(reply), drain: () => reply.resume() });
        });
        call.on('error', reject);
        call.end(body);
      });
    });
    tunnel.end();
  });
}

// The Gate's answer when the plan rests or is busy: wait, then try again.
const GATE_RETRY_WAITS = (process.env.KEYPROXY_GATE_RETRY_WAITS || '10,30,60,120').split(',').map(Number).filter((n) => n >= 0);
async function gateCallRetrying(gateRoute, call, label) {
  for (let attempt = 0; ; attempt++) {
    const answer = await gateCall(gateRoute, call);
    if (![429, 503].includes(answer.status) || attempt >= GATE_RETRY_WAITS.length) return answer;
    answer.drain();
    process.stdout.write(`chatgpt-plan ${label} ${answer.status}: the Gate says the plan rests or is busy; again in ${GATE_RETRY_WAITS[attempt]} s\n`);
    await new Promise((r) => setTimeout(r, GATE_RETRY_WAITS[attempt] * 1000));
  }
}

// One call on to the provider, with the real credential in its own header.
async function forward(req, res, { name, provider, path, label, url, allowed }) {
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const headers = {};
  for (const [header, value] of Object.entries(req.headers)) if (allowed.has(header)) headers[header] = value;
  Object.assign(headers, provider.header(provider.key), { 'accept-encoding': 'identity' });
  const query = new URLSearchParams();
  for (const [name, value] of url.searchParams) if (QUERY.has(name)) query.append(name, value);
  let answer;
  let body = req.method === 'POST' ? Buffer.concat(chunks) : undefined;
  if (body && provider === PLAN && PLAN_VERBOSITY && path === '/v1/responses') body = withVerbosity(body);
  try {
    answer = provider.gate
      ? await gateCallRetrying(provider.gate, { method: req.method, target: `${path}${query.size ? `?${query}` : ''}`, headers, body }, label)
      : await fetch(`${provider.upstream}${path}${query.size ? `?${query}` : ''}`, {
        method: req.method, headers, redirect: 'manual', body,
      });
  } catch (error) {
    process.stdout.write(`upstream failed ${name} ${label}: ${error.cause?.code ?? 'error'}\n`);
    return refuse(res, 502, 'The provider could not be reached.');
  }
  const out = {};
  answer.headers.forEach((value, header) => {
    if (['content-length', 'content-encoding', 'transfer-encoding', 'connection', 'x-api-key', 'authorization',
      'proxy-authorization', 'set-cookie'].includes(header)) return;
    const clean = redact(value);
    if (clean === value) out[header] = value;
  });
  res.writeHead(answer.status, out);
  process.stdout.write(`${req.method} ${name} ${label} ${answer.status}\n`);
  if (!answer.body) return res.end();
  Readable.fromWeb(answer.body).on('error', () => res.destroy()).pipe(redactor()).on('error', () => res.destroy()).pipe(res);
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url ?? '/', 'http://keyproxy');
  const match = /^\/(anthropic|openai)(\/.*)$/.exec(url.pathname);
  const provider = match && PROVIDERS[match[1]];
  const path = match?.[2] ?? '';
  const label = provider ? call(provider, path) : null;
  if (!label || !['GET', 'POST'].includes(req.method)) {
    process.stdout.write(`refused ${req.method}\n`);
    return refuse(res, 403, 'The evaluation key proxy forwards only provider API calls.');
  }
  if (!provider.key) return refuse(res, 403, 'The evaluation key proxy holds no key for this provider.');
  return forward(req, res, { name: match[1], provider, path, label, url, allowed: FORWARDED });
});

// The requests inside a plan tunnel, after the proxy has ended its TLS.
const planServer = createServer(async (req, res) => {
  const url = new URL(req.url ?? '/', 'https://api.openai.com');
  const label = call(PLAN, url.pathname);
  if (!label || !PLAN.methods.includes(req.method)) {
    process.stdout.write(`refused chatgpt-plan ${req.method}\n`);
    return refuse(res, 403, gate ? 'The evaluation key proxy forwards only the plan\'s responses call to the Gate.'
      : 'The evaluation key proxy forwards only the plan\'s responses and models calls.');
  }
  if (req.headers.authorization !== `Bearer ${PLAN_PLACEHOLDER}`) {
    process.stdout.write(`refused chatgpt-plan ${label}: not the plan placeholder\n`);
    return refuse(res, 403, 'The evaluation key proxy sends the plan sign-in only in place of the plan placeholder.');
  }
  if (planExpires !== null && Date.now() >= planExpires) {
    process.stdout.write(`refused chatgpt-plan ${label}: plan sign-in has expired\n`);
    res.writeHead(401, { 'content-type': 'application/json' });
    return res.end(JSON.stringify({ error: { message: PLAN_EXPIRED, type: 'plan_sign_in_expired', code: 'plan_sign_in_expired' } }));
  }
  return forward(req, res, { name: 'chatgpt-plan', provider: PLAN, path: url.pathname, label, url, allowed: PLAN_FORWARDED });
});

// A tunnel only to api.openai.com:443, only with the plan sign-in; its TLS
// ends here, with the run's certificate, and its requests go to planServer.
server.on('connect', (req, socket, head) => {
  socket.on('error', () => socket.destroy());
  if (!planTls || req.url !== `${ALLOWED.openai}:443`) {
    process.stdout.write('refused CONNECT\n');
    socket.end('HTTP/1.1 403 Forbidden\r\ncontent-type: text/plain\r\nconnection: close\r\n\r\n'
      + 'The evaluation key proxy opens a tunnel only to api.openai.com, for the plan.\n');
    return;
  }
  socket.write('HTTP/1.1 200 Connection Established\r\n\r\n');
  if (head?.length) socket.unshift(head);
  const tls = new TLSSocket(socket, { isServer: true, key: planTls.key, cert: planTls.cert });
  tls.on('error', () => socket.destroy());
  planServer.emit('connection', tls);
});

server.listen(Number(process.env.KEYPROXY_PORT ?? 8080), () => {
  process.stdout.write(`listening on ${server.address().port}\n`);
});
