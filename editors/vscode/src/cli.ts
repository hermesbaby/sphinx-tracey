/** Print the index of a documentation project as JSON: `node dist/cli.js <folder> [--index file]`. */
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { relativePath } from './core/paths';
import { Project, readExternal } from './core/project';
import { parseIdentifier, scanReferences } from './core/syntax';
import { Declaration, Vocabulary } from './core/vocabulary';
import { DiskFiles, findProjects, otherFiles, toPosix } from './core/workspace';

/** Interpret the texts of a JSON list on standard input; compares the grammar with the one of Tracey. */
function grammar(): void {
  const vocabulary = new Vocabulary([Vocabulary.builtin()]);
  const claim = (d: Declaration) => [d.subject?.id ?? null, d.predicate?.type ?? null, d.predicate?.direction ?? null, d.targets.map(t => t.id)];
  const texts = JSON.parse(readFileSync(0, 'utf8')) as string[];
  process.stdout.write(JSON.stringify(texts.map(text => {
    const declaration = vocabulary.parse(text), identifier = parseIdentifier(text);
    return {
      text, references: scanReferences(text).map(w => w.id), declaration: declaration ? claim(declaration) : null,
      prose: vocabulary.prose(text).map(p => claim(p.declaration)),
      identifier: identifier ? [identifier.family.replace(/^=/, ''), identifier.number ?? null, identifier.width] : null,
    };
  })));
}

async function main(): Promise<void> {
  if (process.argv[2] === '--grammar') return grammar();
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
      const rel = (p: string) => relativePath(config.directory, p);
      const list = <T extends { path: string }>(places: T[]) => places.map(p => ({ ...p, path: rel(p.path) }));
      return {
        directory: relativePath(folder, config.directory), unread: config.unread, milliseconds: Date.now() - started,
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
