import { Collector, Mode, Owner } from './collector';
import { readCsvRows } from './directives';
import { diagramWords } from './diagram';
import { ALL_FEATURES, Features, maskMarkdown, maskRst } from './inline';
import { Markdown } from './markdown';
import { Rst } from './rst';
import { Piece, piece, splitLines } from './pieces';
import { scanReferences } from './syntax';
import { Vocabulary } from './vocabulary';

/** Zero-based, in UTF-16 units, as in VS Code. */
export interface Position { line: number; char: number }
/** An identifier, `null` for ambiguous, `undefined` to inherit from the place of inclusion. */
export type OwnerId = string | null | undefined;

export interface Definition extends Position { id: string; title: string; row: boolean }
export interface Mention extends Position { id: string; owner: OwnerId }
export interface Statement extends Position {
  type: string; subjectIsSource?: boolean; neutral?: import('./vocabulary').Predicate;
  subject?: string; rowSubject?: string; owner: OwnerId; targets: string[];
}
export interface Inclusion { path: string; mode: Mode; owner: OwnerId; options?: Record<string, string>; cells?: 'markdown' | 'rst' }
export interface FileScan { definitions: Definition[]; mentions: Mention[]; statements: Statement[]; inclusions: Inclusion[] }

export interface ScanOptions {
  mode: Mode; vocabulary: Vocabulary; features?: Features;
  /** Options of the directive that includes the file. */
  options?: Record<string, string>; cells?: 'markdown' | 'rst'; document?: boolean;
}

const resolve = (owner: Owner | undefined): OwnerId => {
  for (; owner; owner = owner.parent) {
    if (owner.id !== undefined) return owner.id;
    if (owner.none) return null;
  }
  return undefined;
};

/** Apply the options of an include directive. */
function select(lines: Piece[], o: Record<string, string> = {}): Piece[] {
  const n = (key: string) => (o[key] === undefined || o[key] === '' ? undefined : parseInt(o[key], 10));
  lines = lines.slice(n('start-line') ?? 0, n('end-line'));
  if (o['start-after']) {
    const i = lines.findIndex(l => l.s.includes(o['start-after']));
    if (i >= 0) lines = lines.slice(i + 1);
  }
  if (o['end-before']) {
    const i = lines.findIndex(l => l.s.includes(o['end-before']));
    if (i >= 0) lines = lines.slice(0, i);
  }
  return lines;
}

export function lineStarts(text: string): number[] {
  const starts = [0];
  for (const m of text.matchAll(/\r\n|\n|\r/g)) starts.push(m.index + m[0].length);
  return starts;
}

export function scan(source: string, { mode, vocabulary, features = ALL_FEATURES, options = {}, cells, document }: ScanOptions): FileScan {
  const bom = source.charCodeAt(0) === 0xfeff ? 1 : 0;
  const text = piece(source.slice(bom), bom), starts = lineStarts(source);
  const position = (at: number): Position => {
    let a = 0, b = starts.length - 1;
    while (a < b) { const m = (a + b + 1) >> 1; if (starts[m] <= at) a = m; else b = m - 1; }
    // VS Code hides a byte order mark.
    return { line: a, char: at - starts[a] - (a === 0 ? bom : 0) };
  };
  const c = new Collector(vocabulary);
  if (mode === 'text') {
    return {
      definitions: [], statements: [], inclusions: [],
      mentions: scanReferences(text.s).filter(w => /\d$/.test(w.id)).map(w => ({ id: w.id, owner: undefined, ...position(w.at + bom) })),
    };
  }
  if (mode === 'markdown') {
    const m = new Markdown(c, features), lines = select(splitLines(text), options);
    if (document) m.document(lines, c.root); else m.blocks(lines, { owner: c.root });
  } else if (mode === 'rst') new Rst(c).blocks(select(splitLines(text), options), { owner: c.root });
  else if (mode === 'csv') {
    const markup = cells === 'rst' ? new Rst(c) : new Markdown(c, features);
    readCsvRows(c, text, options, undefined, c.root, {
      mask: cells === 'rst' ? maskRst : t => maskMarkdown(t, features),
      blocks: (cell, owner, noDefinitions) => markup.blocks(cell, { owner, noDefinitions }),
    });
  } else diagramWords(c, mode, text, c.root, path => c.place({ path, mode, owner: c.root }));

  return {
    definitions: c.definitions.filter(d => !d.dropped).map(d => ({ id: d.id, title: d.title, row: !!d.row, ...position(d.at) })),
    mentions: c.words.map(w => ({ id: w.id, owner: resolve(w.owner), ...position(w.at) })),
    statements: c.statements.map(s => {
      const p = s.declaration.predicate!;
      return {
        type: s.type ?? p.type, subjectIsSource: p.direction === 'neutral' ? undefined : p.direction === 'forward',
        neutral: p.direction === 'neutral' ? p : undefined, subject: s.declaration.subject?.id, rowSubject: s.rowSubject,
        owner: resolve(s.owner), targets: s.declaration.targets.map(t => t.id), ...position(s.at),
      };
    }),
    inclusions: c.placements.map(p => ({ ...p, owner: resolve(p.owner) })),
  };
}
