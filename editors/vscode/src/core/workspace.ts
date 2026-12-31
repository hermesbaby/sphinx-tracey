import { execFile } from 'node:child_process';
import { promises as fs } from 'node:fs';
import * as nodePath from 'node:path';
import { posix } from 'node:path';
import { resolvePath } from './paths';
import { Files, ProjectConfig, readConfig } from './project';

const SKIP = new Set(['.git', 'node_modules', '.venv', 'venv', '__pycache__', '.tox', '.nox', '.mypy_cache', '.ruff_cache', '.pytest_cache', '_build', '.hg', '.svn']);
const MAX_BYTES = 16 << 20;

export const toPosix = (path: string): string => path.split(nodePath.sep).join('/');

/** Files on disk, overlaid by the unsaved text of open editors. The caller reports changes on disk. */
export class DiskFiles implements Files {
  readonly open = new Map<string, string>();
  private readonly cache = new Map<string, { stamp: string; text: string | undefined; checked: boolean }>();

  /** Check one file or all files again. */
  invalidate(path?: string): void {
    for (const entry of path === undefined ? this.cache.values() : [this.cache.get(path)]) if (entry) entry.checked = false;
  }

  async read(path: string): Promise<string | undefined> {
    const open = this.open.get(path);
    if (open !== undefined) return open;
    const hit = this.cache.get(path);
    if (hit?.checked) return hit.text;
    try {
      const stat = await fs.stat(path);
      const stamp = `${stat.mtimeMs} ${stat.size}`;
      if (hit?.stamp === stamp) { hit.checked = true; return hit.text; }
      if (!stat.isFile() || stat.size > MAX_BYTES) { this.cache.set(path, { stamp, text: undefined, checked: true }); return undefined; }
      const bytes = await fs.readFile(path);
      const bom = bytes.length > 1 ? bytes.readUInt16BE(0) : 0;
      const text = bom === 0xfffe || bom === 0xfeff ? new TextDecoder(bom === 0xfffe ? 'utf-16le' : 'utf-16be', { ignoreBOM: true }).decode(bytes)
        : bytes.subarray(0, 8192).includes(0) ? undefined : bytes.toString('utf8');
      this.cache.set(path, { stamp, text, checked: true });
      return text;
    } catch { this.cache.delete(path); return undefined; }
  }

  async list(directory: string, accept: (name: string) => boolean = () => true): Promise<string[]> {
    const out: string[] = [], queue = [directory];
    for (let current; (current = queue.pop()) !== undefined;) {
      let entries;
      try { entries = await fs.readdir(current, { withFileTypes: true }); } catch { continue; }
      for (const e of entries) {
        const path = posix.join(current, e.name);
        if (e.isDirectory()) { if (!SKIP.has(e.name)) queue.push(path); } else if ((e.isFile() || e.isSymbolicLink()) && accept(e.name)) out.push(path);
      }
    }
    return out;
  }
}

/** Find the documentation projects of a folder: `conf.py` with Tracey, hermesbaby, or the folder itself. */
export async function findProjects(folder: string, files: DiskFiles, given: string[] = []): Promise<ProjectConfig[]> {
  if (given.length) {
    return Promise.all(given.map(d => readConfig(resolvePath(folder, d), files)));
  }
  const found = await files.list(folder, name => name === 'conf.py' || name === '.hermesbaby');
  const sphinx: string[] = [], tracey: string[] = [], baby: string[] = [];
  for (const path of found) {
    const text = await files.read(path) ?? '';
    if (path.endsWith('/.hermesbaby')) {
      const source = /^CONFIG_BUILD__DIRS__SOURCE="([^"]*)"/m.exec(text)?.[1] ?? 'docs';
      baby.push(resolvePath(posix.dirname(path), source));
    } else if (/sphinx_tracey/.test(text)) tracey.push(posix.dirname(path));
    else if (/^\s*extensions\b/m.test(text)) sphinx.push(posix.dirname(path));
  }
  let roots = [...new Set([...tracey, ...baby])];
  if (!roots.length) roots = [...new Set(sphinx)];
  if (!roots.length) roots = [folder];
  // Projects inside of a project are examples or test data of its documentation.
  roots = roots.filter(r => !roots.some(o => o !== r && r.startsWith(`${o}/`))).sort();
  return Promise.all(roots.map(r => readConfig(r, files, baby.includes(r))));
}

/** Text files of the folder that Git does not ignore. */
export async function otherFiles(folder: string, files: DiskFiles, git: boolean): Promise<string[]> {
  const listed = git ? await new Promise<string[] | undefined>(done => {
    execFile('git', ['-c', 'core.fsmonitor=false', 'ls-files', '-co', '--exclude-standard', '-z'],
      { cwd: folder, maxBuffer: 256 << 20, windowsHide: true },
      (error, out) => done(error ? undefined : out.split('\0').filter(Boolean).map(p => posix.join(folder, p))));
  }) : undefined;
  return [...new Set(listed ?? await files.list(folder))].filter(p => !BINARY.test(p));
}
const BINARY = /\.(?:png|jpe?g|gif|webp|ico|bmp|tiff?|pdf|zip|gz|tgz|xz|bz2|7z|jar|war|whl|exe|dll|so|dylib|o|a|bin|woff2?|ttf|otf|eot|mp[34]|mov|avi|wav|xlsx?|docx?|pptx?|vsix|mo|pyc|class|tracey\.json|lock|min\.js|map)$|(?:^|\/)package-lock\.json$/i;

/** The newest `index.tracey.json` next to a project, for items that only a build knows. */
export async function findIndex(project: string, folder: string): Promise<string | undefined> {
  const candidates: { path: string; time: number }[] = [];
  const visit = async (directory: string, depth: number): Promise<void> => {
    let entries;
    try { entries = await fs.readdir(directory, { withFileTypes: true }); } catch { return; }
    if (entries.length > 5000) return;
    for (const e of entries) {
      const path = posix.join(directory, e.name);
      if (e.isDirectory() && depth > 0 && !/^[_.](?:static|images|sources|doctrees)$/.test(e.name)) await visit(path, depth - 1);
      else if (e.isFile() && e.name === 'index.tracey.json') candidates.push({ path, time: (await fs.stat(path)).mtimeMs });
    }
  };
  for (const base of new Set([project, posix.dirname(project), folder])) {
    for (const name of ['_build', 'build', 'out', 'public', 'site', 'dist']) await visit(posix.join(base, name), 3);
  }
  return candidates.sort((a, b) => b.time - a.time)[0]?.path;
}
