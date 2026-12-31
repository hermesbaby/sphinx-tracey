# Vocabulary and allocation

(built-in-relationship-vocabulary)=

## Built-in relationship vocabulary

All five built-in authoring languages are enabled together. The following tables list every accepted built-in forward and inverse phrase, including aliases and supported singular gender variants. Use the canonical key when filtering model exports, views or relationship-count constraints. An em dash means there is no built-in inverse phrase.

The engineering meanings apply across languages. The tables describe engineering intent, not imposed item families or a standard-specific metamodel. Without optional family restrictions, any resolved item IDs may be endpoints. Inverse phrases reverse the written endpoints; they do not create a second canonical type.

`addresses` expresses that an item addresses a problem or finding without necessarily solving it. Use `fixes` for correcting a defect, `solves` for providing a solution to a problem, and `resolves` for settling an issue or conflict. These are separate authored claims, not evidence that a defect has been verified as corrected or that an issue tracker has been closed. No one relationship implies another. Some natural-language translations overlap; the controlled vocabulary uses different phrases to preserve the intended canonical type.

`is-in` assigns an item to a state, phase or other group that is an item itself. It suits a lightweight status model: define the states as items, for example `^ST_todo` and `^ST_done`, and write `Is in ST_done.` or use a table column with the header `Is in`. Tracey does not know the meaning of a state and does not check transitions. The type has no inverse phrase. It is an authored claim and independent of structural containment, which never creates a relationship.

### English (en)

| Canonical type | Forward phrases               | Inverse phrases                   | Engineering meaning                                             |
| :------------- | :---------------------------- | :-------------------------------- | :-------------------------------------------------------------- |
| `see`          | see, see also                 | —                                 | Related information without a stronger claim.                   |
| `satisfies`    | satisfies                     | is satisfied by, satisfied by     | An item fulfills a requirement or need.                         |
| `verifies`     | verifies                      | is verified by, verified by       | A verification item checks a requirement.                       |
| `implements`   | implements                    | is implemented by, implemented by | A realization implements a specification or design.             |
| `depends-on`   | depends on                    | is required by, required by       | An item needs another item.                                     |
| `supersedes`   | supersedes                    | is superseded by, superseded by   | A newer item replaces an earlier one.                           |
| `derives-from` | derives from, is derived from | is the basis for                  | An item originates from a source requirement or need.           |
| `validates`    | validates                     | is validated by, validated by     | A validation item checks intended use or stakeholder needs.     |
| `mitigates`    | mitigates                     | is mitigated by, mitigated by     | A control reduces a risk or addresses its consequences.         |
| `evaluates`    | evaluates                     | is evaluated by, evaluated by     | An assessment evaluates an item or risk.                        |
| `evidences`    | evidences                     | is evidenced by, evidenced by     | An item provides evidence for a claim.                          |
| `results-from` | results from                  | results in                        | An outcome originates from an activity or event.                |
| `justifies`    | justifies                     | is justified by, justified by     | A rationale supports a decision or claim.                       |
| `affects`      | affects                       | is affected by, affected by       | A change or item has an impact on another.                      |
| `addresses`    | addresses                     | is addressed by, addressed by     | An item addresses a problem or finding.                         |
| `fixes`        | fixes                         | is fixed by, fixed by             | An item corrects a defect, fault or nonconformity.              |
| `solves`       | solves                        | is solved by, solved by           | An item provides a solution to a problem or challenge.          |
| `resolves`     | resolves                      | is resolved by, resolved by       | An item settles an open issue or conflict.                      |
| `is-in`        | is in                         | —                                 | An item is in a state, phase or other group.                    |

Additive conjunctions: `and`.

### German (de)

