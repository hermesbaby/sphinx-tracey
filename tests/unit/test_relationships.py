"""Vocabulary and grammar of controlled declarations."""

from __future__ import annotations

from pathlib import Path

import pytest

from sphinx_tracey.relationship_vocabulary import CONJUNCTIONS, LANGUAGE_PACKS
from sphinx_tracey.relationships import (
    BUILTIN,
    ConfigurationError,
    Vocabulary,
    parse_family,
)

VOCABULARY = Vocabulary.create()


def parse(text, vocabulary=VOCABULARY):
    result = vocabulary.parse(text)
    if result is None or result.predicate is None:
        return None
    subject = result.subject and result.subject[1]
    return (subject, *result.predicate[:2], [t for _, t in result.targets])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Verifies REQ-001 and REQ-002.",
            (None, "verifies", "forward", ["REQ-001", "REQ-002"]),
        ),
        (
            "REQ-003 is verified by TC-001",
            ("REQ-003", "verifies", "inverse", ["TC-001"]),
        ),
        ("is  verified   by TC-001;", (None, "verifies", "inverse", ["TC-001"])),
        ("SEE ALSO A-1, B-1, and C-1", (None, "see", "forward", ["A-1", "B-1", "C-1"])),
        (
            "Siehe auch A-1 & B-1 + C-1 und D-1",
            (None, "see", "forward", ["A-1", "B-1", "C-1", "D-1"]),
        ),
        ("Wird erfüllt durch A-1", (None, "satisfies", "inverse", ["A-1"])),
        (
            "depends on AUTHENTICATION",
            (None, "depends-on", "forward", ["AUTHENTICATION"]),
        ),
        ("REQ-1 Supersedes REQ:1", ("REQ-1", "supersedes", "forward", ["REQ:1"])),
    ],
)
def test_declarations(text, expected):
    """TST-15 (REQ-016, REQ-019): both languages, directions and all separators."""
    assert parse(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "This verifies REQ-001 completely.",
        "If possible, verifies REQ-001",
        "Does not verify REQ-001",
        "REQ-001 is not verified by TC-001",
        "Verifies REQ-001 or REQ-002",
        "Verifies REQ-001 REQ-002",
        "Verifies REQ-001,",
        "Verifies REQ-001-",
        "Verifies",
        "Verifies the login",
        "The user sees REQ-001",
    ],
)
def test_prose_is_not_interpreted(text):
    """TST-16 (REQ-016, REQ-019): no conditions, negation or language analysis."""
    assert parse(text) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Verifies: REQ-001", (None, "verifies", "forward", ["REQ-001"])),
        (
            "verifies: REQ-001, REQ_002 and REQ.003.",
            (None, "verifies", "forward", ["REQ-001", "REQ_002", "REQ.003"]),
        ),
        ("Verified by: TC-001;", (None, "verifies", "inverse", ["TC-001"])),
        ("Depends on:  A-1", (None, "depends-on", "forward", ["A-1"])),
        ("Siehe auch: A-1", (None, "see", "forward", ["A-1"])),
        # French typography puts a (non-breaking) space before the colon.
        ("Vérifie : A-1", (None, "verifies", "forward", ["A-1"])),
        ("Vérifie\N{NO-BREAK SPACE}: A-1", (None, "verifies", "forward", ["A-1"])),
        ("TC-001 verifies: REQ:001", ("TC-001", "verifies", "forward", ["REQ:001"])),
    ],
)
def test_colon_after_predicate(text, expected):
    """TST-15 (REQ-016, REQ-019): a colon may separate the phrase and the targets."""
    assert parse(text) == expected


@pytest.mark.parametrize("type_", sorted(BUILTIN))
def test_colon_after_every_builtin_phrase(type_):
    """TST-15 (REQ-016, REQ-019): the colon belongs to the grammar, not to a phrase."""
    for direction, phrases in BUILTIN[type_].items():
        for phrase in phrases:
            assert parse(f"{phrase}: B-2") == (None, type_, direction, ["B-2"])


