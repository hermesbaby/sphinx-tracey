// Runs inside of the extension host, with a copy of test/fixture as the workspace.
const assert = require('node:assert/strict');
const vscode = require('vscode');

const root = () => vscode.workspace.workspaceFolders[0].uri;
const relative = uri => vscode.workspace.asRelativePath(uri, false).replace(/\\/g, '/');
const run = (command, ...args) => vscode.commands.executeCommand(command, ...args);

async function open(path) {
  const document = await vscode.workspace.openTextDocument(vscode.Uri.joinPath(root(), path));
  await vscode.window.showTextDocument(document);
  return document;
}

function find(document, text, nth = 0) {
  let at = -1;
  for (let i = 0; i <= nth; i++) at = document.getText().indexOf(text, at + 1);
  assert.ok(at >= 0, `${text} in ${relative(document.uri)}`);
  return document.positionAt(at + 1);
}

/** Diagnostics and unsaved text follow with a delay. */
async function eventually(check) {
  for (let i = 0; ; i++) {
    try { return await check(); } catch (error) {
      if (i > 60) throw error;
      await new Promise(done => setTimeout(done, 250));
    }
  }
}

async function definitions(document, position) {
  const found = await run('vscode.executeDefinitionProvider', document.uri, position);
  return found.map(l => `${relative(l.uri ?? l.targetUri)}:${(l.range ?? l.targetRange).start.line + 1}`);
}

const tests = {
  async 'finds a definition from every source format'() {
    const expected = { 'REQ-001': 'docs/requirements.md:3', 'REQ-002': 'docs/requirements.md:9', 'REQ-003': 'docs/requirements.md:11' };
    for (const [path, id] of [
      ['docs/tests.md', 'REQ-001'], ['docs/shared/risks.inc', 'REQ-001'], ['docs/tables/tests.csv', 'REQ-002'],
      ['docs/diagrams/context.puml', 'REQ-001'], ['docs/diagrams/shared.puml', 'REQ-003'],
      ['docs/diagrams/logic.drawio.svg', 'REQ-003'], ['src/alarm.py', 'REQ-001'], ['src/limits.yaml', 'REQ-002'],
    ]) {
      const document = await open(path);
      assert.deepEqual(await definitions(document, find(document, id)), [expected[id]], path);
    }
  },
  async 'finds the references from the definition'() {
    const document = await open('docs/requirements.md');
    const found = await run('vscode.executeReferenceProvider', document.uri, find(document, 'REQ-001'));
    const files = new Set(found.map(l => relative(l.uri)));
    for (const path of ['README.md', 'docs/architecture.md', 'docs/diagrams/context.puml', 'docs/diagrams/flow.drawio',
      'docs/shared/risks.inc', 'docs/tables/tests.csv', 'docs/tests.md', 'src/alarm.py']) assert.ok(files.has(path), path);
  },
  async 'shows relationships on hover and above definitions'() {
    const document = await open('docs/requirements.md');
    const hovers = await run('vscode.executeHoverProvider', document.uri, find(document, 'REQ-001'));
    const text = hovers.flatMap(h => h.contents).map(c => c.value ?? c).join('\n');
    for (const part of ['Alarm on pressure loss', 'is verified by', 'TST-004', 'controls risk', 'RSK-001'].map(p => p.replace('-', '\\-'))) {
      assert.ok(text.includes(part), part);
    }
    const lenses = await run('vscode.executeCodeLensProvider', document.uri, 100);
    assert.ok(lenses.some(l => l.command?.title === 'is verified by TST-002, TST-004'), lenses.map(l => l.command?.title).join());
    // Mentions in code, data, drafts and other documents are no references of Tracey.
    assert.ok(lenses.some(l => l.command?.title === '9 references, 3 mentions'), lenses.map(l => l.command?.title).join());
  },
  async 'completes identifiers with their titles'() {
    const document = await open('docs/index.md');
    const edit = new vscode.WorkspaceEdit();
    const end = document.lineAt(document.lineCount - 1).range.end;
    edit.insert(document.uri, end, '\nSee REQ-');
    await vscode.workspace.applyEdit(edit);
    const position = document.lineAt(document.lineCount - 1).range.end;
    const list = await run('vscode.executeCompletionItemProvider', document.uri, position, '-');
    const item = list.items.find(i => i.label.label === 'REQ-001');
    assert.equal(item?.label.description, 'Alarm on pressure loss');
    await run('workbench.action.files.revert');
  },
  async 'follows unsaved text'() {
    const document = await open('docs/tests.md');
    const edit = new vscode.WorkspaceEdit();
    edit.insert(document.uri, new vscode.Position(document.lineCount, 0), '\n^TST-100 Unsaved. Verifies: REQ-002.\n');
    await vscode.workspace.applyEdit(edit);
    await eventually(async () => {
      const symbols = await run('vscode.executeWorkspaceSymbolProvider', 'unsaved');
      assert.ok(symbols.some(s => s.name.startsWith('TST-100')));
    });
    assert.ok(document.isDirty);
    await run('workbench.action.files.revert');
    await eventually(async () => {
      const symbols = await run('vscode.executeWorkspaceSymbolProvider', 'unsaved');
      assert.ok(!symbols.some(s => s.name.startsWith('TST-100')));
    });
  },
  async 'reports unknown identifiers and offers a correction without applying it'() {
    const document = await open('docs/requirements.md');
    const problem = await eventually(() => {
      const found = vscode.languages.getDiagnostics(document.uri).filter(d => d.source === 'Tracey');
      assert.deepEqual(found.map(d => document.getText(d.range)).sort(), ['REQ-0001', 'REQ-009']);
      return found.find(d => document.getText(d.range) === 'REQ-0001');
    });
    const actions = await run('vscode.executeCodeActionProvider', document.uri, problem.range);
    assert.ok(actions.some(a => a.title.startsWith('Change to REQ-001')), actions.map(a => a.title).join());
    assert.ok(!document.isDirty);
  },
};

exports.run = async () => {
  const extension = vscode.extensions.getExtension('hermesbaby.tracey');
  await extension.activate();
  const results = [];
  for (const [name, test] of Object.entries(tests)) {
    try { await test(); results.push({ name }); } catch (error) { results.push({ name, error: error.stack }); }
  }
  const report = results.map(r => (r.error ? `not ok - ${r.name}\n${r.error}` : `ok - ${r.name}`)).join('\n');
  console.log(report);
  if (results.some(r => r.error)) throw new Error(`Editor tests failed\n${report}`);
  return report;
};
