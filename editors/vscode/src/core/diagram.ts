import { inflateRawSync } from 'node:zlib';
import { Collector, Mode, Owner } from './collector';
import { Piece, cut, join, offsetOf, splitLines } from './pieces';
import { Element, attribute, hidden, isElement, parseXml } from './xml';

/*
 * Labels of diagrams. Like Tracey, this reads visible text only and defines
 * nothing. Unlike Tracey, it skips a statement that it does not understand
 * instead of the whole diagram: navigation should rather find too much.
 */

const ALIAS = '[\\w.-]+', QUOTED = '"((?:\\\\.|[^"\\\\])*)"';
const DECL = 'component|class|actor|participant|rectangle|state|database|usecase|node|queue|interface|package|boundary|control|entity|collections|artifact|folder|frame|cloud|file|storage|card|agent|object|enum|abstract';
const plantuml = [
  `^\\s*(?:${DECL})\\s+${QUOTED}`,
  '^\\s*(?:(?:component|rectangle)\\s+)?\\[([^\\]]+)\\]',
  `^\\s*${ALIAS}\\s*[<ox]?[\\-.]+[<>ox]*\\s*${ALIAS}\\s*:\\s*(.+)`,
  `^\\s*note\\s+${QUOTED}`,
  '^\\s*(?:title|caption|header|footer|legend)\\s+(.+)',
  '^\\s*note\\s+(?:left|right|top|bottom|over)\\b[^:]*:\\s*(.+)',
  `^\\s*(?:${DECL})\\s+(${ALIAS})(?:\\s+as\\s+${ALIAS})?\\s*(?:\\{)?\\s*$`,
  '^\\s*:(.+);\\s*$',
].map(p => new RegExp(p, 'dis'));
const sequence = [
  `^\\s*(?:participant|actor)\\s+${ALIAS}\\s+as\\s+(.+)`,
  `^\\s*(?:participant|actor)\\s+(${ALIAS})\\s*$`,
  `^\\s*${ALIAS}\\s*[-]+(?:>>?|x)\\s*[+-]?${ALIAS}\\s*:\\s*(.+)`,
  '^\\s*note\\s+(?:over|left of|right of)\\s+[^:]+:\\s*(.+)',
  '^\\s*(?:loop|alt|else|opt|par|and|critical|option|break)\\s+(.+)',
].map(p => new RegExp(p, 'dis'));
const SHAPES: [string, string][] = [['[[', ']]'], ['((', '))'], ['([', '])'], ['[(', ')]'], ['{{', '}}'], ['[', ']'], ['(', ')'], ['{', '}']];

function* first(patterns: RegExp[], statement: Piece): Generator<Piece> {
  for (const p of patterns) {
    const m = p.exec(statement.s);
    if (m) { const [a, b] = m.indices![1]; yield cut(statement, a, b); return; }
  }
}

/** Statements without comments; a quoted label may span several lines. */
function statements(lines: Piece[], marker: string): Piece[] {
  const out: Piece[] = [];
  let buffer: Piece[] = [], quoted = false;
  for (const line of lines) {
    let end = line.s.length;
    for (let i = 0; i < line.s.length; i++) {
      const c = line.s[i];
      if (c === '\\') { i++; continue; }
      if (c === '"') quoted = !quoted;
      else if (!quoted && line.s.startsWith(marker, i) && (marker !== "'" || i === 0 || /\s/.test(line.s[i - 1]))) { end = i; break; }
    }
    buffer.push(cut(line, 0, end));
    if (quoted) continue;
    out.push(join(buffer, '\n'));
    buffer = [];
  }
  return out;
}