@pytest.mark.parametrize(
    "text",
    [
        "Verifies:REQ-001",  # one identifier with a colon as its delimiter
        "Verifies:",
        "Verifies:: REQ-001",
        "Verifies: : REQ-001",
        "Verifies; REQ-001",
        "Verifies - REQ-001",
        ": REQ-001",
        "TC-001: verifies REQ-001",
        "Note: verifies REQ-001",
        "Does not verify: REQ-001",
        "Verifies: REQ-001 or REQ-002",
        "Verifies: REQ-001: REQ-002",
        "Verifies: the login of REQ-001",
        "Status: REQ-001",
    ],
)
def test_colon_does_not_relax_the_grammar(text):
    """TST-16 (REQ-016, REQ-019): one colon, only between phrase and targets."""
    assert parse(text) is None


def test_colon_in_configured_phrase():
    """TST-15 (REQ-019): a phrase that contains the colon keeps its own meaning."""
    vocabulary = Vocabulary.create(
        {
            "has-state": {"forward": ["State"]},
            "verifies": {"forward": ["Verifies:"]},
            "lists": {"forward": ["see:"]},
        }
    )
    assert parse("State: OPEN", vocabulary) == (None, "has-state", "forward", ["OPEN"])
    assert parse("Verifies: A-1", vocabulary) == (None, "verifies", "forward", ["A-1"])
    assert parse("see: A-1", vocabulary) == (None, "lists", "forward", ["A-1"])
    assert parse("see A-1", vocabulary) == (None, "see", "forward", ["A-1"])


def test_additive_configuration():
    """TST-15 (REQ-019): project vocabulary extends the reusable one."""
    vocabulary = Vocabulary.create(
        {
            "mitigates": {
                "forward": ["mitigates"],
                "neutral": ["Mitigation"],
                "families": [("DD", "RSK")],
            },
            "verifies": {"forward": ["checks"]},
        },
        ["as well as"],
    )
    assert parse("checks A-1 as well as B-1", vocabulary) == (
        None,
        "verifies",
        "forward",
        ["A-1", "B-1"],
    )
    neutral = vocabulary.find("mitigation")
    dd, rsk = parse_family("DD"), parse_family("RSK")
    assert vocabulary.orient(neutral, dd, rsk) == "forward"
    assert vocabulary.orient(neutral, rsk, dd) == "inverse"
    assert vocabulary.orient(neutral, dd, dd) is None
    assert not vocabulary.allows("mitigates", rsk, dd)
    assert vocabulary.allows("verifies", rsk, dd)


@pytest.mark.parametrize(
    ("relationships", "conjunctions"),
    [
        ({"references": {"forward": ["mentions"]}}, []),
        ({"x": {"forward": "x"}}, []),
        ({"x": {"forward": [" "]}}, []),
        ({"x": {"sideways": ["x"]}}, []),
        ({"x": {"forward": ["verifies"]}}, []),
        ({"x": {"families": ["A"]}}, []),
        ({"x": ["x"]}, []),
        ({}, "and"),
        ({}, [""]),
    ],
)
def test_invalid_configuration(relationships, conjunctions):
    """TST-15 (REQ-019): contradictions are errors instead of guesses."""
    with pytest.raises(ConfigurationError):
        Vocabulary.create(relationships, conjunctions)


def test_phrases_are_unambiguous():
    """TST-15 (REQ-016)."""
    assert len(VOCABULARY.phrases) == sum(
        len(phrases) for spec in BUILTIN.values() for phrases in spec.values()
    )


