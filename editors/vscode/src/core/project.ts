import { posix } from 'node:path';
import { Mode } from './collector';
import { ALL_FEATURES, Features } from './inline';
import { relativePath, resolvePath } from './paths';
import { Literal, readAssignments } from './python';
import { FileScan, OwnerId, Position, scan } from './scan';
import { parseIdentifier } from './syntax';
import { Relationships, Vocabulary, normalizeRelationships } from './vocabulary';
import { parse as parseYaml } from 'yaml';

/** Paths are absolute with forward slashes. */
export interface Files {
  read(path: string): Promise<string | undefined>;
  /** All files below a directory, except those in skipped directories. */
  list(directory: string): Promise<string[]>;
}

export interface Place extends Position { path: string }
export interface Item { id: string; title: string; places: Place[]; row: boolean; external?: { project: string; uri?: string } }
export interface Reference extends Place { owner?: string }
export interface Edge { source: string; type: string; target: string; evidence: Place[] }
export interface Unknown extends Place { id: string }

export interface ProjectConfig {
  directory: string;
  exclude: string[];
  features: Features;
  vocabulary: Vocabulary;
  /** Settings that are computed by code and therefore not known here. */
  unread: string[];
}

export interface ProjectIndex {
  config: ProjectConfig;
  items: Map<string, Item>;
  /** Traces that Tracey sees as well. */
  references: Map<string, Reference[]>;
  /** Other places that name an item, such as code or an unused diagram. */
  mentions: Map<string, Place[]>;
  outgoing: Map<string, Edge[]>;
  incoming: Map<string, Edge[]>;
  unknown: Unknown[];
  /** Files that belong to the documentation, directly or by inclusion. */
  files: Set<string>;
  families: Map<string, string[]>;
}

const SKIPPED = ['_build'];

/** The glob dialect of Sphinx: `*` stays inside of a directory; a leading `**` + `/` requires a directory. */
export function globs(patterns: string[]): (path: string) => boolean {
  const all = patterns.map(p => {
    let out = '';
    for (let i = 0; i < p.length; i++) {
      const c = p[i];
      if (c === '*') {
        if (p[i + 1] === '*') { i++; out += '.*'; } else out += '[^/]*';
      } else if (c === '?') out += '[^/]';
      else if (c === '[' && p.indexOf(']', i + 2) > 0) {
        const end = p.indexOf(']', i + 2);
        out += `[${p.slice(i + 1, end).replace(/\\/g, '\\\\').replace(/^!/, '^')}]`;
        i = end;
      } else out += c.replace(/[.+^${}()|\\/\]]/g, '\\$&');
    }
    return new RegExp(`^${out}(?:/.*)?$`);
  });
  return path => all.some(r => r.test(path));
}

const texts = (v: Literal | undefined): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []);
const HERMESBABY = ['README.md', ...['.git', '.venv', '_attachments', '_listings', '_unused', '_locales'].flatMap(d => [d, `**/${d}`])];

/** sphinx-filetree takes names that start with an underscore for auxiliary files. */
const FILETREE = ['_*', '**/_*'];

export async function readConfig(directory: string, files: Files, hermesbaby = false): Promise<ProjectConfig> {
  const source = await files.read(posix.join(directory, 'conf.py'));
  const names = ['exclude_patterns', 'templates_path', 'myst_enable_extensions', 'tracey_vocabulary', 'tracey_relationships', 'tracey_conjunctions'];
  const { values, dynamic } = readAssignments(source ?? '', names);
  const enabled = values.myst_enable_extensions;
  // Without a readable list, assume that every syntax is enabled.
  const has = (name: string) => source === undefined || hermesbaby || dynamic.includes('myst_enable_extensions') || texts(enabled).includes(name);
  const features: Features = source === undefined ? ALL_FEATURES : {
    dollarmath: has('dollarmath'), colonFence: has('colon_fence'), deflist: has('deflist'),
    substitution: has('substitution'), strikethrough: has('strikethrough'),
  };
  const relationships: Relationships[] = [], unread = dynamic.filter(n => n !== 'myst_enable_extensions' && n !== 'templates_path');
  const settings = (values.tracey_vocabulary ?? {}) as Record<string, Literal>;
  if (settings.builtin !== false) relationships.push(Vocabulary.builtin());
  const yaml = (text: string, origin: string) => {
    try {
      relationships.push(normalizeRelationships((parseYaml(text) as { relationships?: unknown } | null)?.relationships));
    } catch { unread.push(origin); }
  };
  for (const file of texts(settings.files)) {
    const text = await files.read(resolvePath(directory, file));
    if (text === undefined) unread.push(file); else yaml(text, file);
  }
  if (typeof settings.inline === 'string' && settings.inline.trim()) yaml(settings.inline, 'tracey_vocabulary');
  relationships.push(normalizeRelationships(values.tracey_relationships));
  return {
    directory, features, unread,
    exclude: [...SKIPPED, ...(hermesbaby ? HERMESBABY : []), ...(/\bsphinx_filetree\b/.test(source ?? '') ? FILETREE : []), ...texts(values.exclude_patterns), ...texts(values.templates_path)],
    vocabulary: new Vocabulary(relationships, texts(values.tracey_conjunctions)),
  };
}

