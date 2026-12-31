import { Collector, Owner, plain } from './collector';
import { Context, Markup, imageMode, readDirective, splitOptions, diagramMode } from './directives';
import { diagramWords } from './diagram';
import { ALL_FEATURES, Features, maskMarkdown } from './inline';
import { Piece, cut, dedent, indentOf, isBlank, join, trim } from './pieces';
import { Cell, readTable } from './table';

const FENCE = /^ {0,3}(`{3,}|~{3,}|:{3,})\s*(.*?)\s*$/;
const HEADING = /^ {0,3}(#{1,6})(?:[ \t]+|$)/;
const RULE = /^ {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$/;
const ITEM = /^( {0,3})([-*+]|\d{1,9}[.)])([ \t]+|$)/;
const DELIMITER = /^ {0,3}\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$/;
const DESCRIPTION = /^ {0,3}[:~][ \t]+(?=\S)/;
const TARGET = /^ {0,3}\([^()\n]+\)=[ \t]*$/;
const HTML_BLOCK = /^ {0,3}<(?:\/?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)(?:\s|\/?>|$)|[?!])/i;
const HTML_LITERAL = /^ {0,3}<(script|pre|style|textarea)(?:\s|>|$)/i;
const HTML_LONE = /^ {0,3}<\/?[A-Za-z][A-Za-z0-9-]*(?:\s+[^<>]*)?\/?>\s*$/;

/** Read MyST Markdown. */
export class Markdown implements Markup {
  readonly kind = 'markdown';
  constructor(private readonly c: Collector, private readonly features: Features = ALL_FEATURES) {}

  mask = (text: string): string => maskMarkdown(text, this.features);

  document(lines: Piece[], owner: Owner): void {
    if (lines[0]?.s.trimEnd() === '---') {
      const end = lines.findIndex((l, n) => n > 0 && /^(?:---|\.\.\.)\s*$/.test(l.s));
      if (end > 0) lines = lines.slice(end + 1);
    }
    this.blocks(lines, { owner });
  }

  blocks = (lines: Piece[], context: Context): void => {
    const c = this.c;
    const sections: { level: number; owner: Owner }[] = [];
    const here = () => sections[sections.length - 1]?.owner ?? context.owner;
    /** The element that a detached anchor identifies. */
    let previous: Owner | undefined;
    let count = 0;
    const heading = (text: Piece, level: number) => {
      while (sections.length && sections[sections.length - 1].level >= level) sections.pop();
      const owner = c.child(here());
      sections.push({ level, owner });
      const { masked, valid } = c.anchors(text, this.mask(text.s));
      if (!context.noDefinitions) c.define(text, valid, owner);
      c.references(text, masked, owner);
      previous = undefined;
      count++;
    };
    let i = 0;
    while (i < lines.length) {
      const line = lines[i];
      if (isBlank(line)) { i++; continue; }
      const next = this.block(lines, i, context, here, previous, count, heading);
      if (next.previous !== null) previous = next.previous;
      if (next.counts) count++;
      i = Math.max(next.end, i + 1);
    }
  };

  private block(
    lines: Piece[], i: number, context: Context, here: () => Owner, previous: Owner | undefined, count: number,
    heading: (text: Piece, level: number) => void,
  ): { end: number; previous: Owner | undefined | null; counts?: boolean } {
    const c = this.c, line = lines[i], s = line.s, plainContext = { owner: here(), noDefinitions: context.noDefinitions };
    if (indentOf(s) >= 4) {
      let j = i;
      while (j < lines.length && (isBlank(lines[j]) || indentOf(lines[j].s) >= 4)) j++;
      return { end: j, previous: c.child(here()), counts: true };
    }
    if (/^ {0,3}%/.test(s) || TARGET.test(s)) return { end: i + 1, previous: undefined };
    if (/^\+\+\+/.test(s) || RULE.test(s)) return { end: i + 1, previous: undefined, counts: true };
    if (/^ {0,3}\{[^{}`]+\}\s*$/.test(s)) return { end: i + 1, previous: null };
    if (/^ {0,3}<!--/.test(s)) {
      let j = i;
      while (j < lines.length && !lines[j].s.includes('-->')) j++;
      return { end: j + 1, previous: undefined };
    }
    const fence = FENCE.exec(s);
    if (fence && !(fence[1][0] === '`' && fence[2].includes('`') && !fence[2].startsWith('{')) && (fence[1][0] !== ':' || this.features.colonFence)) {
      return this.fence(lines, i, fence, plainContext);
    }
    if (this.features.dollarmath && /^ {0,3}\$\$/.test(s)) {
      let j = i;
      if (!/\$\$.*\$\$/.test(s)) { j++; while (j < lines.length && !lines[j].s.includes('$$')) j++; }
      if (j < lines.length) return { end: j + 1, previous: c.child(here()), counts: true };
    }
    const html = HTML_LITERAL.exec(s);
    if (html) {
      let j = i;
      while (j < lines.length && !new RegExp(`</${html[1]}>`, 'i').test(lines[j].s)) j++;
      return { end: j + 1, previous: undefined, counts: true };
    }
    if (HTML_BLOCK.test(s) || HTML_LONE.test(s)) {
      let j = i;
      while (j < lines.length && !isBlank(lines[j])) j++;
      return { end: j, previous: undefined, counts: true };
    }
    const head = HEADING.exec(s);
    if (head) {
      const text = cut(line, head[0].length), closed = /(?:^|[ \t]+)#+[ \t]*$/.exec(text.s);
      heading(trim(closed ? cut(text, 0, closed.index) : text), head[1].length);
      return { end: i + 1, previous: undefined };
    }
    if (/^ {0,3}>/.test(s)) {
      let j = i;
      const inner: Piece[] = [];
      while (j < lines.length && !isBlank(lines[j]) && (/^ {0,3}>/.test(lines[j].s) || !this.starts(lines, j))) {
        const m = /^ {0,3}> ?/.exec(lines[j].s);
        inner.push(m ? cut(lines[j], m[0].length) : lines[j]);
        j++;
      }
      const owner = c.child(here());
      this.blocks(inner, { owner, first: owner, last: owner, noDefinitions: context.noDefinitions });
      return { end: j, previous: owner, counts: true };
    }
    if (ITEM.test(s)) return this.list(lines, i, plainContext);
    if (this.isTable(lines, i)) return this.table(lines, i, plainContext);
    const footnote = /^ {0,3}\[\^[^\]\s]+\]:[ \t]*/.exec(s);
    if (footnote) {
      let j = i + 1;
      while (j < lines.length && (isBlank(lines[j]) || indentOf(lines[j].s) >= 4 || (!isBlank(lines[j - 1]) && !this.starts(lines, j)))) j++;
      const owner = c.child(here());
      this.blocks([cut(line, footnote[0].length), ...lines.slice(i + 1, j).map(l => dedent(l, 4))],
        { owner, first: owner, noDefinitions: context.noDefinitions });
      return { end: j, previous: undefined, counts: true };
    }
    if (/^ {0,3}\[[^\]]+\]:[ \t]*\S/.test(s)) return { end: i + 1, previous: null };
    if (this.features.deflist && this.isTerm(lines, i)) return this.definitionList(lines, i, plainContext);
    return this.paragraph(lines, i, context, here(), previous, count, heading);
  }

  private paragraph(
    lines: Piece[], i: number, context: Context, owner: Owner, previous: Owner | undefined, count: number,
    heading: (text: Piece, level: number) => void,
  ) {
    const c = this.c;
    let j = i + 1;
    while (j < lines.length && !isBlank(lines[j])) {
      const under = /^ {0,3}(=+|-+)[ \t]*$/.exec(lines[j].s);
      if (under) {
        heading(join(lines.slice(i, j).map(trim), '\n'), under[1][0] === '=' ? 1 : 2);
        return { end: j + 1, previous: undefined };
      }
      if (this.starts(lines, j) || this.isTable(lines, j) || (this.features.deflist && this.isTerm(lines, j))) break;
      j++;
    }
    const text = join(lines.slice(i, j).map(trim), '\n');
    const images: string[] = [];
    const { masked, valid, alone } = c.anchors(text, maskMarkdown(text.s, this.features, uri => images.push(uri)));
    let target = c.child(owner), after: Owner | undefined;
    if (!context.noDefinitions) {
      const last = !lines.slice(j).some(l => !isBlank(l));
      if (count === 0 && context.first) c.define(text, valid, target = context.first);
      else if (last && context.last && !alone && valid.length && valid.every(a => !masked.slice(a.at + a.text.length).trim())) {
        c.define(text, valid, target = context.last);
      } else if (alone) {
        if (previous) c.define(text, valid, previous, '');
      } else c.define(text, valid, target);
    }
    c.references(text, masked, target);
    c.prose(text, masked, target);
    for (const uri of images) {
      const mode = imageMode(uri);
      if (mode) c.place({ path: uri, mode, owner: target });
    }
    if (images.length && !masked.replace(/\uFFFC/g, '').trim()) after = target;
    return { end: j, previous: after, counts: true };
  }

  /** Whether a line interrupts a paragraph. */
  private starts(lines: Piece[], i: number): boolean {
    const s = lines[i].s;
    if (indentOf(s) >= 4) return false;
    const item = ITEM.exec(s);
    if (item) return s.trim().length > item[2].length && (/^[-*+]$/.test(item[2]) || /^1[.)]$/.test(item[2]));
    const fence = FENCE.exec(s);
    if (fence && !(fence[1][0] === '`' && fence[2].includes('`') && !fence[2].startsWith('{'))) return fence[1][0] !== ':' || this.features.colonFence;
    return HEADING.test(s) || RULE.test(s) || /^ {0,3}(?:>|<!--|%)/.test(s) || /^\+\+\+/.test(s) || HTML_BLOCK.test(s) || HTML_LITERAL.test(s) || TARGET.test(s)
      || (this.features.dollarmath && /^ {0,3}\$\$/.test(s));
  }

  private fence(lines: Piece[], i: number, fence: RegExpExecArray, context: Context) {
    const c = this.c, mark = fence[1], indent = indentOf(lines[i].s);
    const close = new RegExp(`^ {0,3}\\${mark[0]}{${mark.length},}[ \\t]*$`);
    let j = i + 1;
    while (j < lines.length && !close.test(lines[j].s)) j++;
    const body = lines.slice(i + 1, j).map(l => dedent(l, indent)), end = j + 1;
    const info = trim(cut(lines[i], lines[i].s.indexOf(mark) + mark.length));
    const directive = /^\{([\w:+.-]+)\}[ \t]*/.exec(info.s);
    if (directive) {
      const { options, body: content } = splitOptions(body);
      const previous = readDirective(c, this, directive[1], cut(info, directive[0].length), options, content, context);
      return { end, previous, counts: true };
    }
    const owner = c.child(context.owner);
    if (mark[0] === ':') this.blocks(body, { owner, noDefinitions: context.noDefinitions });
    else {
      const mode = diagramMode(info.s.split(/[\s{]/)[0]);
      if (mode) diagramWords(c, mode, join(body.length ? body : [info], '\n'), owner, path => c.place({ path, mode, owner }));
    }
    return { end, previous: owner, counts: true };
  }

  /** Collect the items of the list that starts at `i`. */
  private listItems(lines: Piece[], i: number): { items: Piece[][]; end: number } {
    const items: Piece[][] = [];
    const kind = (m: RegExpExecArray) => m[2][m[2].length - 1];
    const type = kind(ITEM.exec(lines[i].s)!);
    while (i < lines.length) {
      const m = ITEM.exec(lines[i].s);
      if (!m || kind(m) !== type || RULE.test(lines[i].s)) break;
      const gap = indentOf(lines[i].s.slice(m[1].length + m[2].length));
      const width = m[1].length + m[2].length + (gap >= 5 || gap === 0 ? 1 : gap);
      const item = [cut(lines[i], Math.min(width, m[0].length))];
      let j = i + 1;
      while (j < lines.length) {
        if (isBlank(lines[j])) {
          let k = j;
          while (k < lines.length && isBlank(lines[k])) k++;
          if (k >= lines.length || indentOf(lines[k].s) < width) break;
          while (j < k) item.push(cut(lines[j++], 0, 0));
          continue;
        }
        if (indentOf(lines[j].s) >= width) { item.push(dedent(lines[j++], width)); continue; }
        // A lazy continuation belongs to an open paragraph only.
        if (isBlank(lines[j - 1]) || this.starts(lines, j) || ITEM.test(lines[j].s)) break;
        item.push(trim(lines[j++]));
      }
      items.push(item);
      i = j;
      let k = i;
      while (k < lines.length && isBlank(lines[k])) k++;
      if (k < lines.length && ITEM.test(lines[k].s)) i = k;
    }
    return { items, end: i };
  }

  items = (lines: Piece[]): Piece[][] => {
    const start = lines.findIndex(l => !isBlank(l));
    return start >= 0 && ITEM.test(lines[start].s) ? this.listItems(lines, start).items : [];
  };

  private list(lines: Piece[], i: number, context: Context) {
    const { items, end } = this.listItems(lines, i), list = this.c.child(context.owner);
    for (const item of items) {
      const owner = this.c.child(list);
      const task = /^\[[ xX]\]\s+/.exec(item[0].s);
      if (task) item[0] = cut(item[0], task[0].length);
      this.blocks(item, { owner, first: owner, noDefinitions: context.noDefinitions });
    }
    return { end, previous: list, counts: true };
  }

  private cells(line: Piece): Cell[] {
    const row = trim(line), cells: Cell[] = [];
    let start = row.s.startsWith('|') ? 1 : 0;
    for (let i = start; i <= row.s.length; i++) {
      if (row.s[i] === '\\') { i++; continue; }
      if (row.s[i] === '|' || (i === row.s.length && start < i)) {
        cells.push([trim(cut(row, start, i))]);
        start = i + 1;
      }
    }
    return cells;
  }

  private isTable(lines: Piece[], i: number): boolean {
    return i + 1 < lines.length && lines[i].s.includes('|') && indentOf(lines[i].s) < 4 && lines[i + 1].s.includes('-')
      && /[|:]/.test(lines[i + 1].s) && DELIMITER.test(lines[i + 1].s)
      && this.cells(lines[i]).length === this.cells(lines[i + 1]).length;
  }

  private table(lines: Piece[], i: number, context: Context) {
    const header = this.cells(lines[i]);
    let j = i + 2;
    // An anchor below a table without a blank line would be a stray row.
    while (j < lines.length && !isBlank(lines[j]) && !this.starts(lines, j)) j++;
    const rows = lines.slice(i + 2, j).filter(l => l.s.includes('|')).map(l => this.cells(l).slice(0, header.length));
    const owner = this.c.child(context.owner);
    readTable(this.c, header, rows, owner, {
      mask: this.mask,
      blocks: (cell, o, noDefinitions) => this.blocks(cell, { owner: o, noDefinitions }),
    }, [header]);
    return { end: j, previous: owner, counts: true };
  }

  private isTerm(lines: Piece[], i: number): boolean {
    if (isBlank(lines[i]) || indentOf(lines[i].s) >= 4) return false;
    let j = i + 1;
    if (j < lines.length && isBlank(lines[j])) j++;
    return j < lines.length && DESCRIPTION.test(lines[j].s);
  }

  private definitionList(lines: Piece[], i: number, context: Context) {
    const c = this.c, list = c.child(context.owner);
    while (i < lines.length && !isBlank(lines[i]) && this.isTerm(lines, i)) {
      const owner = c.child(list), term = trim(lines[i]);
      const { masked, valid } = c.anchors(term, this.mask(term.s));
      if (!context.noDefinitions) c.define(term, valid, owner);
      c.references(term, masked, owner);
      i++;
      for (;;) {
        let k = i;
        while (k < lines.length && isBlank(lines[k])) k++;
        const m = k < lines.length ? DESCRIPTION.exec(lines[k].s) : null;
        if (!m) break;
        const width = m[0].length, body = [cut(lines[k], width)];
        // An entry that consists of `^ID` and its definition has no title of its own.
        const item = owner.id !== undefined ? c.definitions[c.definitions.length - 1] : undefined;
        if (item?.owner === owner && !item.title) item.title = plain(body[0].s);
        let j = k + 1;
        while (j < lines.length) {
          if (isBlank(lines[j])) {
            let n = j;
            while (n < lines.length && isBlank(lines[n])) n++;
            if (n >= lines.length || indentOf(lines[n].s) < Math.min(width, 2)) break;
            while (j < n) body.push(cut(lines[j++], 0, 0));
            continue;
          }
          if (DESCRIPTION.test(lines[j].s) || this.isTerm(lines, j)) break;
          if (indentOf(lines[j].s) >= 1) body.push(dedent(lines[j], width));
          else if (!isBlank(lines[j - 1]) && !this.starts(lines, j)) body.push(lines[j]);
          else break;
          j++;
        }
        this.blocks(body, { owner, noDefinitions: context.noDefinitions });
        i = j;
      }
      let k = i;
      while (k < lines.length && isBlank(lines[k])) k++;
      if (k < lines.length && this.isTerm(lines, k) && !this.starts(lines, k)) i = k;
      else break;
    }
    return { end: i, previous: list, counts: true };
  }
}