# Independent examples of each canonical type, one active/passive pair per language.
# TST-15: these are not generated from the production dictionary.
LANGUAGE_CASES = [
    ("see", "see", None, "siehe", None, "voir", None, "véase", None, "vedi", None),
    (
        "satisfies",
        "satisfies",
        "is satisfied by",
        "erfüllt",
        "wird erfüllt durch",
        "satisfait",
        "est satisfaite par",
        "satisface",
        "es satisfecho por",
        "soddisfa",
        "è soddisfatta da",
    ),
    (
        "verifies",
        "verifies",
        "is verified by",
        "prüft",
        "wird geprüft durch",
        "vérifie",
        "est vérifiée par",
        "verifica",
        "es verificada por",
        "verifica",
        "è verificata da",
    ),
    (
        "implements",
        "implements",
        "is implemented by",
        "implementiert",
        "wird implementiert durch",
        "implémente",
        "est implémentée par",
        "implementa",
        "es implementada por",
        "implementa",
        "è implementata da",
    ),
    (
        "depends-on",
        "depends on",
        "is required by",
        "hängt ab von",
        "wird benötigt von",
        "dépend de",
        "est requis par",
        "depende de",
        "es requerido por",
        "dipende da",
        "è richiesto da",
    ),
    (
        "supersedes",
        "supersedes",
        "is superseded by",
        "ersetzt",
        "wird ersetzt durch",
        "remplace",
        "est remplacée par",
        "reemplaza",
        "es reemplazada por",
        "sostituisce",
        "è sostituita da",
    ),
    (
        "derives-from",
        "derives from",
        "is the basis for",
        "leitet sich ab von",
        "ist Grundlage für",
        "découle de",
        "sert de base à",
        "se deriva de",
        "sirve de base para",
        "deriva da",
        "è alla base di",
    ),
    (
        "validates",
        "validates",
        "is validated by",
        "validiert",
        "wird validiert durch",
        "valide",
        "est validée par",
        "valida",
        "es validada por",
        "valida",
        "è validata da",
    ),
    (
        "mitigates",
        "mitigates",
        "is mitigated by",
        "mindert",
        "wird gemindert durch",
        "atténue",
        "est atténuée par",
        "mitiga",
        "es mitigada por",
        "mitiga",
        "è mitigata da",
    ),
    (
        "evaluates",
        "evaluates",
        "is evaluated by",
        "bewertet",
        "wird bewertet durch",
        "évalue",
        "est évaluée par",
        "evalúa",
        "es evaluada por",
        "valuta",
        "è valutata da",
    ),
    (
        "evidences",
        "evidences",
        "is evidenced by",
        "belegt",
        "wird belegt durch",
        "atteste",
        "est attestée par",
        "aporta evidencia de",
        "está respaldada por",
        "attesta",
        "è attestata da",
    ),
    (
        "results-from",
        "results from",
        "results in",
        "resultiert aus",
        "führt zu",
        "résulte de",
        "donne lieu à",
        "resulta de",
        "da lugar a",
        "risulta da",
        "dà luogo a",
    ),
    (
        "justifies",
        "justifies",
        "is justified by",
        "begründet",
        "wird begründet durch",
        "justifie",
        "est justifiée par",
        "justifica",
        "es justificada por",
        "giustifica",
        "è giustificata da",
    ),
    (
        "affects",
        "affects",
        "is affected by",
        "betrifft",
        "ist betroffen von",
        "affecte",
        "est affectée par",
        "afecta",
        "es afectada por",
        "influisce su",
        "è influenzata da",
    ),
    (
        "addresses",
        "addresses",
        "is addressed by",
        "adressiert",
        "wird adressiert durch",
        "traite",
        "est traitée par",
        "aborda",
        "es abordada por",
        "affronta",
        "è affrontata da",
    ),
    (
        "fixes",
        "fixes",
        "is fixed by",
        "behebt",
        "wird behoben durch",
        "corrige",
        "est corrigée par",
        "corrige",
        "es corregida por",
        "corregge",
        "è corretta da",
    ),
    (
        "solves",
        "solves",
        "is solved by",
        "löst",
        "wird gelöst durch",
        "résout",
        "est résolue par",
        "soluciona",
        "es solucionada por",
        "fornisce una soluzione a",
        "trova soluzione in",
    ),
    (
        "resolves",
        "resolves",
        "is resolved by",
        "klärt",
        "wird geklärt durch",
        "règle",
        "est réglée par",
        "resuelve",
        "es resuelta por",
        "risolve",
        "è risolta da",
    ),
]


@pytest.mark.parametrize(
    ("type_", "phrase", "direction"),
    [
        (row[0], phrase, "forward" if i % 2 == 0 else "inverse")
        for row in LANGUAGE_CASES
        for i, phrase in enumerate(row[1:])
        if phrase is not None
    ],
)
def test_builtin_multilingual_relationships(type_, phrase, direction):
    """TST-15 (REQ-016, REQ-019): all five languages and canonical directions."""
    assert parse(f"A-1 {phrase} B-2.") == ("A-1", type_, direction, ["B-2"])
    assert parse(f"{phrase.upper()} B-2") == (None, type_, direction, ["B-2"])
    assert VOCABULARY.find(phrase)[:2] == (type_, direction)


