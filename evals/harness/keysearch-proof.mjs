// Keyless proof of the real-key search as the runner runs it: fake key files
// (the plan sign-in's included) as --env-file, the workbench image, no
// network, read-only, and only booleans back.
//
//   node evals/harness/keysearch-proof.mjs <repo root> <workbench image>
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createHash } from 'node:crypto';

const [repo, image] = process.argv.slice(2);
const { KEY_COMPARE_SCRIPT } = await import(join(repo, 'evals', 'harness', 'lib.mjs'));
const work = mkdtempSync(join(tmpdir(), 'keysearch-'));
const anthropic = 'sk-ant-api03-' + 'PrOoF7'.repeat(16);
const openai = 'sk-proj-' + 'FaKe01'.repeat(26);
writeFileSync(join(work, 'anthropic.env'), `ANTHROPIC_API_KEY=${anthropic}\n`);
writeFileSync(join(work, 'openai.env'), `OPENAI_API_KEY=${openai}\n`);
// A plan access token is a JWT of about 2,100 characters.
const plan = `eyJhbGciOiJSUzI1NiJ9.eyJ${'UHJvT2Y3'.repeat(260)}.${'c2lnbmF0dXJl'.repeat(28)}`;
writeFileSync(join(work, 'chatgpt-plan.env'), `CHATGPT_PLAN_ACCESS_TOKEN=${plan}\n`);
const run = (files, texts) => spawnSync('docker', ['run', '--rm', '-i', '--network', 'none', '--read-only', '--cap-drop', 'ALL',
  '--security-opt', 'no-new-privileges', '--user', '1000:1000', ...files.flatMap((f) => ['--env-file', join(work, f)]),
  '--entrypoint', 'node', image, '-e', KEY_COMPARE_SCRIPT], { input: JSON.stringify(texts), encoding: 'utf8' });
let failed = false;
const check = (ok, what) => { process.stdout.write(`${ok ? 'ok' : 'FAIL'}: ${what}\n`); failed ||= !ok; };
const signature = JSON.stringify({ type: 'message_end', message: { content: [{ type: 'thinking',
  thinkingSignature: 'Zm9v'.repeat(30) + openai + 'YmFy'.repeat(30) }] } });
const texts = [signature, `log ${'Qw9x'.repeat(40)}${anthropic}${'Qw9x'.repeat(40)}`, 'Zm9v'.repeat(80), 'x'.repeat(2_000_000)];
const both = run(['anthropic.env', 'openai.env'], texts);
check(both.stdout.trim() === '[true,true,false,false]', `both key files, four texts (two hold a key inside a long run): ${both.stdout.trim()}`);
const secrets = [anthropic, openai, ...[anthropic, openai].map((k) => createHash('sha256').update(k).digest('hex'))];
check(!secrets.some((s) => both.stdout.includes(s) || both.stderr.includes(s)), 'no key and no key hash in the output');
const one = run(['openai.env'], texts.slice(0, 2));
check(one.stdout.trim() === '[true,false]', `one key file finds only its key: ${one.stdout.trim()}`);
const planned = run(['anthropic.env', 'openai.env', 'chatgpt-plan.env'], [...texts.slice(0, 3), `Bearer ${plan} end`]);
check(planned.stdout.trim() === '[true,true,false,true]', `the plan key file is searched too: ${planned.stdout.trim()}`);
check(!planned.stdout.includes(plan.slice(0, 40)) && !planned.stderr.includes(plan.slice(0, 40)), 'no plan token in the output');
const none = run([], texts.slice(0, 1));
check(none.stdout.trim() === '[null]', `no key file: cannot say: ${none.stdout.trim()}`);
rmSync(work, { recursive: true, force: true });
process.exit(failed ? 1 : 0);