| Canonical type | Forward phrases                                             | Inverse phrases                                                              |
| :------------- | :---------------------------------------------------------- | :--------------------------------------------------------------------------- |
| `see`          | siehe, siehe auch                                           | —                                                                            |
| `satisfies`    | erfüllt                                                     | wird erfüllt durch, wird erfüllt von, ist erfüllt durch, erfüllt durch       |
| `verifies`     | verifiziert, prüft                                          | wird verifiziert durch, verifiziert durch, wird geprüft durch, geprüft durch |
| `implements`   | implementiert                                               | wird implementiert durch, implementiert durch                                |
| `depends-on`   | hängt ab von                                                | wird benötigt von, wird benötigt durch, benötigt von                         |
| `supersedes`   | ersetzt                                                     | wird ersetzt durch, ersetzt durch                                            |
| `derives-from` | leitet sich ab von, ist abgeleitet von, wird abgeleitet aus | ist Grundlage für, dient als Grundlage für                                   |
| `validates`    | validiert                                                   | wird validiert durch, validiert durch                                        |
| `mitigates`    | mindert, reduziert                                          | wird gemindert durch, wird reduziert durch                                   |
| `evaluates`    | bewertet, evaluiert                                         | wird bewertet durch, wird evaluiert durch                                    |
| `evidences`    | belegt                                                      | wird belegt durch, ist belegt durch                                          |
| `results-from` | resultiert aus, ergibt sich aus                             | führt zu                                                                     |
| `justifies`    | begründet, rechtfertigt                                     | wird begründet durch, wird gerechtfertigt durch                              |
| `affects`      | betrifft, beeinflusst                                       | ist betroffen von, wird beeinflusst durch                                    |
| `addresses`    | adressiert                                                  | wird adressiert durch                                                        |
| `fixes`        | behebt                                                      | wird behoben durch, behoben durch                                            |
| `solves`       | löst                                                        | wird gelöst durch, gelöst durch                                              |
| `resolves`     | klärt                                                       | wird geklärt durch, geklärt durch                                            |
| `is-in`        | ist in                                                      | —                                                                            |

Additive conjunctions: `und`.

### French (fr)

| Canonical type | Forward phrases       | Inverse phrases                         |
| :------------- | :-------------------- | :-------------------------------------- |
| `see`          | voir, voir aussi      | —                                       |
| `satisfies`    | satisfait             | est satisfait par, est satisfaite par   |
| `verifies`     | vérifie               | est vérifié par, est vérifiée par       |
| `implements`   | implémente            | est implémenté par, est implémentée par |
| `depends-on`   | dépend de             | est requis par, est requise par         |
| `supersedes`   | remplace              | est remplacé par, est remplacée par     |
| `derives-from` | découle de, dérive de | sert de base à                          |
| `validates`    | valide                | est validé par, est validée par         |
| `mitigates`    | atténue               | est atténué par, est atténuée par       |
| `evaluates`    | évalue                | est évalué par, est évaluée par         |
| `evidences`    | atteste               | est attesté par, est attestée par       |
| `results-from` | résulte de            | donne lieu à                            |
| `justifies`    | justifie              | est justifié par, est justifiée par     |
| `affects`      | affecte               | est affecté par, est affectée par       |
| `addresses`    | traite                | est traité par, est traitée par         |
| `fixes`        | corrige               | est corrigé par, est corrigée par       |
| `solves`       | résout                | est résolu par, est résolue par         |
| `resolves`     | règle                 | est réglé par, est réglée par           |
| `is-in`        | est dans              | —                                       |

Additive conjunctions: `et`.

### Spanish (es)

| Canonical type | Forward phrases                        | Inverse phrases                                                              |
| :------------- | :------------------------------------- | :--------------------------------------------------------------------------- |
| `see`          | véase, véase también, ver, ver también | —                                                                            |
| `satisfies`    | satisface                              | es satisfecho por, es satisfecha por                                         |
| `verifies`     | verifica                               | es verificado por, es verificada por                                         |
| `implements`   | implementa                             | es implementado por, es implementada por                                     |
| `depends-on`   | depende de                             | es requerido por, es requerida por                                           |
| `supersedes`   | reemplaza, sustituye                   | es reemplazado por, es reemplazada por, es sustituido por, es sustituida por |
| `derives-from` | se deriva de                           | sirve de base para                                                           |
| `validates`    | valida                                 | es validado por, es validada por                                             |
| `mitigates`    | mitiga                                 | es mitigado por, es mitigada por                                             |
| `evaluates`    | evalúa                                 | es evaluado por, es evaluada por                                             |
| `evidences`    | aporta evidencia de                    | está respaldado por, está respaldada por                                     |
| `results-from` | resulta de                             | da lugar a                                                                   |
| `justifies`    | justifica                              | es justificado por, es justificada por                                       |
| `affects`      | afecta                                 | es afectado por, es afectada por                                             |
| `addresses`    | aborda                                 | es abordado por, es abordada por                                             |
| `fixes`        | corrige                                | es corregido por, es corregida por                                           |
| `solves`       | soluciona                              | es solucionado por, es solucionada por                                       |
| `resolves`     | resuelve                               | es resuelto por, es resuelta por                                             |
| `is-in`        | está en                                | —                                                                            |

