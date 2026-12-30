# Product overview

**Write the document first. The traceability follows.**

Good engineering documents tell a story: a hazard, the requirement that answers it, the reasoning behind a limit, the test that shows it works. Traceability tools often interrupt this story. The text moves into forms and boxes, and the reader loses the thread.

sphinx-tracey keeps the story intact. Your headings, paragraphs, lists and tables stay as they are. Add a short identifier, and a section *is* a requirement. Write “Verifies …” in a sentence, and the sentence *is* the link.

## See it on one page

This is a complete, traceable document:

~~~markdown
# Blocked infusion line

If the line is blocked, the patient receives no medication, and nobody
in the room can see it. ^HAZ-001

## Alarm on a blocked line ^ALM-001

The pump shall raise an audible alarm within 10 seconds. Mitigates HAZ-001.

Ten seconds is a compromise. A shorter limit would trigger false alarms
whenever the patient moves an arm.

## Test with a clamped line ^CHK-001

Clamp the line and measure the time until the alarm sounds. Verifies ALM-001.
~~~

Three identifiers and two short sentences make it traceable. Everything else is the text that you would have written anyway, and it reads just as well in GitHub, in an editor or in a code review.

From this page, Tracey knows that the test verifies the alarm requirement and that the alarm requirement mitigates the hazard. It can therefore tell you that the hazard is covered by a test, two steps away, although nobody wrote that down.

## Light for the writer

- **Nothing to set up.** Add `sphinx_tracey` to the Sphinx extensions and start. You do not declare item types, prefixes or a data model.
- **One character to learn.** A caret in front of an identifier defines an item. The bare identifier refers to it from anywhere, regardless of files and folders.
- **Start whenever you like.** Identify items while you write, or add identifiers to finished documents months later. The text does not move.
- **No number bookkeeping.** Write `^REQ-000`, and the allocation command assigns the next free number.
- **Your language.** Relationships are recognized in English, German, French, Spanish and Italian. You can add your own terms.

## Undisturbed for the reader

The reader sees a document, not a database printout. Rationale, figures and tables stay beside the requirement that they explain, because the whole section belongs to the item. Each reference becomes a link, and each definition shows its identifier in discreet brackets.

~~~{figure} ../_figures/auditor-holds_or_is.drawio.svg
:alt: Two sections. In the first, a separate item box sits inside the section, and the rationale, figure and table stay outside the item. In the second, the whole section with rationale, figure and table is the item.

The section does not hold the requirement. It is the requirement. Identifiers are fictional.
~~~

## Strict where it matters

Light authoring does not mean loose traceability. Every link comes from an explicit statement. Tracey never guesses a relationship from similar wording, from nesting or from an arrow in a diagram.

Suppose that the test above contains a typing error, and the project requires every alarm requirement to be verified. The build then reports both problems with file and line:

~~~text
index.md:6: WARNING: ALM-001 has 0 incoming 'verifies' relationships, expected at least 1
index.md:15: WARNING: ALM-01 is not defined; did you mean ALM-001?
~~~

In a strict build, these warnings stop the pipeline. You find the gap before the auditor does.

## Proof: this specification

The document that you are reading is written this way. The following report is not a screenshot. Tracey generates it from the text of this specification in every build, and the build fails if a software requirement has no verification scenario:

~~~{tracey-report}
:source: REQ
:target: TST
:relationship: verifies
:direction: backward
:min-coverage: 100
:uncovered:
~~~

The report shows declared links, not test results. In the HTML edition, you can also browse all items in the [live explorer](../03-specification/05-interface-specifications/02-traceability-explorer.md).

(product-capabilities)=

## What you get

All capabilities in this table are implemented and covered by automated tests.

| Capability           | What it does for you                                                                                                                     |
| :------------------- | :--------------------------------------------------------------------------------------------------------------------------------------- |
| Items everywhere     | Sections, paragraphs, list entries, table rows, definition lists, figures, glossary entries and rows of local CSV files can be items.    |
| Typed relationships  | Sentences and table columns declare links such as *verifies*, *satisfies* or *mitigates*. The reverse direction is derived.              |
| Diagrams take part   | Identifiers in PlantUML, Mermaid, SVG and Draw.io files count as references. The drawings are never changed.                             |
| Views where you want | Indexes, lists, matrices and coverage reports appear in HTML and PDF. HTML adds an interactive explorer with backlinks and findings.     |
| Quality gates        | The build finds duplicates, broken references and missing links. The command line checks coverage thresholds, also across several steps. |
| Several repositories | A shared Git inventory connects projects, selects the matching branch and works offline from its cache.                                  |
| Open data            | HTML and PDF builds also write a documented JSON model for scripts, CI jobs and AI agents. The Markdown files remain the only source.    |

## What Tracey leaves to others

Tracey does not manage typed item fields, status workflows or test results, and a declared link is not evidence that a test passed. It does not certify compliance.

The first release on PyPI is still pending. Until then, [install Tracey from the repository](../02-user-documentation/01-user-guide/01-getting-started.md). See the [current project status](../05-development-and-maintenance/05-current-status.md) for the remaining release steps.

## Where to go next

- **Try it:** The [tutorial](../02-user-documentation/01-user-guide/01-getting-started.md) takes you from an empty folder to a linked document with a matrix.
- **Use it with your notes:** [Alignment with Foam and Obsidian](05-ecosystem-and-interoperability.md) shows how one repository serves both.
- **Compare it:** [Comparison with other Sphinx traceability extensions](06-solution-comparison.md) shows how Tracey, mlx.traceability and Sphinx-Needs differ.

~~~{toctree}
:hidden:

05-ecosystem-and-interoperability
06-solution-comparison
~~~
