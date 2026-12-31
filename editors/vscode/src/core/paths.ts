import { posix } from 'node:path';

/*
 * Paths are absolute with forward slashes, also on Windows (`c:/project`).
 * `posix.resolve` would take a drive letter for a relative path.
 */

export function resolvePath(base: string, target: string): string {
  const path = posix.normalize(/^(?:\/|[A-Za-z]:\/)/.test(target) ? target : `${base}/${target}`);
  return path.length > 1 ? path.replace(/\/$/, '') : path;
}

export function relativePath(base: string, path: string): string {
  return path.startsWith(`${base}/`) ? path.slice(base.length + 1) : posix.relative(base, path);
}
