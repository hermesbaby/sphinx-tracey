import * as vscode from 'vscode';
import { resolvePath } from './core/paths';
import { Edge, Item, Place, Project, ProjectIndex, readExternal } from './core/project';
import { byNaturalOrder, identifierAt, parseIdentifier } from './core/syntax';
import { DiskFiles, findIndex, findProjects, otherFiles, toPosix } from './core/workspace';

const DOCUMENT = /\.(?:md|markdown|rst|inc|csv)$/i;
const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
const uri = (path: string) => vscode.Uri.file(path);
const pathOf = (u: vscode.Uri) => toPosix(u.fsPath);
const setting = <T>(name: string, scope?: vscode.Uri): T => vscode.workspace.getConfiguration('tracey', scope).get(name) as T;
const escape = (s: string) => s.replace(/[\\`*_{}[\]()#+\-.!|<>~&]/g, '\\$&');

/** Everything known about the open folders. */
class Workspace implements vscode.Disposable {
  indexes: ProjectIndex[] = [];
  private projects: { project: Project; folder: string; others: string[]; external: Item[] }[] = [];
  private readonly files = new DiskFiles();
  private readonly changed = new vscode.EventEmitter<void>();
  readonly onDidChange = this.changed.event;
  private timer: NodeJS.Timeout | undefined;
  private structure = true;
  private running: Promise<void> | undefined;
  milliseconds = 0;

  constructor(private readonly log: vscode.LogOutputChannel) {
    for (const d of vscode.workspace.textDocuments) this.edited(d);
  }

  dispose(): void { clearTimeout(this.timer); this.changed.dispose(); }

  edited(d: vscode.TextDocument): void { if (d.uri.scheme === 'file') this.files.open.set(pathOf(d.uri), d.getText()); }
  closed(d: vscode.TextDocument): void { this.files.open.delete(pathOf(d.uri)); }

  touched(path: string): void { this.files.invalidate(path); }

  /** Update soon. `structure`: files or settings changed, not only text. */
  schedule(structure: boolean, delay = 150): void {
    this.structure ||= structure;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => void this.update(), delay);
  }

  /** Wait for the first or a pending update. */
  async ready(): Promise<void> { if (this.running) await this.running; }

  async update(): Promise<void> {
    if (this.running) { await this.running; return this.schedule(false, 0); }
    this.running = this.rebuild().catch(e => this.log.error(e as Error)).finally(() => { this.running = undefined; });
    await this.running;
    this.changed.fire();
  }

  private async rebuild(): Promise<void> {
    const started = Date.now();
    if (this.structure) {
      this.structure = false;
      this.files.invalidate();
      this.projects = [];
      for (const { uri: root } of vscode.workspace.workspaceFolders ?? []) {
        if (root.scheme !== 'file') continue;
        const folder = pathOf(root);
        const configs = await findProjects(folder, this.files, setting<string[]>('sourceDirectories', root));
        const others = setting<boolean>('otherFiles', root) ? await otherFiles(folder, this.files, vscode.workspace.isTrusted) : [];
        for (const config of configs) {
          const given = setting<string>('index', root), path = given ? resolvePath(folder, given) : await findIndex(config.directory, folder);
          const text = path ? await this.files.read(path) : undefined, external = text ? readExternal(text, config.directory) : [];
          if (path) this.log.info(`${path}: ${plural(external.length, 'external or generated item')}`);
          if (config.unread.length) this.log.warn(`${config.directory}: cannot read ${config.unread.join(', ')} without running Python`);
          // Each project has its own identifiers; REQ-001 of one is not REQ-001 of another.
          const foreign = configs.filter(o => o !== config && !config.directory.startsWith(`${o.directory}/`)).map(o => `${o.directory}/`);
          const own = others.filter(p => !foreign.some(f => p.startsWith(f)));
          this.projects.push({ project: new Project(config, this.files), folder, others: own, external });
        }
      }
    }
    this.indexes = await Promise.all(this.projects.map(p => p.project.index(p.others, p.external)));
    this.milliseconds = Date.now() - started;
  }

  /** The projects that can explain an identifier in a file, the one of the file first. */
  around(path: string): ProjectIndex[] {
    const own = this.indexes.filter(x => x.files.has(path) || path.startsWith(`${x.config.directory}/`));
    return [...own, ...this.indexes.filter(x => !own.includes(x))];
  }

  find(document: vscode.TextDocument, position: vscode.Position): { index: ProjectIndex; item: Item; range: vscode.Range } | undefined {
    const word = identifierAt(document.lineAt(position).text, position.character);
    if (!word) return undefined;
    const path = pathOf(document.uri);
    for (const index of this.around(path)) {
      // An ordinary word in code is no reference, even if an item has that name.
      if (parseIdentifier(word.id)?.number === undefined && !index.files.has(path)) continue;
      const item = index.items.get(word.id);
      if (item) return { index, item, range: new vscode.Range(position.line, word.start, position.line, word.start + word.id.length) };
    }
    return undefined;
  }
}

const location = (p: Place, id: string, caret = 0) =>
  new vscode.Location(uri(p.path), new vscode.Range(p.line, p.char + caret, p.line, p.char + caret + id.length));

/** Definitions start with a caret; a build reports generated items without a position. */
const definitions = (item: Item) => item.places.map(p => (item.external ? new vscode.Location(uri(p.path), new vscode.Position(p.line, 0)) : location(p, item.id, 1)));

function link(index: ProjectIndex, id: string): string {
  const item = index.items.get(id), place = item?.places[0];
  if (place) return `[${escape(id)}](${uri(place.path).with({ fragment: `L${place.line + 1},${place.char + 1}` }).toString()})`;
  return item?.external?.uri ? `[${escape(id)}](${item.external.uri})` : escape(id);
}

/** Group edges by phrase, as seen from one item. */
function traces(index: ProjectIndex, id: string): { phrase: string; ids: string[]; incoming: boolean }[] {
  const groups = new Map<string, { phrase: string; ids: string[]; incoming: boolean }>();
  const add = (edges: Edge[] | undefined, incoming: boolean) => {
    for (const e of edges ?? []) {
      const phrase = index.config.vocabulary.label(e.type, incoming ? 'inverse' : 'forward'), key = `${incoming} ${phrase}`;
      const group = groups.get(key) ?? { phrase, ids: [], incoming };
      group.ids.push(incoming ? e.source : e.target);
      groups.set(key, group);
    }
  };
  add(index.outgoing.get(id), false);
  add(index.incoming.get(id), true);
  for (const g of groups.values()) g.ids.sort(byNaturalOrder);
  return [...groups.values()];
}

/** Defined identifiers that are easily mistyped as `id`. */
function suggestions(index: ProjectIndex, id: string): string[] {
  const identifier = parseIdentifier(id);
  const members = identifier && index.families.get(identifier.family);
  if (!identifier || !members) return [];
  const same = members.filter(m => parseIdentifier(m)?.number === identifier.number);
  if (same.length) return same.slice(0, 3);
  const distance = (a: string, b: string): number => {
    let row = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const next = [i];
      for (let j = 1; j <= b.length; j++) next[j] = Math.min(row[j] + 1, next[j - 1] + 1, row[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      row = next;
    }
    return row[b.length];
  };
  return members.map(m => ({ m, d: distance(m, id) })).filter(x => x.d <= 1).sort((a, b) => a.d - b.d || byNaturalOrder(a.m, b.m)).slice(0, 3).map(x => x.m);
}

export async function activate(context: vscode.ExtensionContext): Promise<void> {
  const log = vscode.window.createOutputChannel('Tracey', { log: true });
  const workspace = new Workspace(log), problems = vscode.languages.createDiagnosticCollection('tracey');
  const everywhere: vscode.DocumentSelector = { scheme: 'file' };
  const relative = (path: string) => vscode.workspace.asRelativePath(uri(path));

  const hover: vscode.HoverProvider = {
    async provideHover(document, position) {
      await workspace.ready();
      const found = workspace.find(document, position);
      if (!found) return undefined;
      const { index, item, range } = found, { id } = item, text = new vscode.MarkdownString();
      text.appendMarkdown(`**${link(index, id)}**${item.title ? ` ${escape(item.title)}` : ''}\n\n`);
      if (item.external) text.appendMarkdown(item.external.uri || !item.places.length ? `From project ${escape(item.external.project)}\n\n` : 'Generated content\n\n');
      if (item.places.length > 1) text.appendMarkdown(`Defined ${item.places.length} times\n\n`);
      for (const t of traces(index, id)) {
        const shown = t.ids.slice(0, 12).map(x => {
          const title = index.items.get(x)?.title;
          return `- ${link(index, x)}${title ? ` ${escape(title)}` : ''}`;
        });
        if (t.ids.length > shown.length) shown.push(`- and ${t.ids.length - shown.length} more`);
        text.appendMarkdown(`*${escape(t.phrase)}*\n${shown.join('\n')}\n\n`);
      }
      const references = index.references.get(id)?.length ?? 0, others = index.mentions.get(id)?.length ?? 0;
      text.appendMarkdown(`${plural(references, 'reference')}${others ? `, ${plural(others, 'mention')} in other files` : ''}`);
      return new vscode.Hover(text, range);
    },
  };

  const definition: vscode.DefinitionProvider = {
    async provideDefinition(document, position) {
      await workspace.ready();
      const found = workspace.find(document, position);
      return found && definitions(found.item);
    },
  };

  const references: vscode.ReferenceProvider = {
    async provideReferences(document, position, { includeDeclaration }) {
      await workspace.ready();
      const found = workspace.find(document, position);
      if (!found) return undefined;
      const { index, item } = found;
      return [
        ...(includeDeclaration ? definitions(item) : []),
        ...[...index.references.get(item.id) ?? [], ...index.mentions.get(item.id) ?? []].map(p => location(p, item.id)),
      ];
    },
  };

  const highlights: vscode.DocumentHighlightProvider = {
    async provideDocumentHighlights(document, position) {
      await workspace.ready();
      const found = workspace.find(document, position);
      if (!found) return undefined;
      const { index, item } = found, path = pathOf(document.uri);
      return [
        ...item.places.filter(p => p.path === path && !item.external).map(p => new vscode.DocumentHighlight(location(p, item.id, 1).range, vscode.DocumentHighlightKind.Write)),
        ...[...index.references.get(item.id) ?? [], ...index.mentions.get(item.id) ?? []].filter(p => p.path === path)
          .map(p => new vscode.DocumentHighlight(location(p, item.id).range, vscode.DocumentHighlightKind.Read)),
      ];
    },
  };

  const completion: vscode.CompletionItemProvider = {
    async provideCompletionItems(document, position, _token, { triggerKind }) {
      const before = document.lineAt(position).text.slice(0, position.character);
      const typed = /[A-Za-z][A-Za-z0-9\-_.:]*$/.exec(before)?.[0];
      if (!typed || before[before.length - typed.length - 1] === '^') return undefined;
      await workspace.ready();
      const path = pathOf(document.uri), index = workspace.around(path)[0];
      if (!index) return undefined;
      const inside = index.files.has(path) || DOCUMENT.test(path);
      const lower = typed.toLowerCase();
      // In code, wait until a known family and its delimiter are complete.
      const families = [...index.families.values()].filter(ids => ids.some(id =>
        id.toLowerCase().startsWith(lower) && (inside ? true : /[-_.:]/.test(typed))));
      if (!families.length || (triggerKind === vscode.CompletionTriggerKind.TriggerCharacter && !/[-_.:]$/.test(typed))) return undefined;
      const range = new vscode.Range(position.translate(0, -typed.length), position);
      return families.flat().sort(byNaturalOrder).map((id, n) => {
        const item = index.items.get(id)!, entry = new vscode.CompletionItem({ label: id, description: item.title }, vscode.CompletionItemKind.Reference);
        entry.range = range;
        entry.filterText = `${id} ${item.title}`;
        entry.insertText = id;
        entry.sortText = String(n).padStart(6, '0');
        const place = item.places[0];
        entry.documentation = new vscode.MarkdownString([
          escape(item.title), place ? `${escape(relative(place.path))}:${place.line + 1}` : item.external ? `From project ${escape(item.external.project)}` : '',
          ...traces(index, id).map(t => `*${escape(t.phrase)}* ${t.ids.slice(0, 8).map(escape).join(', ')}${t.ids.length > 8 ? ', \u2026' : ''}`),
        ].filter(Boolean).join('\n\n'));
        return entry;
      });
    },
  };

  const symbols: vscode.WorkspaceSymbolProvider = {
    async provideWorkspaceSymbols(query) {
      await workspace.ready();
      const words = query.toLowerCase().split(/\s+/).filter(Boolean);
      return workspace.indexes.flatMap(index => [...index.items.values()]
        .filter(i => i.places.length && words.every(w => `${i.id} ${i.title}`.toLowerCase().includes(w)))
        .sort((a, b) => byNaturalOrder(a.id, b.id)).slice(0, 2000)
        .map(i => new vscode.SymbolInformation(`${i.id} ${i.title}`.trim(), vscode.SymbolKind.Key, relative(i.places[0].path), definitions(i)[0])));
    },
  };

  const lenses = new class implements vscode.CodeLensProvider {
    private readonly changed = new vscode.EventEmitter<void>();
    readonly onDidChangeCodeLenses = this.changed.event;
    refresh() { this.changed.fire(); }
    async provideCodeLenses(document: vscode.TextDocument) {
      if (!setting<boolean>('codeLens', document.uri)) return [];
      await workspace.ready();
      const path = pathOf(document.uri), out: vscode.CodeLens[] = [];
      for (const index of workspace.indexes) {
        if (!index.files.has(path)) continue;
        for (const item of index.items.values()) {
          if (item.row || item.external) continue;
          for (const place of item.places) {
            if (place.path !== path) continue;
            const range = location(place, item.id, 1).range;
            const show = (title: string, places: vscode.Location[]) => out.push(new vscode.CodeLens(range, {
              title, command: 'editor.action.showReferences', arguments: [document.uri, range.start, places],
            }));
            for (const t of traces(index, item.id).filter(x => x.incoming)) {
              const targets = t.ids.flatMap(id => definitions(index.items.get(id)!).slice(0, 1));
              if (targets.length) show(`${t.phrase} ${t.ids.length > 4 ? plural(t.ids.length, 'item') : t.ids.join(', ')}`, targets);
            }
            const traced = index.references.get(item.id) ?? [], mentioned = index.mentions.get(item.id) ?? [];
            show(`${traced.length ? plural(traced.length, 'reference') : 'no references'}${mentioned.length ? `, ${plural(mentioned.length, 'mention')}` : ''}`,
              [...traced, ...mentioned].map(p => location(p, item.id)));
          }
        }
      }
      return out;
    }
  }();

  const fixes: vscode.CodeActionProvider = {
    provideCodeActions(document, _range, { diagnostics }) {
      return diagnostics.filter(d => d.source === 'Tracey' && d.code === 'undefined_reference').flatMap(d => {
        const index = workspace.around(pathOf(document.uri))[0];
        return index ? suggestions(index, document.getText(d.range)).map(id => {
          const action = new vscode.CodeAction(`Change to ${id}${index.items.get(id)?.title ? ` (${index.items.get(id)!.title})` : ''}`, vscode.CodeActionKind.QuickFix);
          action.edit = new vscode.WorkspaceEdit();
          action.edit.replace(document.uri, d.range, id);
          action.diagnostics = [d];
          return action;
        }) : [];
      });
    },
  };

  const report = () => {
    problems.clear();
    const level = setting<string>('unknownIdentifiers'), all = new Map<string, vscode.Diagnostic[]>();
    const add = (path: string, d: vscode.Diagnostic) => all.set(path, [...all.get(path) ?? [], d]);
    for (const index of workspace.indexes) {
      if (level !== 'off') {
        for (const u of index.unknown) {
          const near = suggestions(index, u.id);
          const d = new vscode.Diagnostic(location(u, u.id).range, `${u.id} is not defined in these sources${near.length ? `; did you mean ${near.join(' or ')}?` : ''}`,
            level === 'hint' ? vscode.DiagnosticSeverity.Hint : vscode.DiagnosticSeverity.Information);
          d.source = 'Tracey';
          d.code = 'undefined_reference';
          add(u.path, d);
        }
      }
      for (const item of index.items.values()) {
        // Several items may request a number with the same all-zero suffix.
        if (item.places.length < 2 || item.external || parseIdentifier(item.id)?.pending) continue;
        item.places.forEach((p, n) => {
          const d = new vscode.Diagnostic(location(p, item.id, 1).range, `${item.id} is defined ${item.places.length} times`, vscode.DiagnosticSeverity.Warning);
          d.source = 'Tracey';
          d.code = 'duplicate_id';
          d.relatedInformation = item.places.filter((_, k) => k !== n).map(o => new vscode.DiagnosticRelatedInformation(location(o, item.id, 1), 'also defined here'));
          add(p.path, d);
        });
      }
    }
    for (const [path, list] of all) problems.set(uri(path), list);
  };

  const relevant = (path: string) => /\.tracey\.json$/.test(path) || !/\/(?:\.git|node_modules|_build|__pycache__)(?:\/|$)/.test(path);
  const watcher = vscode.workspace.createFileSystemWatcher('**/*');
  const structural = (u: vscode.Uri) => { if (relevant(pathOf(u))) workspace.schedule(true, 500); };
  context.subscriptions.push(
    log, workspace, problems, watcher,
    vscode.languages.registerHoverProvider(everywhere, hover),
    vscode.languages.registerDefinitionProvider(everywhere, definition),
    vscode.languages.registerReferenceProvider(everywhere, references),
    vscode.languages.registerDocumentHighlightProvider(everywhere, highlights),
    vscode.languages.registerCompletionItemProvider(everywhere, completion, '-', '_', '.', ':'),
    vscode.languages.registerWorkspaceSymbolProvider(symbols),
    vscode.languages.registerCodeLensProvider(everywhere, lenses),
    vscode.languages.registerCodeActionsProvider(everywhere, fixes, { providedCodeActionKinds: [vscode.CodeActionKind.QuickFix] }),
    workspace.onDidChange(() => { report(); lenses.refresh(); }),
    vscode.workspace.onDidOpenTextDocument(d => workspace.edited(d)),
    vscode.workspace.onDidChangeTextDocument(e => {
      if (e.document.uri.scheme !== 'file' || !e.contentChanges.length) return;
      workspace.edited(e.document);
      workspace.schedule(false);
    }),
    vscode.workspace.onDidCloseTextDocument(d => { workspace.closed(d); workspace.schedule(false, 500); }),
    watcher.onDidCreate(structural), watcher.onDidDelete(structural),
    watcher.onDidChange(u => {
      const path = pathOf(u);
      if (!relevant(path)) return;
      workspace.touched(path);
      workspace.schedule(/(?:\/conf\.py|\/\.hermesbaby|\.ya?ml|\.tracey\.json)$/.test(path), 500);
    }),
    vscode.workspace.onDidChangeWorkspaceFolders(() => workspace.schedule(true, 0)),
    vscode.workspace.onDidChangeConfiguration(e => { if (e.affectsConfiguration('tracey')) workspace.schedule(true, 0); }),
    vscode.commands.registerCommand('tracey.refresh', async () => { workspace.schedule(true, 0); }),
    vscode.commands.registerCommand('tracey.status', () => {
      for (const x of workspace.indexes) {
        const sum = (m: Map<string, unknown[]>) => [...m.values()].reduce((n, v) => n + v.length, 0);
        log.info([
          x.config.directory, plural(x.files.size, 'file'), plural(x.items.size, 'item'), plural(sum(x.references), 'reference'),
          plural(sum(x.outgoing), 'relationship'), `${plural(sum(x.mentions), 'mention')} in other files`, `${x.unknown.length} unknown`,
          x.config.unread.length ? `not readable: ${x.config.unread.join(', ')}` : '',
        ].filter(Boolean).join(' \u00b7 '));
      }
      log.info(`Last update took ${workspace.milliseconds} ms`);
      log.show();
    }),
  );
  await workspace.update();
}

export function deactivate(): void {}
