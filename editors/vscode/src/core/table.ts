import { Collector, Owner, plain } from './collector';
import { Piece, isBlank, join, offsetOf } from './pieces';
import { EMPTY_CELLS, Predicate } from './vocabulary';
import { parseIdentifier, scanReferences } from './syntax';

export type Cell = Piece[];
export interface CellReader {
  mask(text: string): string;
  /** Paragraphs of a cell if it consists of nothing else. */
  blocks(cell: Cell, owner: Owner, noDefinitions: boolean): void;
}

const paragraphs = (cell: Cell): Piece[] => {
  const out: Piece[][] = [];
  let open = false;
  for (const line of cell) {
    if (isBlank(line)) { open = false; continue; }
    if (!open) out.push([]);
    out[out.length - 1].push(line);
    open = true;
  }
  return out.map(p => join(p, '\n'));
};

/** Table rows are items if the first cell starts or the last cell ends with an anchor. */
export function readTable(c: Collector, header: Cell[] | undefined, rows: Cell[][], table: Owner, reader: CellReader, headerRows: Cell[][] = []): void {
  const predicates: (Predicate | undefined)[] = (header ?? []).map(cell =>
    c.vocabulary.find(plain(cell.map(p => p.s).join(' '))));
  for (const row of headerRows) for (const cell of row) reader.blocks(cell, table, true);
  for (const row of rows) {
    const owner = c.child(table);
    const first = paragraphs(row[0] ?? [])[0], last = paragraphs(row[row.length - 1] ?? []).pop();
    const texts = row.map((cell, n) => (predicates[n] ? '' : plain(cell.map(p => p.s).join(' '))));
    const title = texts.find(Boolean) ?? '';
    for (const [text, leading] of [[first, true], [last, false]] as const) {
      if (!text) continue;
      const { valid, masked } = c.anchors(text, reader.mask(text.s));
      const fitting = valid.filter(a => leading ? !masked.slice(0, a.at).trim() : !masked.slice(a.at + a.text.length).trim());
      c.define(text, fitting, owner, title, true);
    }
    const defined = owner.id !== undefined;
    let rowSubject: string | undefined;
    row.forEach((cell, n) => {
      const predicate = predicates[n];
      const content = paragraphs(cell);
      if (n === 0 && !defined && content.length === 1) {
        const text = content[0].s.trim(), words = scanReferences(reader.mask(content[0].s));
        if (words.length === 1 && words[0].id === text && parseIdentifier(text)) rowSubject = text;
      }
      if (!predicate) { reader.blocks(cell, owner, true); return; }
      if (!content.length) return;
      const text = join(content, ' ');
      const { masked } = c.anchors(text, reader.mask(text.s));
      c.references(text, masked, owner);
      const flat = masked.replace(/\n/g, ' ');
      if (EMPTY_CELLS.has(flat.trim())) return;
      const declaration = c.vocabulary.parse(flat);
      if (!declaration) return;
      const own = declaration.predicate;
      if (own && (own.type !== predicate.type
        || (own.direction !== predicate.direction && predicate.direction !== 'neutral' && own.direction !== 'neutral'))) return;
      const effective = own && own.direction !== 'neutral' ? own : predicate;
      c.statement(text, 0, { ...declaration, predicate: effective }, owner, undefined, n && !defined ? rowSubject : undefined);
    });
  }
}

/** Fields of delimiter-separated text with the position of every character. */
export function readCsv(text: Piece, options: Record<string, string>): Cell[][] {
  const named: Record<string, string> = { tab: '\t', space: ' ' };
  const char = (key: string, fallback: string | undefined) => {
    const v = options[key]?.trim();
    if (!v) return fallback;
    const code = /^(?:0x|\\x|U\+|\\u)([0-9a-f]+)$/i.exec(v);
    return named[v] ?? (code ? String.fromCharCode(parseInt(code[1], 16)) : v[0]);
  };
  const delimiter = char('delim', ',')!, quote = char('quote', '"')!, escape = char('escape', undefined);
  const skip = !('keepspace' in options);
  const rows: Cell[][] = [];
  let row: Cell[] = [], s = '', map: number[] = [], state: 'start' | 'plain' | 'quoted' | 'after' = 'start', any = false;
  const add = (i: number) => { s += text.s[i]; map.push(offsetOf(text, i)); };
  const field = () => {
    const whole: Piece = { s, at: map[0] ?? 0, map };
    const lines: Piece[] = [];
    let start = 0;
    for (let i = 0; i <= s.length; i++) {
      if (i === s.length || s[i] === '\n') {
        lines.push({ s: s.slice(start, i).replace(/\r$/, ''), at: map[start] ?? whole.at, map: map.slice(start, i) });
        start = i + 1;
      }
    }
    row.push(lines);
    s = ''; map = []; state = 'start';
  };
  for (let i = 0; i < text.s.length; i++) {
    const c = text.s[i];
    if (state !== 'after' && escape && c === escape && i + 1 < text.s.length) { add(++i); if (state === 'start') state = 'plain'; any = true; continue; }
    if (state === 'quoted') {
      if (c !== quote) add(i);
      else if (text.s[i + 1] === quote && !escape) add(i++);
      else state = 'after';
      continue;
    }
    if (state === 'start' && skip && c === ' ') continue;
    if (state === 'start' && c === quote) { state = 'quoted'; any = true; continue; }
    if (c === delimiter) { field(); any = true; continue; }
    if (c === '\r') continue;
    if (c === '\n') {
      if (any || s) { field(); rows.push(row); }
      row = []; any = false;
      continue;
    }
    add(i); state = 'plain'; any = true;
  }
  if (any || s) { field(); rows.push(row); }
  return rows;
}
