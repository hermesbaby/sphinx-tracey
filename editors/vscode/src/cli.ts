/** Print the index of a documentation project as JSON: `node dist/cli.js <folder> [--index file]`. */
import { resolve } from 'node:path';
import { posix } from 'node:path';
import { Project, readExternal } from './core/project';
import { DiskFiles, findProjects, otherFiles, toPosix } from './core/workspace';

async function main(): Promise<void> {
  const batch = process.argv[2] === '--batch';
  const jobs = batch ? process.argv.slice(3).map(d => ({ folder: `${d}/src`, index: `${d}/index.json`, direct: true })) :
    [{ folder: process.argv[2] ?? '.', index: process.argv[3] === '--index' ? process.argv[4] : undefined, direct: false }];
  const results: Record<string, unknown> = {};
  for (const job of jobs) {
    const files = new DiskFiles(), folder = toPosix(resolve(job.folder)), started = Date.now();
    const configs = await findProjects(folder, files, job.direct ? ['.'] : []), others = job.direct ? [] : await otherFiles(folder, files, true);
    results[job.folder] = await Promise.all(configs.map(async config => {
      const external = job.index ? readExternal(await files.read(toPosix(resolve(job.index))) ?? '', config.directory) : [];
      const index = await new Project(config, files).index(others, external);
      const rel = (p: string) => posix.relative(config.directory, p);
      const list = <T extends { path: string }>(places: T[]) => places.map(p => ({ ...p, path: rel(p.path) }));
      return {
        directory: posix.relative(folder, config.directory), unread: config.unread, milliseconds: Date.now() - started,
        files: [...index.files].map(rel).sort(),
        items: [...index.items.values()].map(i => ({ ...i, places: list(i.places) })),
        references: Object.fromEntries([...index.references].map(([k, v]) => [k, list(v)])),
        mentions: Object.fromEntries([...index.mentions].map(([k, v]) => [k, list(v)])),
        relationships: [...index.outgoing.values()].flat().map(e => ({ ...e, evidence: list(e.evidence) })),
        unknown: list(index.unknown),
      };
    }));
  }
  process.stdout.write(`${JSON.stringify(batch ? results : Object.values(results)[0], null, batch ? 0 : 1)}\n`);
}
main().catch(e => { console.error(e); process.exit(1); });
