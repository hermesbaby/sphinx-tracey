/**
 * Relationship phrases and controlled declarations.
 * A port of `sphinx_tracey/relationships.py`; keep both in step.
 */
import { IDENTIFIER_SOURCE as ID, parseIdentifier, scanReferences } from './syntax';
import builtin from '../../data/vocabulary.json';

export type Direction = 'forward' | 'inverse' | 'neutral';
export interface Spec { forward?: string[]; inverse?: string[]; neutral?: string[]; families?: [string, string][] }
export type Relationships = Record<string, Spec>;
export interface Predicate { type: string; direction: Direction; phrase: string }
export interface Target { at: number; id: string }
export interface Declaration { subject?: Target; predicate?: Predicate; targets: Target[] }

export const EMPTY_CELLS = new Set(['', '-', '\u2013', '\u2014']);
const CONJUNCTIONS = ['and', 'und', 'et', 'y', 'e', 'ed'];
const ABBREVIATION = /(?:\b(?:e\.g|i\.e|z\.\s*b|d\.\s*h|u\.\s*a|p\.\s*ex|etc|cf|vs|ca|dr|mr|mrs|ms|prof|fig|sec|art|no|nr|abb|avv|ing|sr|sra)|(?<![\p{L}\p{N}_.:-])[A-Z])\.$/iu;
const ALTERNATIVE = /^\s*(?:or|oder|ou|o|oppure)\b/i;
const CLOSERS: Record<string, string> = {
  '(': ')', '[': ']', '"': '"', "'": "'", '“': '”', '‘': '’', '„': '“', '«': '»', '‹': '›',
};
const alnum = (c: string) => /^[\p{L}\p{N}]$/u.test(c);
const space = (c: string) => /^\s$/.test(c);
const normalize = (phrase: string) => phrase.trim().split(/\s+/).join(' ').toLowerCase();
const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function alternatives(values: Iterable<string>): string {
  return [...values].sort((a, b) => b.length - a.length || (a < b ? -1 : 1))
    .map(v => v.trim().split(/\s+/).map(escape).join('\\s+')).join('|');
}

function boundaries(text: string): { sentences: [number, number][]; enclosed: [number, number][] } {
  const sentences: [number, number][] = [], enclosed: [number, number][] = [];
  const stack: [string, number][] = [];
  let start = 0;
  for (let pos = 0; pos < text.length; pos++) {
    const char = text[pos], before = pos ? text[pos - 1] : '', after = text[pos + 1] ?? '';
    if ((char === "'" || char === '’') && alnum(before) && alnum(after)) continue;
    if (stack.length && char === stack[stack.length - 1][0]) {
      const [, opening] = stack.pop()!;
      if (!stack.length) enclosed.push([opening, pos + 1]);
      continue;
    }
    if (char in CLOSERS) {
      if (char === "'" && alnum(before)) continue;
      stack.push([CLOSERS[char], pos]);
    } else if (!stack.length && '.!?'.includes(char) && (!after || space(after))
      && !(char === '.' && ABBREVIATION.test(text.slice(Math.max(0, pos - 32), pos + 1)))) {
      sentences.push([start, pos + 1]);
      start = pos + 1;
    }
  }
  if (stack.length) enclosed.push([stack[0][1], text.length]);
  if (start < text.length) sentences.push([start, text.length]);
  return { sentences, enclosed };
}

export class Vocabulary {
  private readonly phrases = new Map<string, Predicate>();
  private readonly pairs = new Map<string, Set<string>>();
  private readonly labels = new Map<string, { forward?: string; inverse?: string }>();
  private readonly declaration: RegExp;
  private readonly separator: RegExp;

  constructor(relationships: Relationships[], conjunctions: string[] = []) {
    for (const [type, spec] of relationships.flatMap(r => Object.entries(r))) {
      for (const direction of ['forward', 'inverse', 'neutral'] as const) {
        for (const phrase of spec[direction] ?? []) {
          const key = normalize(phrase);
          if (!key) continue;
          if (!this.phrases.has(key)) this.phrases.set(key, { type, direction, phrase: phrase.trim() });
          const label = this.labels.get(type) ?? {};
          if (direction !== 'neutral') label[direction] ??= phrase.trim();
          this.labels.set(type, label);
        }
      }
      if (spec.families) {
        const family = (name: string) => parseIdentifier(`${name}-1`)?.family ?? name;
        this.pairs.set(type, new Set(spec.families.map(([a, b]) => `${family(a)}>${family(b)}`)));
      }
    }
    const conjunction = `(?:${alternatives([...CONJUNCTIONS, ...conjunctions])})`;
    const separator = `(?:\\s*[,&+]\\s*(?:${conjunction}\\s+)?|\\s+${conjunction}\\s+)`;
    const predicates = this.phrases.size ? alternatives(this.phrases.keys()) : '(?!)';
    // The whitespace after the optional colon is mandatory: a colon within a token is a delimiter.
    this.declaration = new RegExp(
      `^\\s*(?:(?:(${ID})\\s+)??(${predicates})(?:\\s*:)?\\s+)?(${ID}(?:${separator}${ID})*)\\s*[.;]?\\s*$`, 'diu');
    this.separator = new RegExp(separator, 'giu');
  }

