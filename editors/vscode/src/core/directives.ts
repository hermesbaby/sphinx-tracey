import { Collector, Mode, Owner, plain } from './collector';
import { Piece, cut, dedent, indentOf, isBlank, join, trim } from './pieces';
import { Cell, CellReader, readCsv, readTable } from './table';
import { diagramWords } from './diagram';

/** What a directive needs to know about the markup language around it. */
export interface Markup {
  kind: 'markdown' | 'rst';
  mask(text: string): string;
  blocks(lines: Piece[], context: Context): void;
  /** Split a list into the lines of its items. */
  items(lines: Piece[]): Piece[][];
}
export interface Context {
  owner: Owner;
  /** Receives the anchors of the first paragraph, as in a list item. */
  first?: Owner;
  /** Receives the trailing anchor of the last paragraph, as in a quotation. */
  last?: Owner;
  noDefinitions?: boolean;
}

const TITLED = new Set(['admonition', 'card', 'grid-item-card', 'dropdown', 'tab-item', 'topic', 'sidebar', 'tab']);
const NOTES = new Set(['note', 'tip', 'hint', 'important', 'warning', 'caution', 'danger', 'error', 'attention', 'seealso', 'todo']);
const IGNORED = /^(?:code|code-block|code-cell|sourcecode|literalinclude|parsed-literal|math|raw|highlight|toctree|contents|index|doctest|testcode|testoutput|testsetup|testcleanup|productionlist|graphviz|digraph|graph|bibliography|meta|filetree|role|default-role|include-literal|auto[a-z]*|(?:tracey|trace)-.*|datatemplate.*|c:.*|cpp:.*|py:.*|js:.*|rst:.*)$/;
const LISTING = new Set(['code', 'code-block', 'sourcecode', 'literalinclude', 'code-cell']);

export function diagramMode(name: string): Mode | undefined {
  if (/^(?:uml|plantuml|puml)$/.test(name)) return 'plantuml';
  if (/^(?:mermaid|mmd)$/.test(name)) return 'mermaid';
  return undefined;
}

export function imageMode(path: string): Mode | undefined {
  if (/^[a-z][a-z0-9+.-]*:/i.test(path) || path.startsWith('//')) return undefined;
  if (/\.svg$/i.test(path)) return 'svg';
  if (/\.drawio$/i.test(path)) return 'drawio';
  return undefined;
}

/** Separate `:key: value` or YAML options from the body of a directive. */
export function splitOptions(lines: Piece[]): { options: Map<string, Piece>; body: Piece[] } {
  const options = new Map<string, Piece>();
  let i = 0;
  if (lines[0] && lines[0].s.trim() === '---') {
    const end = lines.findIndex((l, n) => n > 0 && l.s.trim() === '---');
    if (end > 0) {
      for (const l of lines.slice(1, end)) {
        const m = /^([\w-]+)\s*:\s*/.exec(l.s);
        if (m) options.set(m[1], trim(cut(l, m[0].length)));
      }
      return { options, body: lines.slice(end + 1) };
    }
  }
  let last: string | undefined;
  for (; i < lines.length; i++) {
    const m = /^\s*:([\w-]+):(?:\s+|$)/.exec(lines[i].s);
    if (m) {
      last = m[1];
      options.set(last, trim(cut(lines[i], m[0].length)));
    } else if (last && !isBlank(lines[i]) && /^\s+/.test(lines[i].s)) {
      options.set(last, join([options.get(last)!, trim(lines[i])], ' '));
    } else break;
  }
  return { options, body: lines.slice(i) };
}

const strings = (options: Map<string, Piece>) => Object.fromEntries([...options].map(([k, v]) => [k, v.s]));