/** Tracey leaves standalone reStructuredText pages alone; their identifiers count as other mentions. */
const documentMode = (path: string): Mode | undefined => (/\.(?:md|markdown)$/i.test(path) ? 'markdown' : undefined);

export class Project {
  private readonly cache = new Map<string, { text: string; scan: FileScan }>();
  constructor(readonly config: ProjectConfig, private readonly files: Files) {}

  private async scan(path: string, mode: Mode, document: boolean, options?: Record<string, string>, cells?: 'markdown' | 'rst'): Promise<FileScan | undefined> {
    const text = await this.files.read(path);
    if (text === undefined) return undefined;
    const key = `${mode} ${document} ${cells ?? ''} ${options ? JSON.stringify(options) : ''} ${path}`, hit = this.cache.get(key);
    if (hit?.text === text) return hit.scan;
    const result = scan(text, { mode, document, options, cells, vocabulary: this.config.vocabulary, features: this.config.features });
    this.cache.set(key, { text, scan: result });
    return result;
  }

  /** Read the documentation and everything that it includes; then resolve the identifiers. */
  async index(others: string[] = [], external: Item[] = []): Promise<ProjectIndex> {
    const { config } = this, root = config.directory, excluded = globs(config.exclude);
    const documents = (await this.files.list(root)).filter(p => documentMode(p) && !excluded(relativePath(root, p))).sort();
    const queue: { path: string; mode: Mode; document: boolean; owner: OwnerId; options?: Record<string, string>; cells?: 'markdown' | 'rst'; depth: number }[] =
      documents.map(path => ({ path, mode: documentMode(path)!, document: true, owner: undefined, depth: 0 }));
    const scans: { path: string; owner: OwnerId; scan: FileScan }[] = [], done = new Set<string>(), files = new Set<string>();
    for (let n = 0; n < queue.length; n++) {
      const { path, mode, document, owner, options, cells, depth } = queue[n];
      const key = JSON.stringify([path, mode, owner === undefined ? 0 : owner, options, cells]);
      if (done.has(key)) continue;
      done.add(key);
      const result = await this.scan(path, mode, document, options, cells);
      if (!result) continue;
      files.add(path);
      scans.push({ path, owner, scan: result });
      if (depth >= 32) continue;
      for (const i of result.inclusions) {
        const target = i.path.startsWith('/') ? posix.join(root, i.path) : resolvePath(posix.dirname(path), i.path);
        queue.push({ path: target, mode: i.mode, document: false, owner: i.owner === undefined ? owner : i.owner, options: i.options, cells: i.cells, depth: depth + 1 });
      }
    }

    const items = new Map<string, Item>(), families = new Map<string, string[]>();
    for (const { path, scan: s } of scans) {
      for (const d of s.definitions) {
        const place: Place = { path, line: d.line, char: d.char }, item = items.get(d.id);
        if (!item) items.set(d.id, { id: d.id, title: d.title, places: [place], row: d.row });
        else if (!item.places.some(p => p.path === path && p.line === d.line && p.char === d.char)) item.places.push(place);
      }
    }
    for (const item of external) if (!items.has(item.id)) items.set(item.id, item);
    for (const id of items.keys()) {
      const { family, number } = parseIdentifier(id)!;
      if (number !== undefined) families.set(family, [...families.get(family) ?? [], id]);
    }

    const references = new Map<string, Reference[]>(), unknown: Unknown[] = [], seen = new Set<string>();
    const add = <T>(map: Map<string, T[]>, key: string, value: T) => { const list = map.get(key); if (list) list.push(value); else map.set(key, [value]); };
    for (const { path, owner, scan: s } of scans) {
      for (const m of s.mentions) {
        const known = items.has(m.id);
        if (!known) {
          const identifier = parseIdentifier(m.id)!;
          if (identifier.number === undefined || !families.has(identifier.family)) continue;
        }
        const key = `${m.id} ${path}:${m.line}:${m.char}`;
        if (seen.has(key)) continue;
        seen.add(key);
        const place = { path, line: m.line, char: m.char };
        if (known) add(references, m.id, { ...place, owner: (m.owner === undefined ? owner : m.owner) ?? undefined });
        else unknown.push({ id: m.id, ...place });
      }
    }

    const outgoing = new Map<string, Edge[]>(), incoming = new Map<string, Edge[]>(), edges = new Map<string, Edge>();
    for (const { path, owner, scan: s } of scans) {
      for (const statement of s.statements) {
        let subject = statement.subject;
        // A typed cell must not contradict the subject of its row.
        if (subject && statement.rowSubject && subject !== statement.rowSubject && items.has(statement.rowSubject)) continue;
        if (!subject && statement.rowSubject) {
          if (items.has(statement.rowSubject)) subject = statement.rowSubject;
          else if (parseIdentifier(statement.rowSubject)?.number !== undefined) continue;
        }
        subject ??= (statement.owner === undefined ? owner : statement.owner) ?? undefined;
        if (!subject || !items.has(subject)) continue;
        for (const other of statement.targets) {
          if (!items.has(other)) continue;
          const forward = statement.neutral ? config.vocabulary.subjectIsSource(statement.neutral, subject, other) : statement.subjectIsSource;
          if (forward === undefined) continue;
          const [source, target] = forward ? [subject, other] : [other, subject];
          if (!config.vocabulary.allows(statement.type, source, target)) continue;
          const key = `${source} ${statement.type} ${target}`, place = { path, line: statement.line, char: statement.char };
          const edge = edges.get(key);
          if (edge) { edge.evidence.push(place); continue; }
          const created: Edge = { source, type: statement.type, target, evidence: [place] };
          edges.set(key, created);
          add(outgoing, source, created);
          add(incoming, target, created);
        }
      }
    }

    const mentions = new Map<string, Place[]>();
    for (const path of others) {
      if (files.has(path)) continue;
      const result = await this.scan(path, 'text', false);
      for (const m of result?.mentions ?? []) if (items.has(m.id)) add(mentions, m.id, { path, line: m.line, char: m.char });
    }
    return { config, items, references, mentions, outgoing, incoming, unknown, files, families };
  }
}

