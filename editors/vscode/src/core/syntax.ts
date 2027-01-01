/**
 * Lexical rules of identifiers, definitions and references.
 * A port of `sphinx_tracey/syntax.py`; keep both in step.
 */

const W = '\\p{L}\\p{N}_';
const ID = '[A-Za-z0-9]+(?:[-_.:][A-Za-z0-9]+)*';
const BEFORE = `(?<![${W}.:/\\\\@#^])(?<!(?<!-)-)`;
const AFTER = `(?![${W}/\\\\@^])(?!-(?!-))(?![.:]+[${W}/\\\\])`;
const MAX_DIGITS = 18;

export const IDENTIFIER_SOURCE = ID;
/** A caret and everything that an author could have meant as its identifier. */
export const CANDIDATE = new RegExp(`\\^+(?=[A-Za-z0-9])[${W}.:/^-]*`, 'gu');
/** A caret after these characters is an exponent, a fragment or other syntax. */
const NOT_BEFORE = new RegExp(`[${W})\\]}#^\\\\]`, 'u');

// `(?=(X))\n` emulates the atomic group (?>X), which JavaScript lacks.
const REFERENCE = new RegExp(`${BEFORE}(?=(${ID}))\\1${AFTER}`, 'gu');
const SLASHED = new RegExp(`${BEFORE}(?=(${ID}(?:/${ID})+))\\1${AFTER}`, 'gu');
const NUMBERED = /^[A-Za-z].*[0-9]$/;
const PROTECTED = new RegExp(
  `!?\\[\\[[^\\[\\]\\n]*\\]\\]|\\b[A-Za-z][A-Za-z0-9+.-]*://\\S+|\\bwww\\.\\S+`, 'gu');
const FULL = new RegExp(`^${ID}$`);

export interface Identifier {
  text: string;
  /** `REQ` of a number space, `STK:*` of names, `=X` of a single item; delimiters do not matter, case does. */
  family: string;
  number: string | undefined;
  width: number;
  pending: boolean;
}

const cache = new Map<string, Identifier | undefined>();

export function parseIdentifier(text: string): Identifier | undefined {
  if (cache.has(text)) return cache.get(text);
  if (cache.size > 200_000) cache.clear();
  const result = parse(text);
  cache.set(text, result);
  return result;
}

function parse(text: string): Identifier | undefined {
  if (!/^[A-Za-z]/.test(text) || !FULL.test(text)) return undefined;
  const digits = /[0-9]+$/.exec(text)?.[0];
  if (digits === undefined) {
    const common = text.split(/[-_.:]/).slice(0, -1);
    const family = common.length ? [...common, '*'].join(':') : `=${text}`;
    return { text, family, number: undefined, width: 0, pending: false };
  }
  if (digits.length > MAX_DIGITS) return undefined;
  const segments = text.slice(0, -digits.length).split(/[-_.:]/).filter(Boolean);
  const number = digits.replace(/^0+(?=\d)/, '');
  return {
    text, family: segments.join('-'), number, width: digits.length, pending: number === '0',
  };
}

/** The family that `REQ` or `STK:*` selects. */
export function parseSelector(text: string): string | undefined {
  const named = /^(.*[-_.:])\*$/s.exec(text);
  return parseIdentifier(named ? `${named[1]}x` : `${text}-1`)?.family;
}

export interface Word { at: number; id: string }

/** Every complete identifier in `text`. Only the registry knows which are references. */
export function scanReferences(text: string): Word[] {
  const spans: [number, number][] = [];
  if (text.includes('//') || text.includes('[[') || text.includes('www.')) {
    for (const m of text.matchAll(PROTECTED)) spans.push([m.index, m.index + m[0].length]);
  }
  const found: Word[] = [];
  for (const m of text.matchAll(REFERENCE)) found.push({ at: m.index, id: m[1] });
  if (text.includes('/')) {
    for (const m of text.matchAll(SLASHED)) {
      const parts = m[1].split('/');
      if (!parts.every(p => NUMBERED.test(p))) continue;
      let at = m.index;
      for (const id of parts) {
        found.push({ at, id });
        at += id.length + 1;
      }
    }
    found.sort((a, b) => a.at - b.at);
  }
  return found.filter(w => /^[A-Za-z]/.test(w.id) && !spans.some(([a, b]) => a <= w.at && w.at < b));
}

export interface Candidate { at: number; text: string; id: string | undefined }

/** Definition candidates; `id` is undefined for a malformed one. */
export function scanCandidates(text: string): Candidate[] {
  const wiki = text.includes('[[')
    ? [...text.matchAll(/!?\[\[[^[\]\n]*\]\]/g)].map(m => [m.index, m.index + m[0].length]) : [];
  const out: Candidate[] = [];
  for (const m of text.matchAll(CANDIDATE)) {
    if (m.index && NOT_BEFORE.test(text[m.index - 1])) continue;
    if (wiki.some(([a, b]) => a < m.index && m.index < b)) continue;
    const id = m[0].slice(1);
    out.push({ at: m.index, text: m[0], id: parseIdentifier(id) ? id : undefined });
  }
  return out;
}

/** Sort REQ-2 before REQ-10. */
export const byNaturalOrder = (() => {
  const collator = new Intl.Collator('en', { numeric: true });
  return (a: string, b: string) => collator.compare(a, b) || (a < b ? -1 : a > b ? 1 : 0);
})();

/** The identifier around `column` of `line`, with or without a caret. */
export function identifierAt(line: string, column: number): { id: string; start: number } | undefined {
  for (const m of line.matchAll(new RegExp(ID, 'g'))) {
    if (m.index <= column && column <= m.index + m[0].length && parseIdentifier(m[0])) {
      return { id: m[0], start: m.index };
    }
  }
  return undefined;
}
