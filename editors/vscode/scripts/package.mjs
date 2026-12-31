// Creates the .vsix. An odd minor version is a preview, an even one is stable (ADR-028).
import { readFileSync } from 'node:fs';
import { createVSIX } from '@vscode/vsce';

const { version } = JSON.parse(readFileSync('package.json', 'utf8'));
const preRelease = Number(version.split('.')[1]) % 2 === 1;
await createVSIX({ dependencies: false, preRelease });
