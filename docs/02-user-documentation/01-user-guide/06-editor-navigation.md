# Navigating in VS Code

**DR;TL:** The Tracey extension for VS Code follows identifiers while you write. It reads the sources directly, so it works without Sphinx or Python and includes text that you have not saved yet. The Sphinx build remains the authority for diagnostics.

## Installation

Releases of the extension are published in the Visual Studio Marketplace as **Tracey for Sphinx**, with the identifier `hermesbaby.tracey`. Install them in the Extensions view of VS Code, which also updates them.

Without access to the marketplace, download the `.vsix` file from the [releases](https://github.com/hermesbaby/sphinx-tracey/releases) whose names begin with "VS Code extension", or build it from the [sources](https://github.com/hermesbaby/sphinx-tracey/tree/main/editors/vscode). Then use the command *Extensions: Install from VSIX*. You update such an installation yourself.

There is nothing to configure for an ordinary project. The version contains the date of the release: `2027.105.2` is the second release of the extension, published on 5 January 2027.

## Features

| Task                                    | In VS Code                                                  |
| :-------------------------------------- | :---------------------------------------------------------- |
| Go to the definition of an identifier   | F12, or Ctrl and click                                      |
| Find all references                     | Shift+F12, also on the definition itself                    |
| See title and relationships             | Point at an identifier                                      |
| Insert an identifier                    | Type the start of a known family, such as `REQ-`            |
| Follow backlinks                        | Select a backlink or the number of references above an item |
| Search items by identifier or title     | Ctrl+T                                                      |
| Find undefined or duplicate identifiers | Problems view; a quick fix offers likely corrections        |

Backlinks of table rows appear only when you point at the identifier, so that they do not interrupt the table.

## Supported sources

| Source                                                               | Definitions | References | Relationships |
| :------------------------------------------------------------------- | :---------: | :--------: | :-----------: |
| MyST Markdown and the files that it includes                         | Yes         | Yes        | Yes           |
| Embedded reStructuredText                                            | Yes         | Yes        | Yes           |
| CSV files of tables                                                  | Yes         | Yes        | Yes           |
| PlantUML, Mermaid, SVG and Draw.io                                   | No          | Yes        | No            |
| Other text files, such as source code, data and standalone rST pages | No          | Mentions   | No            |

The first four rows follow the rules of this guide. The last row is an addition of the editor: it helps you to find the code that names a requirement, but Tracey does not count these mentions as references. A graphic is a source only if a document incorporates it; otherwise its identifiers are mentions, too.

## Limits

- **Generated and external items:** items from data templates or from other projects are not in your sources. If a build directory contains an `index.tracey.json`, the extension takes these items from there. You can also select an index with the setting `tracey.index`.
- **Configuration:** the extension reads `conf.py`, but does not execute it. Vocabulary and exclusions work if they are written as literal values or in YAML files. The command *Tracey: Show Status* names settings that it could not read.
- **Diagnostics:** an undefined identifier is only an information, because a build may know more definitions. Use the build and the [analysis commands](05-exports-and-analysis.md) for quality gates.
- **Allocation:** the extension does not assign numbers. Use `sphinx-tracey allocate` as described in [authoring](02-authoring.md).

## Projects

The extension looks for a `conf.py` that names `sphinx_tracey` and for a `.hermesbaby` file. Each project has its own identifiers. Use the setting `tracey.sourceDirectories` to select the documentation directories yourself.
