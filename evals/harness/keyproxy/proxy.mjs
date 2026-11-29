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
// Standard library only.
import { createServer } from 'node:http';
import { Transform } from 'node:stream';
import { Readable } from 'node:stream';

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

// Request headers that may go on to a provider, and query keys.
const FORWARDED = new Set(['content-type', 'accept', 'anthropic-version', 'anthropic-beta', 'openai-beta', 'user-agent']);
const QUERY = new Set(['beta', 'limit', 'after_id', 'before_id']);
const KEYS = [PROVIDERS.anthropic.key, PROVIDERS.openai.key].filter((k) => k.length >= 8);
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
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const headers = {};
  for (const [name, value] of Object.entries(req.headers)) if (FORWARDED.has(name)) headers[name] = value;
  Object.assign(headers, provider.header(provider.key), { 'accept-encoding': 'identity' });
  const query = new URLSearchParams();
  for (const [name, value] of url.searchParams) if (QUERY.has(name)) query.append(name, value);
  let answer;
  try {
    answer = await fetch(`${provider.upstream}${path}${query.size ? `?${query}` : ''}`, {
      method: req.method, headers, redirect: 'manual', body: req.method === 'POST' ? Buffer.concat(chunks) : undefined,
    });
  } catch (error) {
    process.stdout.write(`upstream failed ${match[1]} ${label}: ${error.cause?.code ?? 'error'}\n`);
    return refuse(res, 502, 'The provider could not be reached.');
  }
  const out = {};
  answer.headers.forEach((value, name) => {
    if (['content-length', 'content-encoding', 'transfer-encoding', 'connection', 'x-api-key', 'authorization',
      'proxy-authorization', 'set-cookie'].includes(name)) return;
    const clean = redact(value);
    if (clean === value) out[name] = value;
  });
  res.writeHead(answer.status, out);
  process.stdout.write(`${req.method} ${match[1]} ${label} ${answer.status}\n`);
  if (!answer.body) return res.end();
  Readable.fromWeb(answer.body).on('error', () => res.destroy()).pipe(redactor()).on('error', () => res.destroy()).pipe(res);
});

server.listen(Number(process.env.KEYPROXY_PORT ?? 8080), () => {
  process.stdout.write(`listening on ${server.address().port}\n`);
});