Additive conjunctions: `y`.

### Italian (it)

| Canonical type | Forward phrases          | Inverse phrases                      |
| :------------- | :----------------------- | :----------------------------------- |
| `see`          | vedi, vedi anche         | —                                    |
| `satisfies`    | soddisfa                 | è soddisfatto da, è soddisfatta da   |
| `verifies`     | verifica                 | è verificato da, è verificata da     |
| `implements`   | implementa               | è implementato da, è implementata da |
| `depends-on`   | dipende da               | è richiesto da, è richiesta da       |
| `supersedes`   | sostituisce              | è sostituito da, è sostituita da     |
| `derives-from` | deriva da                | è alla base di                       |
| `validates`    | valida                   | è validato da, è validata da         |
| `mitigates`    | mitiga                   | è mitigato da, è mitigata da         |
| `evaluates`    | valuta                   | è valutato da, è valutata da         |
| `evidences`    | attesta                  | è attestato da, è attestata da       |
| `results-from` | risulta da               | dà luogo a                           |
| `justifies`    | giustifica               | è giustificato da, è giustificata da |
| `affects`      | influisce su             | è influenzato da, è influenzata da   |
| `addresses`    | affronta                 | è affrontato da, è affrontata da     |
| `fixes`        | corregge                 | è corretto da, è corretta da         |
| `solves`       | fornisce una soluzione a | trova soluzione in                   |
| `resolves`     | risolve                  | è risolto da, è risolta da           |
| `is-in`        | è in                     | —                                    |

Additive conjunctions: `e`, `ed`.

For example, the following declarations can be used in a project with the corresponding item definitions:

~~~markdown
CHG-001 fixes BUG-001.
PRB-001 is solved by ADR-001.
ISS-001 wird geklärt durch ADR-002.
~~~

The canonical edges point from the change to the defect, from the first decision to the problem, and from the second decision to the issue.

## Identifier allocation examples

Start with a saved, disposable project. The explicit `allocate` command discovers occupied numerical slots across all eligible files and the selected effective inventory, including recognized unresolved references. It uses the highest occupied slot plus one, not the lowest unused slot. Every pending request is ordered by physical project-relative path and byte position. The chosen suffix uses the greatest existing completed width, requested width and required digit count. Delimiter and case are preserved.

| Existing definitions / reserved slots | Pending request(s)     | Result(s)                      |
| :------------------------------------ | :--------------------- | :----------------------------- |
| `REQ-001`, `REQ-003`, `REQ-007`       | `^REQ-000`             | `^REQ-008` (gaps not reused)   |
| `REQ-009`                             | `^REQ:0000`            | `^REQ:0010`                    |
| `REQ-009`, `REQ-012` unresolved       | `^REQ-0`               | `^REQ-013`                     |
| `REQ-001`, `TC-003`                   | `^REQ-000`, `^TC-000`  | `^REQ-002`, `^TC-004`          |
| external `REQ-100`                    | `^REQ-000`             | `^REQ-101`                     |
| `REQ-001`, `REQ_001`                  | Any allocation request | Reject duplicate numeric slot  |
| `REQ-999999999999999999`              | `^REQ-000`             | Exhaustion: reject whole batch |

For example, `a.md` and `b.md` contain two independent pending requirements after a completed requirement:

~~~markdown
# A

^REQ-007 Existing requirement.

^REQ-000 New first requirement.
~~~

~~~markdown
# B

^REQ:0000 New second requirement.
~~~

With these files included in one Sphinx corpus, dry-run shows assignments to `REQ-008` and `REQ:0009` in that order. Run without `--dry-run` to replace only these tokens. A second run reports no pending numbers. There is no central ID reservation service: separate branches can allocate competing numbers. Resolve conflicts with the authors before merging; completed IDs never change automatically. Retain retired definitions in a clearly labeled retirement chapter if their number must remain reserved. Save files and re-run after stale-snapshot diagnostics. In a partial I/O failure, inspect reported completed paths and source changes; per-file atomic replacement is not a guarantee of transactionality across multiple files.