/** Items of an `index.tracey.json` that only a build can know: of other projects and from generated content. */
export function readExternal(text: string, root: string): Item[] {
  type Marker = { kind?: string; source?: string; line?: number; invocation?: { source?: string; line?: number } };
  type Tif = {
    format?: string; project?: { id?: string }; sources?: { id: string; uri?: string }[];
    items?: { identity: { project: string; id: string }; title?: string; marker?: Marker }[];
    destinations?: { item: { project: string; id: string }; uri?: string }[];
  };
  let data: Tif;
  try { data = JSON.parse(text) as Tif; } catch { return []; }
  if (data.format !== 'tracey-interchange' || !Array.isArray(data.items)) return [];
  const own = data.project?.id, sources = new Map(data.sources?.map(s => [s.id, s.uri]));
  const uris = new Map(data.destinations?.map(d => [`${d.item.project} ${d.item.id}`, d.uri]));
  const out: Item[] = [];
  for (const { identity, title, marker } of data.items) {
    if (!parseIdentifier(identity.id)) continue;
    const foreign = identity.project !== own;
    if (!foreign && marker?.kind !== 'generated') continue;
    const where = marker?.invocation ?? marker, uri = !foreign && where?.source ? sources.get(where.source) : undefined;
    out.push({
      id: identity.id, title: title ?? '', row: true,
      places: uri ? [{ path: resolvePath(root, uri), line: Math.max(0, (where?.line ?? 1) - 1), char: 0 }] : [],
      external: { project: identity.project, uri: foreign ? uris.get(`${identity.project} ${identity.id}`) : undefined },
    });
  }
  return out;
}
