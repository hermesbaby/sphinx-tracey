/** Read literal assignments from `conf.py` without running Python. */
export type Literal = string | number | boolean | null | Literal[] | { [key: string]: Literal };

class Dynamic extends Error {}

class Reader {
  constructor(private readonly s: string, public i: number) {}

  private skip(newlines = true): void {
    for (;;) {
      const m = (newlines ? /(?:\s+|#[^\n]*|\\\n)*/y : /(?:[ \t]+|\\\n)*/y);
      m.lastIndex = this.i;
      this.i += m.exec(this.s)?.[0].length ?? 0;
      return;
    }
  }

  value(nested = false): Literal {
    this.skip(nested);
    const c = this.s[this.i];
    if (c === '[' || c === '(' || c === '{') {
      this.i++;
      const close = { '[': ']', '(': ')', '{': '}' }[c];
      const list: Literal[] = [], entries: Record<string, Literal> = {};
      let tuple = c !== '(';
      for (;;) {
        this.skip();
        if (this.s[this.i] === close) { this.i++; break; }
        const item = this.value(true);
        this.skip();
        if (c === '{' && this.s[this.i] === ':') {
          this.i++;
          if (typeof item !== 'string') throw new Dynamic();
          entries[item] = this.value(true);
          this.skip();
        } else list.push(item);
        if (this.s[this.i] === ',') { this.i++; tuple = true; } else if (this.s[this.i] !== close) throw new Dynamic();
      }
      if (c === '{') return list.length ? list : entries;
      return tuple ? list : list[0] ?? [];
    }
    const string = /[rRuU]?("""|'''|"|')/y;
    string.lastIndex = this.i;
    if (string.test(this.s)) {
      let text = this.string();
      for (;;) {
        const back = this.i;
        this.skip(nested);
        string.lastIndex = this.i;
        if (!string.test(this.s)) { this.i = back; break; }
        text += this.string();
      }
      return text;
    }
    const word = /(?:True|False|None|-?\d+(?:\.\d+)?)\b/y;
    word.lastIndex = this.i;
    const m = word.exec(this.s);
    if (!m) throw new Dynamic();
    this.i += m[0].length;
    return m[0] === 'True' ? true : m[0] === 'False' ? false : m[0] === 'None' ? null : Number(m[0]);
  }

  private string(): string {
    const m = /^([rRuU]?)("""|'''|"|')/.exec(this.s.slice(this.i, this.i + 4))!;
    const raw = /r/i.test(m[1]), quote = m[2];
    this.i += m[0].length;
    let out = '';
    for (;;) {
      if (this.i >= this.s.length) throw new Dynamic();
      if (this.s.startsWith(quote, this.i)) { this.i += quote.length; return out; }
      if (this.s[this.i] === '\\') {
        const next = this.s[this.i + 1];
        out += raw ? `\\${next}` : ({ n: '\n', t: '\t', '\n': '', '\\': '\\', "'": "'", '"': '"' } as Record<string, string>)[next] ?? `\\${next}`;
        this.i += 2;
      } else out += this.s[this.i++];
    }
  }

  /** The assignment is complete if nothing follows on its last line. */
  finished(): boolean { this.skip(false); return /^(?:#[^\n]*)?(?:\r?\n|$)/.test(this.s.slice(this.i)); }
}

/** `undefined`: not set; `null` in `dynamic`: set, but computed by code. */
export function readAssignments(source: string, names: string[]): { values: Record<string, Literal>; dynamic: string[] } {
  source = source.replace(/\r\n/g, '\n');
  const values: Record<string, Literal> = {}, dynamic = new Set<string>();
  for (const name of names) {
    for (const m of source.matchAll(new RegExp(`^([ \\t]*)${name}[ \\t]*(\\+?=|\\.|\\[)(?!=)[ \\t]*`, 'gm'))) {
      if (m[1] || m[2] === '.' || m[2] === '[') { dynamic.add(name); continue; }
      const reader = new Reader(source, m.index + m[0].length);
      try {
        const value = reader.value();
        if (!reader.finished()) throw new Dynamic();
        const old = values[name];
        values[name] = m[2] === '+=' && Array.isArray(old) && Array.isArray(value) ? [...old, ...value] : value;
      } catch { dynamic.add(name); }
    }
  }
  return { values, dynamic: [...dynamic] };
}
