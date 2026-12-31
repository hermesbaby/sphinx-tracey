import { Piece, isBlank, offsetOf } from './pieces';
import { Candidate, scanCandidates, scanReferences } from './syntax';
import { Declaration, Vocabulary } from './vocabulary';

export const OPAQUE = '\uFFFC';

/** The nearest identified element is the implicit subject of a declaration. */
export interface Owner { id?: string; none?: boolean; parent?: Owner }

export interface RawDefinition { id: string; at: number; title: string; owner: Owner; dropped?: boolean; row?: boolean }
export interface RawWord { id: string; at: number; owner: Owner }
export interface RawStatement {
  type?: string;
  declaration: Declaration;
  /** File offset of the first target. */
  at: number;
  owner: Owner;
  /** A bare identifier in the first cell of the row. */
  rowSubject?: string;
}
export type Mode = 'markdown' | 'rst' | 'csv' | 'plantuml' | 'mermaid' | 'svg' | 'drawio' | 'text';
export interface Placement { path: string; mode: Mode; owner: Owner; options?: Record<string, string>; cells?: 'markdown' | 'rst' }

export interface Anchors { masked: string; valid: Candidate[]; alone: boolean }

export class Collector {
  readonly definitions: RawDefinition[] = [];
  readonly words: RawWord[] = [];
  readonly statements: RawStatement[] = [];
  readonly placements: Placement[] = [];
  readonly root: Owner = {};
  private readonly claimed = new Set<number>();

  constructor(readonly vocabulary: Vocabulary) {}

  child(parent: Owner): Owner { return { parent }; }

  /** Find the anchors of a block. `mask` hides everything that is not eligible text. */
  anchors(text: Piece, mask: string): Anchors {
    let masked = mask;
    const all = scanCandidates(text.s).filter(c => mask.startsWith(c.text, c.at));
    for (const c of all) masked = masked.slice(0, c.at) + ' '.repeat(c.text.length) + masked.slice(c.at + c.text.length);
    const free = all.filter(c => !this.claimed.has(offsetOf(text, c.at)));
    const before = (at: number) => !masked.slice(0, at).trim(), after = (at: number) => !masked.slice(at).trim();
    const valid = free.filter(c => c.id && (before(c.at) || after(c.at + c.text.length)));
    return { masked, valid, alone: all.length > 0 && !masked.trim() };
  }

  /** Attach the anchors of a block to an element. Competing anchors define nothing. */
  define(text: Piece, anchors: Candidate[], owner: Owner, title = plain(text.s), row = false): void {
    for (const c of anchors) {
      const at = offsetOf(text, c.at);
      this.claimed.add(at);
      if (owner.none) continue;
      if (owner.id !== undefined) {
        const other = this.definitions.find(d => d.owner === owner);
        if (other) other.dropped = true;
        owner.id = undefined;
        owner.none = true;
        continue;
      }
      owner.id = c.id!;
      this.definitions.push({ id: c.id!, at, title, owner, row });
    }
  }

  references(text: Piece, masked: string, owner: Owner): void {
    for (const w of scanReferences(masked)) this.words.push({ id: w.id, at: offsetOf(text, w.at), owner });
  }

  prose(text: Piece, masked: string, owner: Owner): void {
    for (const { offset, declaration } of this.vocabulary.prose(masked)) {
      this.statement(text, offset, declaration, owner);
    }
  }

  statement(text: Piece, offset: number, declaration: Declaration, owner: Owner, type?: string, rowSubject?: string): void {
    this.statements.push({ type, declaration, at: offsetOf(text, offset + declaration.targets[0].at), owner, rowSubject });
  }

  place(placement: Placement): void { this.placements.push(placement); }
}

/** A readable one-line title without markup and anchors. */
export function plain(text: string): string {
  const s = text
    .replace(/(^|\s)\^+[A-Za-z0-9][\w.:/^-]*(?=\s|$)/g, '$1')
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\{[\w:+-]+\}(?=`)/g, '')
    .replace(/<\/?[a-zA-Z][^>]*>/g, '')
    .replace(/(\*{1,3}|`+)(?=\S)(.+?)\1/g, '$2')
    .replace(/\\([^\w\s])/g, '$1')
    .replace(/\s+/g, ' ').trim();
  return s.length > 120 ? `${s.slice(0, 119).trimEnd()}\u2026` : s;
}

export interface Block { lines: Piece[] }
export const nonBlank = (lines: Piece[]) => lines.some(l => !isBlank(l));
