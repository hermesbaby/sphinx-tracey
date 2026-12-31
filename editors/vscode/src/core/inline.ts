import { OPAQUE } from './collector';

/** Syntax that `myst_enable_extensions` switches on. */
export interface Features { dollarmath: boolean; colonFence: boolean; deflist: boolean; substitution: boolean; strikethrough: boolean }
export const ALL_FEATURES: Features = { dollarmath: true, colonFence: true, deflist: true, substitution: true, strikethrough: true };

const ID_CHAR = /[A-Za-z0-9\-_.:^]/;
const TAG = /<\/?([A-Za-z][A-Za-z0-9-]*)(?:\s+[A-Za-z_:][\w:.-]*(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*\s*\/?>/y;
const PROTECTING = /^(?:a|code|del|kbd|pre|s|samp|script|style)$/i;
const BLOCK_TAG = /[^\n]/g;

function closing(text: string, from: number, open: string, close: string): number {
  let depth = 0;
  for (let i = from; i < text.length; i++) {
    if (text[i] === '\\') { i++; continue; }
    if (text[i] === '`') {
      const run = /^`+/.exec(text.slice(i))![0];
      const end = codeEnd(text, i, run);
      if (end > 0) { i = end - 1; continue; }
      i += run.length - 1;
      continue;
    }
    if (text[i] === open) depth++;
    else if (text[i] === close && --depth === 0) return i;
  }
  return -1;
}

function codeEnd(text: string, at: number, run: string): number {
  const re = /`+/g;
  re.lastIndex = at + run.length;
  for (let m; (m = re.exec(text));) if (m[0].length === run.length) return m.index + run.length;
  return -1;
}

/**
 * Return the text in its original length: opaque content (code, links, math,
 * roles) is replaced by a placeholder, markup without own text by spaces.
 */
export function maskMarkdown(text: string, features: Features, image?: (uri: string) => void): string {
  const out = text.split('');
  const fill = (a: number, b: number, c: string) => { for (let i = a; i < b; i++) if (out[i] !== '\n') out[i] = c; };
  let i = 0;
  while (i < text.length) {
    const c = text[i], rest = text.slice(i, i + 3);
    if (c === '\\') {
      const next = text[i + 1];
      if (next === undefined || next === '\n') { out[i] = ' '; i++; continue; }
      if (!/[!-/:-@[-`{-~]/.test(next)) { i++; continue; }
      out[i] = ' ';
      if (ID_CHAR.test(next)) {
        let a = i - 1, b = i + 1;
        while (a >= 0 && ID_CHAR.test(text[a]) && out[a] === text[a]) a--;
        while (b < text.length && ID_CHAR.test(text[b])) b++;
        fill(a + 1, b, OPAQUE);
        i = b;
      } else i += 2;
      continue;
    }
    if (c === '`') {
      const run = /^`+/.exec(text.slice(i))![0], end = codeEnd(text, i, run);
      if (end < 0) { i += run.length; continue; }
      const role = /\{[\w:+.-]+\}$/.exec(text.slice(Math.max(0, i - 60), i));
      fill(role ? i - role[0].length : i, end, OPAQUE);
      i = end;
      continue;
    }
    if (c === '&') {
      // A caret written as an entity is literal text.
      const m = /^&(?:#94|#x5e|Hat);[\w.:/^-]*/i.exec(text.slice(i));
      if (m) { fill(i, i + m[0].length, OPAQUE); i += m[0].length; continue; }
    }
    if (c === '<') {
      if (text.startsWith('<!--', i)) {
        const end = text.indexOf('-->', i + 4);
        if (end >= 0) { fill(i, end + 3, ' '); i = end + 3; continue; }
      }
      const auto = /^<(?:[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*|[^\s<>@]+@[^\s<>]+)>/.exec(text.slice(i));
      if (auto) { fill(i, i + auto[0].length, OPAQUE); i += auto[0].length; continue; }
      TAG.lastIndex = i;
      const tag = TAG.exec(text);
      if (tag) {
        let end = i + tag[0].length;
        if (PROTECTING.test(tag[1]) && tag[0][1] !== '/') {
          const close = new RegExp(`</${tag[1]}\\s*>`, 'i').exec(text.slice(end));
          end = close ? end + close.index + close[0].length : text.length;
          fill(i, end, OPAQUE);
        } else fill(i, end, ' ');
        i = end;
        continue;
      }
    }
    if (features.substitution && rest.startsWith('{{')) {
      const end = text.indexOf('}}', i + 2);
      if (end > 0) { fill(i, end + 2, OPAQUE); i = end + 2; continue; }
    }
    if (features.dollarmath && c === '$') {
      const m = /^(\$\$)(?:[^$]|\\\$)+?\$\$|^\$(?![\s$])(?:\\.|[^$\\\n])*?(?<!\s)\$(?!\d)/.exec(text.slice(i));
      if (m) { fill(i, i + m[0].length, OPAQUE); i += m[0].length; continue; }
    }
    if (features.strikethrough && rest.startsWith('~~')) {
      const end = text.indexOf('~~', i + 2);
      if (end > i + 2) { fill(i, end + 2, OPAQUE); i = end + 2; continue; }
    }
    if (c === '[' || rest.startsWith('![')) {
      const isImage = c === '!', open = isImage ? i + 1 : i;
      if (rest.startsWith('[^')) {
        const m = /^\[\^[^\]\s]+\]/.exec(text.slice(i));
        if (m) { fill(i, i + m[0].length, OPAQUE); i += m[0].length; continue; }
      }
      if (text[open + 1] !== '[') {
        const end = closing(text, open, '[', ']');
        if (end > 0 && text[end + 1] === '(') {
          const stop = closing(text, end + 1, '(', ')');
          if (stop > 0) {
            if (isImage && image) image(text.slice(end + 2, stop).trim().replace(/^<(.*)>.*$/, '$1').split(/\s+["'(]/)[0]);
            fill(i, stop + 1, OPAQUE);
            i = stop + 1;
            continue;
          }
        }
        if (end > 0 && text[end + 1] === '[') {
          const stop = text.indexOf(']', end + 2);
          if (stop > 0) { fill(i, stop + 1, OPAQUE); i = stop + 1; continue; }
        }
        if (end > 0 && text[end + 1] === '{') {
          const stop = text.indexOf('}', end + 1);
          if (stop > 0) { out[open] = ' '; fill(end, stop + 1, ' '); i++; continue; }
        }
      } else {
        const m = /^!?\[\[[^[\]\n]*\]\]/.exec(text.slice(i));
        if (m) { fill(i, i + m[0].length, OPAQUE); i += m[0].length; continue; }
      }
      i += isImage ? 2 : 1;
      continue;
    }
    if (c === '*') out[i] = ' ';
    i++;
  }
  return out.join('').replace(/(?<![\p{L}\p{N}_])(_{1,3})(?=[^\s_])([^\n]*?[^\s_])\1(?![\p{L}\p{N}_])/gu,
    (_, u: string, body: string) => ' '.repeat(u.length) + body + ' '.repeat(u.length));
}

export function maskRst(text: string): string {
  const blank = (c: string) => (m: string) => m.replace(BLOCK_TAG, c);
  return text
    .replace(/``.+?``/gs, blank(OPAQUE))
    .replace(/(?::[\w:+.-]+:)?`[^`]+`(?:_{1,2}|:[\w:+.-]+:)?/g, blank(OPAQUE))
    .replace(/\\\^[\w.:/^-]*/g, blank(OPAQUE))
    .replace(/\[[^\]\s]+\]_/g, blank(OPAQUE))
    .replace(/\|[^|\s][^|\n]*\|_{0,2}/g, blank(OPAQUE))
    .replace(/(?<![\w-])[A-Za-z0-9][\w.:+-]*?_{1,2}(?![\w])/g, blank(OPAQUE))
    .replace(/\*/g, ' ')
    .replace(/\\/g, ' ');
}
