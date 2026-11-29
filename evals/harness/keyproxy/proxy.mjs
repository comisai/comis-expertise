// The evaluation's key-injecting proxy. It holds the provider keys, which it
// gets from docker run --env-file, so a case container never does: a case
// sends plain HTTP here with a placeholder key, and the proxy forwards the
// request over HTTPS to the provider with the real key in the provider's own
// header. It forwards only the provider API paths a model call needs, and it
// prints no header and no body. Standard library only.
import { createServer } from 'node:http';
import { Readable } from 'node:stream';

const PROVIDERS = {
  anthropic: {
    upstream: process.env.KEYPROXY_UPSTREAM_ANTHROPIC || 'https://api.anthropic.com',
    key: process.env.ANTHROPIC_API_KEY || '',
    paths: /^\/v1\/(?:messages|models)(?:\/[A-Za-z0-9._-]+)*$/,
    header: (key) => ({ 'x-api-key': key }),
  },
  openai: {
    upstream: process.env.KEYPROXY_UPSTREAM_OPENAI || 'https://api.openai.com',
    key: process.env.OPENAI_API_KEY || '',
    paths: /^\/v1\/(?:responses|chat\/completions|models)(?:\/[A-Za-z0-9._-]+)*$/,
    header: (key) => ({ authorization: `Bearer ${key}` }),
  },
};

// Headers a case may not choose: its own key, hop-by-hop headers, and the
// host and length, which the proxy sets for the provider.
const DROPPED = new Set(['host', 'connection', 'keep-alive', 'content-length', 'transfer-encoding', 'x-api-key',
  'authorization', 'proxy-authorization', 'proxy-connection', 'upgrade', 'te', 'trailer', 'accept-encoding']);

function refuse(res, status, why) {
  res.writeHead(status, { 'content-type': 'text/plain' });
  res.end(`${why}\n`);
}

const server = createServer(async (req, res) => {
  const [rawPath, query = ''] = (req.url ?? '').split('?', 2);
  const match = /^\/(anthropic|openai)(\/.*)$/.exec(rawPath);
  const provider = match && PROVIDERS[match[1]];
  const path = match?.[2] ?? '';
  if (!provider || path.split('/').includes('..') || !provider.paths.test(path) || !['GET', 'POST'].includes(req.method)) {
    process.stdout.write(`refused ${req.method} ${rawPath.slice(0, 80)}\n`);
    return refuse(res, 403, 'The evaluation key proxy forwards only provider API calls.');
  }
  if (!provider.key) return refuse(res, 403, 'The evaluation key proxy holds no key for this provider.');
  const chunks = [];
  for await (const chunk of req) chunks.push(chunk);
  const headers = {};
  for (const [name, value] of Object.entries(req.headers)) if (!DROPPED.has(name)) headers[name] = value;
  Object.assign(headers, provider.header(provider.key), { 'accept-encoding': 'identity' });
  let answer;
  try {
    answer = await fetch(`${provider.upstream}${path}${query ? `?${query}` : ''}`, {
      method: req.method, headers, body: req.method === 'POST' ? Buffer.concat(chunks) : undefined,
    });
  } catch (error) {
    process.stdout.write(`upstream failed ${match[1]} ${path}: ${error.cause?.code ?? 'error'}\n`);
    return refuse(res, 502, 'The provider could not be reached.');
  }
  const out = {};
  answer.headers.forEach((value, name) => {
    if (!['content-length', 'content-encoding', 'transfer-encoding', 'connection'].includes(name)) out[name] = value;
  });
  res.writeHead(answer.status, out);
  process.stdout.write(`${req.method} ${match[1]} ${path} ${answer.status}\n`);
  if (!answer.body) return res.end();
  Readable.fromWeb(answer.body).on('error', () => res.destroy()).pipe(res);
});

server.listen(Number(process.env.KEYPROXY_PORT ?? 8080), () => {
  process.stdout.write(`listening on ${server.address().port}\n`);
});
