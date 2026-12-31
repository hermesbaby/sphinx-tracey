// Starts VS Code with the extension and a disposable copy of the fixture.
import { cpSync, mkdtempSync, realpathSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runTests } from '@vscode/test-electron';

const here = path => fileURLToPath(new URL(path, import.meta.url));
const temporary = realpathSync(mkdtempSync(join(tmpdir(), 'tracey-')));
const workspace = join(temporary, 'fixture');
cpSync(here('../fixture'), workspace, { recursive: true });
try {
  await runTests({
    version: process.env.VSCODE_VERSION ?? 'stable',
    extensionDevelopmentPath: here('../..'),
    extensionTestsPath: here('suite.cjs'),
    launchArgs: [workspace, '--disable-extensions', '--disable-workspace-trust', `--user-data-dir=${join(temporary, 'user')}`],
  });
} finally {
  rmSync(temporary, { recursive: true, force: true, maxRetries: 5 });
}