/** Read one directive; returns the element that a following detached anchor identifies. */
export function readDirective(
  c: Collector, m: Markup, name: string, argument: Piece, options: Map<string, Piece>, body: Piece[], context: Context,
): Owner | undefined {
  const owner = c.child(context.owner);
  const title = (text: Piece) => {
    if (isBlank(text)) return;
    const { masked, valid } = c.anchors(text, m.mask(text.s));
    if (!context.noDefinitions) c.define(text, valid, owner);
    c.references(text, masked, owner);
  };
  const caption = options.get('caption');
  const inner = (lines = body) => m.blocks(lines, { owner, noDefinitions: context.noDefinitions });

  const diagram = diagramMode(name);
  if (diagram) {
    if (caption) title(caption);
    const path = argument.s.trim();
    if (path) c.place({ path, mode: diagram, owner });
    else diagramWords(c, diagram, join(body.length ? body : [argument], '\n'), owner, p => c.place({ path: p, mode: diagram, owner }));
    return owner;
  }
  if (name === 'include') {
    const o = strings(options), path = argument.s.trim();
    if ('literal' in o || 'code' in o) return owner;
    const rst = m.kind === 'rst' || /rst|restructuredtext/i.test(o.parser ?? '');
    c.place({ path, mode: rst ? 'rst' : 'markdown', owner: context.owner, options: o });
    return undefined;
  }
  if (name === 'eval-rst') {
    rstBlocks(c, body, context);
    return undefined;
  }
  if (name === 'figure' || name === 'image') {
    const path = argument.s.trim(), mode = imageMode(path);
    if (name === 'figure') {
      let i = 0;
      while (i < body.length && isBlank(body[i])) i++;
      let j = i;
      while (j < body.length && !isBlank(body[j])) j++;
      if (j > i) title(join(body.slice(i, j).map(trim), '\n'));
      inner(body.slice(j));
    }
    if (mode) c.place({ path, mode, owner });
    return owner;
  }
  if (name === 'table' || name === 'list-table' || name === 'csv-table') {
    title(argument);
    const reader: CellReader = {
      mask: m.mask,
      blocks: (cell, o, noDefinitions) => m.blocks(cell, { owner: o, noDefinitions }),
    };
    if (name === 'table') inner();
    else if (name === 'list-table') {
      const rows: Cell[][] = m.items(body).map(row => m.items(row));
      const n = parseInt(options.get('header-rows')?.s ?? '0', 10) || 0;
      readTable(c, rows[n - 1], rows.slice(n), owner, reader, rows.slice(0, n));
    } else {
      const o = strings(options);
      if ('url' in o) return owner;
      const header = options.get('header');
      if ('file' in o) {
        if (/\.csv$/i.test(o.file)) {
          if (header) o['header-row'] = header.s;
          c.place({ path: o.file, mode: 'csv', owner, options: o, cells: m.kind });
        }
      } else readCsvRows(c, join(body, '\n'), o, header, owner, reader);
    }
    return owner;
  }
  if (name === 'xlsx-table') { title(argument); return owner; }
  if (name === 'glossary') {
    readGlossary(c, m, body, context);
    return owner;
  }
  if (LISTING.has(name)) {
    if (caption) title(caption);
    return owner;
  }
  if (name === 'math') return owner;
  if (IGNORED.test(name)) return undefined;
  if (name === 'rubric') { c.references(argument, c.anchors(argument, m.mask(argument.s)).masked, context.owner); return undefined; }
  if (TITLED.has(name)) { title(argument); inner(); return owner; }
  if (NOTES.has(name)) { inner(isBlank(argument) ? body : [argument, ...body]); return owner; }
  inner();
  return owner;
}

export function readCsvRows(c: Collector, text: Piece, options: Record<string, string>, header: Piece | undefined, owner: Owner, reader: CellReader): void {
  const rows = readCsv(text, options);
  const n = parseInt(options['header-rows'] ?? '0', 10) || 0;
  const given = header ? readCsv(header, options)
    : options['header-row'] ? readCsv({ s: options['header-row'], at: 0 }, options) : [];
  const heads = rows.slice(0, n);
  readTable(c, heads[n - 1] ?? given[given.length - 1], rows.slice(n), owner, reader, heads);
}

function readGlossary(c: Collector, m: Markup, body: Piece[], context: Context): void {
  let i = 0;
  while (i < body.length) {
    if (isBlank(body[i]) || /^\s/.test(body[i].s)) { i++; continue; }
    const owner = c.child(context.owner), terms: Piece[] = [];
    while (i < body.length && !isBlank(body[i]) && !/^\s/.test(body[i].s)) terms.push(body[i++]);
    const start = i;
    while (i < body.length && (isBlank(body[i]) || /^\s/.test(body[i].s))) i++;
    const lines = body.slice(start, i), width = Math.min(...lines.filter(l => !isBlank(l)).map(l => indentOf(l.s)), 99);
    for (const term of terms) {
      const { masked, valid } = c.anchors(term, m.mask(term.s));
      if (!context.noDefinitions) c.define(term, valid, owner, plain(term.s));
      c.references(term, masked, owner);
    }
    m.blocks(lines.map(l => dedent(l, width)), { owner });
  }
}

// Set by rst.ts; avoids a circular import at load time.
let rstBlocks: (c: Collector, lines: Piece[], context: Context) => void = () => {};
export const setRstBlocks = (f: typeof rstBlocks) => { rstBlocks = f; };
