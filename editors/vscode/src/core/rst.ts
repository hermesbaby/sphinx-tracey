import { Collector, Owner } from './collector';
import { Context, Markup, imageMode, readDirective, setRstBlocks, splitOptions } from './directives';
import { maskRst } from './inline';
import { Piece, cut, dedent, indentOf, isBlank, join, trim } from './pieces';
import { Cell, readTable } from './table';

const ADORNMENT = /^([!-/:-@[-`{-~])\1{1,}\s*$/;
const ITEM = /^([-*+\u2022]|(?:\d+|[A-Za-z]|#)[.)]|\((?:\d+|[A-Za-z]|#)\))(\s+|$)/;
const DIRECTIVE = /^\.\.\s+(?:\|[^|]+\|\s+)?([\w:+.-]+?)::(?:\s+|$)/;
const GRID = /^\+(?:-+\+)+\s*$/;
const SIMPLE = /^=+(?:\s+=+)+\s*$/;

/** Read reStructuredText. */
export class Rst implements Markup {
  readonly kind = 'rst';
  constructor(private readonly c: Collector) {}
  mask = maskRst;

  blocks = (lines: Piece[], context: Context): void => {
    const c = this.c, styles: string[] = [], sections: Owner[] = [];
    const here = () => sections[sections.length - 1] ?? context.owner;
    const noDefinitions = context.noDefinitions;
    let previous: Owner | undefined, count = 0, i = 0;
    const title = (text: Piece, style: string) => {
      let level = styles.indexOf(style);
      if (level < 0) level = styles.push(style) - 1;
      sections.length = Math.min(sections.length, level);
      const owner = c.child(here());
      sections[level] = owner;
      const { masked, valid } = c.anchors(text, this.mask(text.s));
      if (!noDefinitions) c.define(text, valid, owner);
      c.references(text, masked, owner);
      previous = undefined;
      count++;
    };
    const indented = (from: number) => {
      let j = from;
      while (j < lines.length && (isBlank(lines[j]) || indentOf(lines[j].s) > 0)) j++;
      while (j > from && isBlank(lines[j - 1])) j--;
      const body = lines.slice(from, j), width = Math.min(...body.filter(l => !isBlank(l)).map(l => indentOf(l.s)), 99);
      return { end: j, body: body.map(l => dedent(l, width)) };
    };
    while (i < lines.length) {
      const line = lines[i], s = line.s;
      if (isBlank(line)) { i++; continue; }
      if (ADORNMENT.test(s) && lines[i + 2] && ADORNMENT.test(lines[i + 2].s) && !isBlank(lines[i + 1]) && !SIMPLE.test(s)) {
        title(trim(lines[i + 1]), `^${s[0]}`); i += 3; continue;
      }
      if (lines[i + 1] && !/^\s/.test(s) && ADORNMENT.test(lines[i + 1].s) && lines[i + 1].s.trim().length >= Math.min(4, s.trim().length)) {
        title(trim(line), lines[i + 1].s[0]); i += 2; continue;
      }
      const directive = DIRECTIVE.exec(s);
      if (directive) {
        const { end, body } = indented(i + 1);
        const head: Piece[] = [trim(cut(line, directive[0].length))];
        let n = 0;
        while (n < body.length && !isBlank(body[n]) && !/^\s*:[\w-]+:(\s|$)/.test(body[n].s)
          && /^(?:image|figure|include|csv-table|table|list-table|admonition|card)$/.test(directive[1])) head.push(trim(body[n++]));
        const { options, body: content } = splitOptions(body.slice(n));
        previous = readDirective(c, this, directive[1], join(head, ' '), options, content, { owner: here(), noDefinitions });
        count++; i = Math.max(end, i + 1); continue;
      }
      if (/^\.\.(\s|$)/.test(s)) {
        const footnote = /^\.\.\s+\[[^\]]+\]\s+/.exec(s), { end, body } = indented(i + 1);
        if (footnote) {
          const owner = c.child(here());
          this.blocks([cut(line, footnote[0].length), ...body], { owner, first: owner, noDefinitions });
        }
        previous = undefined; i = Math.max(end, i + 1); continue;
      }
      if (ADORNMENT.test(s) && s.trim().length >= 4 && !SIMPLE.test(s)) { previous = undefined; i++; count++; continue; }
      if (GRID.test(s) || SIMPLE.test(s)) {
        let j = i;
        if (GRID.test(s)) while (j < lines.length && /^[+|]/.test(lines[j].s)) j++;
        else {
          let borders = 0;
          while (j < lines.length && borders < 3) {
            if (SIMPLE.test(lines[j].s)) { borders++; if (borders >= 2 && (j + 1 >= lines.length || isBlank(lines[j + 1]))) { j++; break; } }
            j++;
          }
        }
        previous = c.child(here());
        const { header, rows } = GRID.test(s) ? grid(lines.slice(i, j)) : simple(lines.slice(i, j));
        readTable(c, header[header.length - 1], rows, previous, {
          mask: this.mask, blocks: (cell, o, nd) => this.blocks(cell, { owner: o, noDefinitions: nd }),
        }, header);
        i = j; count++; continue;
      }
      if (ITEM.test(s)) {
        const list = c.child(here());
        const { items, end } = this.listItems(lines, i);
        for (const item of items) {
          const owner = c.child(list);
          this.blocks(item, { owner, first: owner, noDefinitions });
        }
        previous = list; i = end; count++; continue;
      }
      if (/^\s/.test(s)) {
        const { end, body } = indented(i), owner = c.child(here());
        this.blocks(body, { owner, first: owner, last: owner, noDefinitions });
        previous = owner; i = end; count++; continue;
      }
      const field = /^:[^:\s][^:]*:(?:\s+|$)/.exec(s);
      if (field) {
        const { end, body } = indented(i + 1), owner = c.child(here());
        this.blocks([cut(line, field[0].length), ...body], { owner, noDefinitions });
        previous = owner; i = Math.max(end, i + 1); count++; continue;
      }
      if (lines[i + 1] && !isBlank(lines[i + 1]) && indentOf(lines[i + 1].s) > 0) {
        const list = previous = c.child(here());
        while (i < lines.length && !isBlank(lines[i]) && !/^\s/.test(lines[i].s) && lines[i + 1] && !isBlank(lines[i + 1]) && indentOf(lines[i + 1].s) > 0) {
          const owner = c.child(list), { masked, valid } = c.anchors(line, this.mask(lines[i].s));
          const term = lines[i], found = term === line ? { masked, valid } : c.anchors(term, this.mask(term.s));
          if (!noDefinitions) c.define(term, found.valid, owner);
          c.references(term, found.masked, owner);
          const { end, body } = indented(i + 1);
          this.blocks(body, { owner, noDefinitions });
          i = end;
          while (i < lines.length && isBlank(lines[i])) i++;
          if (i < lines.length && (ITEM.test(lines[i].s) || /^\.\./.test(lines[i].s))) break;
        }
        count++; continue;
      }
      let j = i;
      while (j < lines.length && !isBlank(lines[j])) j++;
      const text = join(lines.slice(i, j).map(trim), '\n');
      const { masked, valid, alone } = c.anchors(text, this.mask(text.s));
      let target = c.child(here());
      if (!noDefinitions) {
        if (count === 0 && context.first) c.define(text, valid, target = context.first);
        else if (alone) { if (previous) c.define(text, valid, previous, ''); }
        else c.define(text, valid, target);
      }
      c.references(text, masked, target);
      c.prose(text, masked, target);
      previous = undefined; count++; i = j;
      if (/::$/.test(text.s)) {
        const { end } = indented(i);
        if (end > i) { previous = c.child(here()); i = end; }
      }
    }
  };

  private listItems(lines: Piece[], i: number): { items: Piece[][]; end: number } {
    const items: Piece[][] = [];
    while (i < lines.length) {
      const m = ITEM.exec(lines[i].s);
      if (!m) break;
      const width = m[1].length + Math.max(1, m[2].length), item = [cut(lines[i], m[0].length)];
      let j = i + 1;
      while (j < lines.length && (isBlank(lines[j]) || indentOf(lines[j].s) >= Math.min(width, 2))) item.push(dedent(lines[j++], width));
      items.push(item);
      i = j;
    }
    return { items, end: i };
  }

  items = (lines: Piece[]): Piece[][] => {
    const start = lines.findIndex(l => !isBlank(l));
    if (start < 0) return [];
    const width = indentOf(lines[start].s), body = lines.slice(start).map(l => dedent(l, width));
    return ITEM.test(body[0].s) ? this.listItems(body, 0).items : [];
  };
}

function grid(lines: Piece[]): { header: Cell[][]; rows: Cell[][] } {
  const border = lines[0].s.trimEnd(), columns = [...border].flatMap((c, n) => (c === '+' ? [n] : []));
  const all: Cell[][] = [];
  let header = 0, group: Piece[] = [];
  const flush = () => {
    if (!group.length) return;
    const row: Cell[] = [];
    for (let a = 0; a < columns.length - 1;) {
      let b = a + 1;
      while (b < columns.length - 1 && !group.every(l => /[|+]/.test(l.s[columns[b]] ?? ''))) b++;
      row.push(group.map(l => trim(cut(l, columns[a] + 1, columns[b]))));
      a = b;
    }
    all.push(row);
    group = [];
  };
  for (const line of lines.slice(1)) {
    if (/^\+[-=+]*\+\s*$/.test(line.s)) {
      flush();
      if (line.s.includes('=')) header = all.length;
    } else group.push(line);
  }
  return { header: all.slice(0, header), rows: all.slice(header) };
}

function simple(lines: Piece[]): { header: Cell[][]; rows: Cell[][] } {
  const starts = [...lines[0].s.matchAll(/=+/g)].map(m => [m.index, m.index + m[0].length]);
  const all: Cell[][] = [], borders = lines.filter(l => SIMPLE.test(l.s)).length;
  let header = 0, seen = 0;
  for (const line of lines) {
    if (SIMPLE.test(line.s)) { if (++seen === 2 && borders > 2) header = all.length; continue; }
    if (isBlank(line) || /^-+(?:\s+-+)*\s*$/.test(line.s)) continue;
    const cells = starts.map(([a], n) => trim(cut(line, a, n + 1 < starts.length ? starts[n + 1][0] : undefined)));
    if (isBlank(cells[0]) && all.length > header) all[all.length - 1].forEach((cell, n) => cell.push(cells[n]));
    else all.push(cells.map(cell => [cell]));
  }
  return { header: all.slice(0, header), rows: all.slice(header) };
}

setRstBlocks((c, lines, context) => new Rst(c).blocks(lines, context));
export { imageMode };