function* flowchart(statement: Piece): Generator<Piece> {
  const s = statement.s;
  if (/^\s*(?:classDef|class|style|linkStyle|click|direction)\b/.test(s)) return;
  const node = new RegExp(`(?<![\\w.-])${ALIAS}\\s*(\\[\\[|\\(\\(|\\(\\[|\\[\\(|\\{\\{|\\[|\\(|\\{)`, 'g');
  const edge = /[-=.][-=.>ox]+\|([^|]+)\||--\s+([^|]+?)\s+--+>/dg;
  let at = 0, seen = false;
  for (;;) {
    node.lastIndex = edge.lastIndex = at;
    const n = node.exec(s), e = edge.exec(s);
    if (e && (!n || e.index < n.index)) {
      const [a, b] = e.indices![e[1] !== undefined ? 1 : 2]!;
      yield cut(statement, a, b);
      at = edge.lastIndex; seen = true;
      continue;
    }
    if (!n) break;
    seen = true;
    let a = n.index + n[0].length;
    while (/\s/.test(s[a] ?? '')) a++;
    const close = SHAPES.find(([open]) => open === n[1])![1];
    const label = s[a] === '"' ? /^"((?:\\.|[^"\\])*)"/s.exec(s.slice(a)) : null;
    const b = label ? a + label[0].length : s.indexOf(close, a);
    if (b < 0) break;
    yield label ? cut(statement, a + 1, b - 1) : cut(statement, a, b);
    at = s.indexOf(close, b);
    if (at < 0) break;
    at += close.length;
  }
  const subgraph = /^\s*subgraph\s+(.+?)\s*$/d.exec(s);
  if (!seen && subgraph) { const [a, b] = subgraph.indices![1]; yield cut(statement, a, b); }
}

function* textLabels(kind: 'plantuml' | 'mermaid', text: Piece, include: (path: string) => void): Generator<Piece> {
  let comment = false, matter = false;
  const lines: Piece[] = [];
  splitLines(text).forEach(line => {
    const s = line.s.trim();
    if (kind === 'plantuml') {
      if (s.startsWith("/'")) { comment = !s.slice(2).includes("'/"); return; }
      if (comment) { if (s.includes("'/")) comment = false; return; }
      const m = /^!include(?:sub|_once|_many)?\s+([^\s<!]+)/.exec(s);
      if (m) { if (!/^[a-z]+:/i.test(m[1])) include(m[1]); return; }
      if (s.startsWith('!')) return;
    } else {
      if (s === '---') { matter = !matter; return; }
      if (matter) return;
    }
    lines.push(line);
  });
  let mode: 'flow' | 'sequence' | 'other' | undefined, end: RegExp | undefined;
  for (const statement of statements(lines, kind === 'plantuml' ? "'" : '%%')) {
    const s = statement.s.trim();
    if (!s) continue;
    if (kind === 'plantuml') {
      if (end) { if (end.test(s)) end = undefined; else yield statement; continue; }
      if (/^note\s+(?:left|right|top|bottom|over)\b[^:]*$/i.test(s)) { end = /^end\s*note$/i; continue; }
      if (/^(?:legend|title|header|footer|caption)$/i.test(s)) { end = new RegExp(`^end\\s*${s}$`, 'i'); continue; }
      if (!s.startsWith('@')) yield* first(plantuml, statement);
    } else if (!mode) {
      mode = /^(?:flowchart|graph)\b/.test(s) ? 'flow' : s === 'sequenceDiagram' ? 'sequence' : 'other';
    } else if (mode === 'flow') yield* flowchart(statement);
    else if (mode === 'sequence') yield* first(sequence, statement);
    else yield statement;
  }
}

/** The visible text of an HTML label. */
function htmlText(label: Piece): Piece {
  if (!/<[A-Za-z/]/.test(label.s)) return label;
  const parts: Piece[] = [];
  const visit = (e: Element) => {
    const block = /^(?:br|p|div|li)$/i.test(e.name);
    if (/^(?:script|style)$/i.test(e.name) || hidden(e)) return;
    if (block) parts.push({ s: ' ', at: e.at, map: [e.at] });
    for (const child of e.children) if (isElement(child)) visit(child); else parts.push(child);
    if (block) parts.push({ s: ' ', at: e.at, map: [e.at] });
  };
  visit(parseXml(label, true));
  return parts.length ? join(parts, '') : cut(label, 0, 0);
}