  static builtin(): Relationships { return builtin as Relationships; }

  find(phrase: string): Predicate | undefined { return this.phrases.get(normalize(phrase)); }

  /** The phrase shown for a relationship seen from its source or its target. */
  label(type: string, direction: 'forward' | 'inverse'): string {
    const label = this.labels.get(type);
    return label?.[direction] ?? (direction === 'forward' ? type : `\u2190 ${label?.forward ?? type}`);
  }

  /** Parse a complete declaration or a bare list of targets. */
  parse(text: string): Declaration | undefined {
    const match = this.declaration.exec(text);
    if (!match) return undefined;
    const words = new Map(scanReferences(text).map(w => [w.at, w.id]));
    const [start, end] = match.indices![3];
    const targets: Target[] = [];
    let at = start;
    for (const m of text.slice(start, end).matchAll(this.separator)) {
      targets.push({ at, id: text.slice(at, start + m.index) });
      at = start + m.index + m[0].length;
    }
    targets.push({ at, id: text.slice(at, end) });
    const subject = match[1] ? { at: match.indices![1][0], id: match[1] } : undefined;
    if ([subject, ...targets].some(t => t && words.get(t.at) !== t.id)) return undefined;
    return { subject, predicate: match[2] ? this.find(match[2]) : undefined, targets };
  }

  /** Complete declarations in prose: sentences first, then independent lines. */
  prose(text: string): { offset: number; declaration: Declaration }[] {
    const { sentences, enclosed } = boundaries(text);
    const accepted: [number, number][] = [];
    const out: { offset: number; declaration: Declaration }[] = [];
    const overlaps = (a: number, b: number, spans: [number, number][]) => spans.some(([l, r]) => a < r && l < b);
    const attempt = (a: number, b: number) => {
      const declaration = this.parse(text.slice(a, b));
      if (!declaration?.predicate) return false;
      out.push({ offset: a, declaration });
      return true;
    };
    for (const [a, b] of sentences) if (attempt(a, b)) accepted.push([a, b]);
    const lines = text.split('\n');
    if (lines.length === 1 && accepted.length === 0 && sentences.length <= 1) return out;
    let start = 0, previous = '';
    lines.forEach((line, n) => {
      const end = start + line.length, last = previous.trimEnd();
      if (!/[,:;]$/.test(last) && !ABBREVIATION.test(last)
        && !(n + 1 < lines.length && ALTERNATIVE.test(lines[n + 1]) && !/[.;]\s*$/.test(line))
        && !overlaps(start, end, enclosed) && !overlaps(start, end, accepted)) attempt(start, end);
      previous = line;
      start = end + 1;
    });
    return out;
  }

  allows(type: string, source: string, target: string): boolean {
    const pairs = this.pairs.get(type);
    return !pairs || pairs.has(`${parseIdentifier(source)?.family}>${parseIdentifier(target)?.family}`);
  }

  /** `true` if the subject is the source, `undefined` if a neutral phrase is ambiguous. */
  subjectIsSource(p: Predicate, subject: string, target: string): boolean | undefined {
    if (p.direction !== 'neutral') return p.direction === 'forward';
    const pairs = this.pairs.get(p.type);
    const f = parseIdentifier(subject)?.family, t = parseIdentifier(target)?.family;
    const forward = !!pairs?.has(`${f}>${t}`), inverse = !!pairs?.has(`${t}>${f}`);
    return forward === inverse ? undefined : forward;
  }
}

/** Normalize the YAML or Python shapes that Tracey accepts for vocabularies. */
export function normalizeRelationships(value: unknown): Relationships {
  const list = (v: unknown): string[] =>
    typeof v === 'string' ? [v] : Array.isArray(v) ? v.flatMap(list) : v && typeof v === 'object' ? Object.values(v).flatMap(list) : [];
  if (typeof value === 'string') value = [value];
  if (Array.isArray(value)) value = Object.fromEntries(value.map(k => [String(k), null]));
  const result: Relationships = {};
  if (!value || typeof value !== 'object') return result;
  for (const [key, raw] of Object.entries(value)) {
    const spec = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>;
    const entry: Spec = {};
    entry.forward = 'forward' in spec ? list(spec.forward) : [key];
    if ('inverse' in spec) entry.inverse = list(spec.inverse);
    if ('neutral' in spec) entry.neutral = list(spec.neutral);
    if (spec.families) {
      const groups = Array.isArray(spec.families) ? spec.families : [spec.families];
      entry.families = groups.flatMap((g: unknown): [string, string][] => Array.isArray(g)
        ? [[String(g[0]), String(g[1])]]
        : list((g as Record<string, unknown>).source).flatMap(a =>
          list((g as Record<string, unknown>).target).map((b): [string, string] => [a, b])));
    }
    result[key] = entry;
  }
  return result;
}