@pytest.mark.parametrize("conjunction", ["and", "und", "et", "y", "e", "ed"])
def test_multilingual_additive_conjunctions(conjunction):
    """TST-15 (REQ-019): mixed-language lists and additive separators."""
    assert parse(f"vérifie A-1, B-2 {conjunction} C-3") == (
        None,
        "verifies",
        "forward",
        ["A-1", "B-2", "C-3"],
    )


@pytest.mark.parametrize(
    "text",
    [
        "A-1 ne vérifie pas B-2",
        "A-1 no verifica B-2",
        "A-1 non verifica B-2",
        "vérifie A-1 ou B-2",
        "verifica A-1 o B-2",
        "verifica A-1 oppure B-2",
    ],
)
def test_multilingual_prose_and_disjunction(text):
    """TST-16 (REQ-016, REQ-019): no negation or alternative assertion."""
    assert parse(text) is None


def test_additional_language_via_configuration():
    """TST-15 (REQ-019): additional languages remain additive."""
    vocabulary = Vocabulary.create(
        {
            "verifies": {
                "forward": ["verifieert"],
                "inverse": ["wordt geverifieerd door"],
            }
        },
        ["en"],
    )
    assert parse("verifieert A-1 en B-2", vocabulary) == (
        None,
        "verifies",
        "forward",
        ["A-1", "B-2"],
    )
    assert parse("A-1 wordt geverifieerd door B-2", vocabulary) == (
        "A-1",
        "verifies",
        "inverse",
        ["B-2"],
    )
    assert parse("vérifie A-1", vocabulary) == (None, "verifies", "forward", ["A-1"])


@pytest.mark.parametrize("type_", ["fixes", "solves", "resolves"])
def test_problem_resolution_configuration(type_):
    """TST-15 (REQ-019): same-type additions but no ambiguous alias."""
    vocabulary = Vocabulary.create({type_: {"forward": [type_, "handles"]}})
    assert parse("handles A-1", vocabulary) == (None, type_, "forward", ["A-1"])
    with pytest.raises(ConfigurationError):
        Vocabulary.create({"different": {"forward": [type_]}})


@pytest.mark.parametrize(
    "text",
    [
        "A-1 does not fix B-2",
        "A-1 solves B-2 or B-3",
        "A-1 might resolve B-2",
        "A-1 no resuelve B-2",
        "A-1 ne corrige pas B-2",
        "A-1 non risolve B-2",
    ],
)
def test_problem_resolution_not_inferred(text):
    """TST-16 (REQ-016, REQ-019): no qualified or alternative positive claims."""
    assert parse(text) is None


def test_user_guide_documents_complete_builtin_vocabulary():
    """TST-15 (REQ-019): exhaustive reference stays synchronized with the packs."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    guide = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    section = guide.split("## Built-in relationship vocabulary", 1)[1].split(
        "## Identifier allocation examples", 1
    )[0]
    documented = {}
    conjunctions = set()
    for lang in LANGUAGE_PACKS:
        start = next(
            line
            for line in section.splitlines()
            if line.startswith("### ") and line.endswith(f"({lang})")
        )
        table = section.split(start, 1)[1].split("### ", 1)[0]
        rows = {}
        for line in table.splitlines():
            if line.startswith("| `"):
                type_, forward, inverse, *_ = (
                    cell.strip() for cell in line.strip("|").split("|")
                )
                rows[type_.strip("`")] = (
                    tuple(forward.split(", ")),
                    () if inverse == "—" else tuple(inverse.split(", ")),
                )
            elif line.startswith("Additive conjunctions: "):
                conjunctions.update(line.split("`")[1::2])
        documented[lang] = rows
    assert documented == LANGUAGE_PACKS
    assert conjunctions == set(CONJUNCTIONS)
    assert set(BUILTIN) == {row[0] for row in LANGUAGE_CASES}
    for pack in documented.values():
        for type_, (forward, inverse) in pack.items():
            for direction, phrases in (("forward", forward), ("inverse", inverse)):
                for phrase in phrases:
                    assert parse(f"A-1 {phrase} B-2.") == (
                        "A-1",
                        type_,
                        direction,
                        ["B-2"],
                    )