function* drawio(root: Element): Generator<Piece> {
  const find = (e: Element, name: string): Element | undefined => e.children.find((c): c is Element => isElement(c) && c.name === name);
  const top = root.name ? root : find(root, 'mxfile') ?? find(root, 'mxGraphModel');
  if (!top) return;
  const pages = top.name === 'mxGraphModel' ? [top] : top.children.filter((c): c is Element => isElement(c) && c.name === 'diagram');
  for (const page of pages) {
    let model = page.name === 'mxGraphModel' ? page : find(page, 'mxGraphModel');
    if (!model) {
      // A compressed page: all of its labels stand at the start of its data.
      const data = page.children.find((c): c is Piece => !isElement(c) && !!c.s.trim());
      if (!data) continue;
      try {
        const xml = decodeURIComponent(inflateRawSync(Buffer.from(data.s.trim(), 'base64'), { maxOutputLength: 32 << 20 }).toString('latin1'));
        const at = offsetOf(data, data.s.length - data.s.trimStart().length);
        model = find(parseXml({ s: xml, at, map: new Array<number>(xml.length).fill(at) }), 'mxGraphModel');
      } catch { continue; }
      if (!model) continue;
    }
    const cells: { cell: Element; inner: Element }[] = [], byId = new Map<string, { cell: Element; inner: Element }>();
    const visit = (e: Element) => {
      for (const child of e.children) {
        if (!isElement(child)) continue;
        if (/^(?:mxCell|object|UserObject)$/.test(child.name)) {
          const record = { cell: child, inner: child.name === 'mxCell' ? child : find(child, 'mxCell') ?? child };
          cells.push(record);
          for (const id of [attribute(child, 'id'), attribute(record.inner, 'id')]) if (id) byId.set(id, record);
          if (child.name !== 'mxCell') continue;
        }
        visit(child);
      }
    };
    visit(model);
    for (const record of cells) {
      const seen = new Set<unknown>();
      let visible = true;
      for (let r: typeof record | undefined = record; r && !seen.has(r); r = byId.get(attribute(r.inner, 'parent') ?? attribute(r.cell, 'parent') ?? '')) {
        seen.add(r);
        if (attribute(r.cell, 'visible') === '0' || attribute(r.inner, 'visible') === '0') { visible = false; break; }
      }
      const label = record.cell.name === 'mxCell' ? record.cell.attributes.get('value')
        : record.cell.attributes.get('label') ?? record.inner.attributes.get('value');
      if (visible && label) yield htmlText(label);
    }
  }
}

function* svg(root: Element): Generator<Piece> {
  const top = root.children.find((c): c is Element => isElement(c) && c.name === 'svg');
  if (!top) return;
  const embedded = top.attributes.get('content');
  if (embedded?.s.includes('<')) { yield* drawio(parseXml(embedded)); return; }
  const skip = (e: Element) => /^(?:script|style|metadata|defs|title|desc|path)$/.test(e.name) || hidden(e);
  const parts = (e: Element): Piece[] => {
    if (skip(e)) return [];
    const inner = e.children.flatMap(c => (isElement(c) ? parts(c) : [c]));
    const gap: Piece = { s: ' ', at: e.at, map: [e.at] };
    return /^(?:div|p|br|li)$/.test(e.name) ? [gap, ...inner, gap] : inner;
  };
  function* visit(e: Element): Generator<Piece> {
    if (skip(e)) return;
    if (e.name === 'text' || e.name === 'foreignObject') {
      const p = parts(e);
      if (p.length) yield join(p, '');
      return;
    }
    const children = e.children.filter(isElement);
    // The alternatives of a switch show the same label.
    const chosen = e.name === 'switch' ? children.filter(c => !skip(c) && c.name === 'foreignObject').slice(0, 1) : [];
    for (const child of chosen.length ? chosen : children) yield* visit(child);
  }
  yield* visit(top);
}

export function diagramWords(c: Collector, mode: Mode, text: Piece, owner: Owner, include: (path: string) => void): void {
  const labels = mode === 'svg' ? svg(parseXml(text)) : mode === 'drawio' ? drawio(parseXml(text))
    : textLabels(mode as 'plantuml' | 'mermaid', text, include);
  for (let label of labels) {
    if (mode === 'plantuml' || mode === 'mermaid') label = htmlText(label);
    c.references(label, label.s.replace(/\\[nlr]/g, '  '), owner);
  }
}
