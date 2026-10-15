// Runs Comis's own skill importer on this repository's last commit, so a
// skill is checked by the code an owner's `comis skills add` runs, not by a
// copy of its rules. Only the Git transport changes: the HTTPS remote points
// at this checkout. Validation, the review findings, sealing and the pin are
// Comis's. The review is answered `approve` when there are no findings and
// `override` otherwise, then the selected copy is verified as a session
// start would verify it.
//
// Usage: node tools/comis-import.mjs <comis checkout> <skill>
// Needs Node 22.18 or later, which runs Comis's TypeScript directly.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [comis, skill] = process.argv.slice(2);
if (!comis || !skill) {
  console.log('Usage: node tools/comis-import.mjs <comis checkout> <skill>');
  process.exit(2);
}
const repository = resolve(import.meta.dirname, '..');
const commit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repository }).toString().trim();
const dirty = execFileSync('git', ['status', '--porcelain', '--', `skills/${skill}`], { cwd: repository }).toString();
if (dirty) console.log(`note: skills/${skill} has uncommitted changes; the import reads commit ${commit.slice(0, 12)}`);
const { importSkill, listSkills } = await import(
  pathToFileURL(join(resolve(comis), 'packages/cli/src/skills.ts')).href
);
const source = `https://github.com/comisai/comis-expertise.git#${commit}:skills/${skill}`;
const root = mkdtempSync(join(tmpdir(), 'comis-import-'));
const directory = join(root, 'skills');
const run = (command, args, cwd) => {
  if (command === 'git' && args.includes('fetch'))
    args = args.map((arg) =>
      arg === 'origin' ? repository : arg === 'protocol.file.allow=never' ? 'protocol.file.allow=always' : arg,
    );
  return execFileSync(command, args, { cwd, stdio: ['pipe', 'pipe', 'pipe'], maxBuffer: 16 * 1024 * 1024 });
};
let status = 0;
try {
  await importSkill(directory, source, {
    run,
    builtins: join(resolve(comis), 'skills'),
    record: async () => {},
    review: async (review) => {
      if (review.ask === 'approve' || review.ask === 'override') {
        console.log(`review: ${review.entries.length} files, tree ${review.tree.slice(0, 12)}`);
        for (const finding of review.findings) console.log(`  finding: ${finding}`);
      }
      return review.findings.length ? 'override' : 'approve';
    },
  });
  const [pin] = listSkills(directory);
  // The launcher's start-of-session check: hashes and modes of each pinned copy.
  const verifier = join(resolve(comis), 'images/workbench/session-file.mjs');
  const paths = JSON.parse(execFileSync(process.execPath, [verifier, '--skills', directory], { encoding: 'utf8' }));
  console.log(`pinned: ${pin.name} ${pin.commit.slice(0, 12)} approval=${pin.approval} sha256=${pin.sha256.slice(0, 12)}`);
  console.log(`session check: ${paths.length} verified copy`);
} catch (error) {
  console.log(`refused: ${error.message}${error.hint ? ` (${error.hint})` : ''}`);
  status = 1;
} finally {
  rmSync(root, { recursive: true, force: true });
}
process.exit(status);
