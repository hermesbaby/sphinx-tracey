/** Text that remembers where each character stands in its file. */
export interface Piece {
  s: string;
  /** File offset of the first character. */
  at: number;
  /** File offset of every character, if they are not contiguous. */
  map?: number[];
}

export const piece = (s: string, at: number): Piece => ({ s, at });

export function cut(p: Piece, from: number, to = p.s.length): Piece {
  from = Math.min(Math.max(from, 0), p.s.length);
  to = Math.min(Math.max(to, from), p.s.length);
  const s = p.s.slice(from, to);
  return p.map ? { s, at: p.map[from] ?? p.at, map: p.map.slice(from, to) } : { s, at: p.at + from };
}

export function trim(p: Piece): Piece {
  const lead = p.s.length - p.s.trimStart().length;
  return cut(p, lead, Math.max(lead, p.s.trimEnd().length));
}

export const offsetOf = (p: Piece, i: number): number => (p.map ? p.map[Math.min(i, p.map.length - 1)] ?? p.at : p.at + i);

export function splitLines(p: Piece): Piece[] {
  const out: Piece[] = [];
  let start = 0;
  for (const m of p.s.matchAll(/\r\n|\n|\r/g)) {
    out.push(cut(p, start, m.index));
    start = m.index + m[0].length;
  }
  out.push(cut(p, start));
  return out;
}

export function join(pieces: Piece[], separator: string): Piece {
  if (pieces.length === 1) return pieces[0];
  let s = '';
  const map: number[] = [];
  pieces.forEach((p, n) => {
    if (n) for (const c of separator) { s += c; map.push(offsetOf(p, 0)); }
    for (let i = 0; i < p.s.length; i++) map.push(offsetOf(p, i));
    s += p.s;
  });
  return { s, at: map[0] ?? pieces[0]?.at ?? 0, map };
}

export const isBlank = (p: Piece): boolean => !p.s.trim();

/** Width of the indentation; a tab advances to the next multiple of four. */
export function indentOf(s: string): number {
  let width = 0;
  for (const c of s) {
    if (c === ' ') width++;
    else if (c === '\t') width += 4 - (width % 4);
    else break;
  }
  return width;
}

/** Remove up to `width` columns of indentation. */
export function dedent(p: Piece, width: number): Piece {
  let n = 0, w = 0;
  while (n < p.s.length && w < width && (p.s[n] === ' ' || p.s[n] === '\t')) {
    w += p.s[n] === '\t' ? 4 - (w % 4) : 1;
    n++;
  }
  return cut(p, n);
}
