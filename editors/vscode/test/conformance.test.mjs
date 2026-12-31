// Compares the index of this extension with the one that Tracey itself builds.
// tests/integration/test_vscode_extension.py keeps the expectation in step with Tracey.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const here = p => fileURLToPath(new URL(p, import.meta.url));
const mine = JSON.parse(execFileSync(process.execPath, [here('../dist/cli.js'), here('fixture')], { encoding: 'utf8' }))[0];
const tracey = JSON.parse(readFileSync(here('fixture.expected.json'), 'utf8'));
const samples = JSON.parse(readFileSync(here('grammar.expected.json'), 'utf8'));
const sorted = list => [...new Set(list)].sort();

test('interprets the samples of the grammar tests of Tracey equally', () => {
  const actual = JSON.parse(execFileSync(process.execPath, [here('../dist/cli.js'), '--grammar'],
    { encoding: 'utf8', input: JSON.stringify(samples.map(s => s.text)) }));
  assert.ok(samples.length > 300);
  samples.forEach((expected, n) => assert.deepEqual(actual[n], expected, JSON.stringify(expected.text)));
});

test('defines the same items at the same places', () => {
  assert.ok(tracey.items.length > 10);
  assert.deepEqual(
    sorted(mine.items.flatMap(i => i.places.map(p => `${i.id} ${p.path}:${p.line + 1}:${p.char + 1}`))),
    sorted(tracey.items.map(({ id, place }) => `${id} ${place.join(':')}`)));
});

test('finds the same references, in every file format', () => {
  const count = list => Object.fromEntries(sorted(list).map(k => [k, list.filter(x => x === k).length]));
  // A diagram that is included twice is one place for navigation.
  assert.deepEqual(
    count(Object.entries(mine.references).flatMap(([id, places]) => places.map(() => id))),
    count(tracey.occurrences.filter(([, status]) => status === 'resolved').map(([id]) => id)));
  const files = sorted(Object.values(mine.references).flat().map(p => p.path.replace(/^.*?\./, '')));
  assert.deepEqual(files, ['csv', 'drawio', 'drawio.svg', 'inc', 'md', 'puml', 'svg']);
});

test('derives the same relationships', () => {
  assert.deepEqual(
    sorted(mine.relationships.map(r => `${r.source} ${r.type} ${r.target}`)),
    sorted(tracey.relationships.map(r => r.join(' '))));
});

test('reports the same unknown identifiers', () => {
  assert.deepEqual(sorted(mine.unknown.map(u => u.id)), sorted(tracey.occurrences.filter(([, status]) => status === 'undefined').map(([id]) => id)));
});

test('every place shows its identifier', () => {
  for (const [id, places] of Object.entries({ ...mine.references })) {
    for (const p of [...places, ...(mine.mentions[id] ?? [])]) {
      const line = readFileSync(here(`fixture/docs/${p.path}`), 'utf8').split('\n')[p.line];
      if (p.path !== 'diagrams/flow.drawio') assert.equal(line.slice(p.char, p.char + id.length), id, `${p.path}:${p.line + 1}`);
    }
  }
});

test('finds mentions in code, data and drafts, but not in similar words', () => {
  assert.deepEqual(sorted(Object.values(mine.mentions).flat().map(p => p.path)), ['../README.md', '../src/alarm.py', '../src/limits.yaml', 'drafts/idea.md']);
});
