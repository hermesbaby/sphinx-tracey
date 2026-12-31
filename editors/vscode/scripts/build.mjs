import { build } from 'esbuild';

const production = process.argv.includes('--production');
await build({
  entryPoints: { extension: 'src/extension.ts', cli: 'src/cli.ts' },
  outdir: 'dist', bundle: true, platform: 'node', target: 'node20', format: 'cjs',
  external: ['vscode'], minify: production, sourcemap: !production, logLevel: 'warning',
});
