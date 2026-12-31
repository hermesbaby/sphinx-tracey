# Tracey for VS Code

Navigate the engineering traceability of documentation written with
[sphinx-tracey](https://github.com/hermesbaby/sphinx-tracey), at source level and while you type.
It needs neither Sphinx nor Python.

| Feature                | How to use it                                                          |
| :--------------------- | :--------------------------------------------------------------------- |
| Go to definition       | F12 or Ctrl+click on an identifier                                     |
| Find references        | Shift+F12, also from the definition                                    |
| Hover                  | Title, relationships in both directions, number of references          |
| Completion             | Type `REQ-` or the start of a known family; it also filters by title   |
| Backlinks              | Shown above definitions; click to peek                                 |
| Go to item             | Ctrl+T, then an identifier or words of its title                       |
| Unknown, duplicate IDs | Listed in the Problems view, with corrections for likely typing errors |

## What it reads

| Source                                                                | Definitions | References | Relationships |
| :-------------------------------------------------------------------- | :---------: | :--------: | :-----------: |
| MyST Markdown, and files of any type that it includes                 |     yes     |    yes     |      yes      |
| `eval-rst` blocks and the reStructuredText that they include          |     yes     |    yes     |      yes      |
| CSV files of `csv-table`                                              |     yes     |    yes     |      yes      |
| PlantUML and Mermaid, embedded or as files, with local `!include`     |             |    yes     |               |
| SVG, Draw.io (also compressed) and `.drawio.svg`                      |             |    yes     |               |
| Any other text file: source code, YAML, unused diagrams, `.rst` pages |             |  mention   |               |

The first five rows follow the rules of Tracey. The last row is an addition for navigation: Tracey itself does not count these places as traces.

## What only a build knows

Items from data templates and items of other projects do not exist in the sources. If there is an
`index.tracey.json` in a usual build directory, or if you set `tracey.index`, the extension adds them from there.
The extension never writes an index, and the Sphinx build remains the authority for diagnostics.

`conf.py` is read, not executed. `exclude_patterns`, `myst_enable_extensions`, `tracey_vocabulary`,
`tracey_relationships` and `tracey_conjunctions` work if they are plain literals; YAML files in
`tracey_vocabulary` always work. *Tracey: Show Status* names settings that could not be read.

## Projects

The extension looks for a `conf.py` that names `sphinx_tracey` and for `.hermesbaby`, then for any other Sphinx
`conf.py`. Otherwise the whole folder is one project. Set `tracey.sourceDirectories` to choose yourself.

## Development

    npm install
    npm test                       # compares with an index built by Tracey itself
    npm run test:editor            # runs in a downloaded VS Code
    npm run package                # creates the .vsix with the development version 0.0.0
    node dist/cli.js path/to/repo  # prints the index

The grammar in `src/core/syntax.ts` and `src/core/vocabulary.ts` is a port of the Python modules of sphinx-tracey.
`tests/integration/test_vscode_extension.py` of the repository fails if Tracey and the files here disagree; it names the command that updates them.
