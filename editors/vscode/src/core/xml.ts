import { Piece, cut, offsetOf } from './pieces';

export interface Element { name: string; attributes: Map<string, Piece>; children: (Element | Piece)[]; at: number }
export const isElement = (n: Element | Piece): n is Element => 'children' in n;

const ENTITIES: Record<string, string> = { lt: '<', gt: '>', amp: '&', quot: '"', apos: "'", nbsp: '\u00a0' };

/** Resolve character references; every result character keeps its position. */
export function decode(p: Piece): Piece {
  if (!p.s.includes('&')) return p;
  let s = '';
  const map: number[] = [];
  for (let i = 0; i < p.s.length;) {
    const m = p.s[i] === '&' ? /^&(#x[0-9a-f]+|#\d+|\w+);/i.exec(p.s.slice(i, i + 12)) : null;
    let text = p.s[i], width = 1;
    if (m) {
      const code = m[1][0] !== '#' ? undefined : m[1][1].toLowerCase() === 'x' ? parseInt(m[1].slice(2), 16) : parseInt(m[1].slice(1), 10);
      const value = code === undefined ? ENTITIES[m[1]] : code <= 0x10ffff ? String.fromCodePoint(code) : undefined;
      if (value !== undefined) { text = value; width = m[0].length; }
    }
    for (const c of text.split('')) { s += c; map.push(offsetOf(p, i)); }
    i += width;
  }
  return { s, at: map[0] ?? p.at, map };
}

const local = (name: string) => name.slice(name.lastIndexOf(':') + 1);
const VOID = /^(?:area|base|br|col|embed|hr|img|input|link|meta|param|source|track|wbr)$/i;

/** A tolerant reader for XML and for the HTML inside of diagram labels. */
export function parseXml(text: Piece, html = false): Element {
  const root: Element = { name: '', attributes: new Map(), children: [], at: text.at };
  const stack = [root];
  const s = text.s, tag = /<(?:!--[\s\S]*?(?:-->|$)|!\[CDATA\[([\s\S]*?)(?:\]\]>|$)|![^>[]*(?:\[[\s\S]*?\]\s*)?>|\?[\s\S]*?\?>|\/([\w:.-]+)\s*>|([A-Za-z_][\w:.-]*)((?:\s+[\w:.-]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*)\s*(\/?)>)/g;
  let at = 0;
  const top = () => stack[stack.length - 1];
  const push = (a: number, b: number) => { if (b > a) top().children.push(decode(cut(text, a, b))); };
  for (let m; (m = tag.exec(s));) {
    push(at, m.index);
    at = tag.lastIndex;
    if (m[1] !== undefined) top().children.push(cut(text, m.index + 9, m.index + 9 + m[1].length));
    else if (m[2]) {
      const name = local(m[2]);
      for (let n = stack.length - 1; n > 0; n--) if (stack[n].name === name) { stack.length = n; break; }
    } else if (m[3]) {
      const element: Element = { name: local(m[3]), attributes: new Map(), children: [], at: offsetOf(text, m.index) };
      const base = m.index + 1 + m[3].length;
      for (const a of m[4].matchAll(/([\w:.-]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"'=<>`]+))?/g)) {
        const raw = a[2] ?? '', quoted = /^["']/.test(raw) ? 1 : 0, start = base + a.index + a[0].length - raw.length;
        element.attributes.set(local(a[1]), decode(cut(text, start + quoted, start + raw.length - quoted)));
      }
      top().children.push(element);
      if (!m[5] && !(html && VOID.test(element.name))) stack.push(element);
    }
  }
  push(at, s.length);
  return root;
}

export const attribute = (e: Element, name: string): string | undefined => e.attributes.get(name)?.s;
const HIDDEN = /(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse))\s*(?:!important\s*)?(?:;|$)/i;
export function hidden(e: Element): boolean {
  return e.attributes.has('hidden') || attribute(e, 'display') === 'none'
    || /^(?:hidden|collapse)$/.test(attribute(e, 'visibility') ?? '') || HIDDEN.test(attribute(e, 'style') ?? '');
}
