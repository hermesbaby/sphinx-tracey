# Documentation conventions

| ID | Convention |
|---|---|
| DC-001 | Documentation under docs/ |
| DC-002 | Every chapter directory has index.md |
| DC-003 | Two-digit numeric directory prefixes |
| DC-004 | Two-digit numeric Markdown basename prefixes |
| DC-005 | Prefixes reflect reading order |
| DC-006 | Numbering local to each directory |
| DC-007 | index.md and resource directories such as _figures/ are exempt |
| DC-008 | Lowercase kebab-case names |
| DC-009 | Illustrations in owning chapter's _figures/ |
| DC-010 | Prefer genuine editable .drawio.svg, then .svg, then .png |
| DC-011 | toctree order corresponds to filesystem order |
| DC-012 | Engineering identities independent of file order |

American English, MyST Markdown, Sphinx HTML and LaTeX/PDF, arc42 SWAD. Embed graphics by relative link, never raw SVG in Markdown. Empty resource directories cannot be tracked by Git; add only when figures exist. Preserve accepted decisions; keep rejected alternatives as rationale; distinguish normative requirements, preliminary design, and verified results. Use one authoritative source for behavior and cross-reference it. Keep test selection techniques and input fixture links current. Future AGENTS.md shall point here; autonomous implementation instructions are subsequent work.

Dogfood intended Tracey identifiers using TR-FR, TR-NFR, TR-ADR, TR-EXP, TR-DD, TR-TC, TR-RISK, TR-OD, TR-AP, TR-UC. Earlier AT prefixes migrated with number preserved. Define engineering artifacts using strict paired exclamation marks (e.g. `!TR-FR-001!`); refer to them by bare IDs. Code examples are fenced or use inline code to avoid creating false definitions or references once Tracey is activated.
