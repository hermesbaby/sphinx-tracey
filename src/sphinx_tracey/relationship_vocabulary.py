"""Built-in authoring vocabulary, independent of Sphinx output language (REQ-019).

Every entry lists explicit forward and inverse aliases for one canonical key.
Do not infer inflections or free-form prose; the grammar in relationships.py
checks complete declarations and validates normalized phrase collisions.
"""

from __future__ import annotations

Aliases = tuple[tuple[str, ...], tuple[str, ...]]

LANGUAGE_PACKS: dict[str, dict[str, Aliases]] = {
    "en": {
        "see": (("see", "see also"), ()),
        "satisfies": (("satisfies",), ("is satisfied by", "satisfied by")),
        "verifies": (("verifies",), ("is verified by", "verified by")),
        "implements": (("implements",), ("is implemented by", "implemented by")),
        "depends-on": (("depends on",), ("is required by", "required by")),
        "supersedes": (("supersedes",), ("is superseded by", "superseded by")),
        "derives-from": (("derives from", "is derived from"), ("is the basis for",)),
        "validates": (("validates",), ("is validated by", "validated by")),
        "mitigates": (("mitigates",), ("is mitigated by", "mitigated by")),
        "evaluates": (("evaluates",), ("is evaluated by", "evaluated by")),
        "evidences": (("evidences",), ("is evidenced by", "evidenced by")),
        "results-from": (("results from",), ("results in",)),
        "justifies": (("justifies",), ("is justified by", "justified by")),
        "affects": (("affects",), ("is affected by", "affected by")),
        "addresses": (("addresses",), ("is addressed by", "addressed by")),
        "fixes": (("fixes",), ("is fixed by", "fixed by")),
        "solves": (("solves",), ("is solved by", "solved by")),
        "resolves": (("resolves",), ("is resolved by", "resolved by")),
    },
    "de": {
        "see": (("siehe", "siehe auch"), ()),
        "satisfies": (
            ("erfüllt",),
            (
                "wird erfüllt durch",
                "wird erfüllt von",
                "ist erfüllt durch",
                "erfüllt durch",
            ),
        ),
        "verifies": (
            ("verifiziert", "prüft"),
            (
                "wird verifiziert durch",
                "verifiziert durch",
                "wird geprüft durch",
                "geprüft durch",
            ),
        ),
        "implements": (
            ("implementiert",),
            ("wird implementiert durch", "implementiert durch"),
        ),
        "depends-on": (
            ("hängt ab von",),
            ("wird benötigt von", "wird benötigt durch", "benötigt von"),
        ),
        "supersedes": (("ersetzt",), ("wird ersetzt durch", "ersetzt durch")),
        "derives-from": (
            ("leitet sich ab von", "ist abgeleitet von", "wird abgeleitet aus"),
            ("ist Grundlage für", "dient als Grundlage für"),
        ),
        "validates": (("validiert",), ("wird validiert durch", "validiert durch")),
        "mitigates": (
            ("mindert", "reduziert"),
            ("wird gemindert durch", "wird reduziert durch"),
        ),
        "evaluates": (
            ("bewertet", "evaluiert"),
            ("wird bewertet durch", "wird evaluiert durch"),
        ),
        "evidences": (("belegt",), ("wird belegt durch", "ist belegt durch")),
        "results-from": (("resultiert aus", "ergibt sich aus"), ("führt zu",)),
        "justifies": (
            ("begründet", "rechtfertigt"),
            ("wird begründet durch", "wird gerechtfertigt durch"),
        ),
        "affects": (
            ("betrifft", "beeinflusst"),
            ("ist betroffen von", "wird beeinflusst durch"),
        ),
        "addresses": (("adressiert",), ("wird adressiert durch",)),
        "fixes": (("behebt",), ("wird behoben durch", "behoben durch")),
        "solves": (("löst",), ("wird gelöst durch", "gelöst durch")),
        "resolves": (("klärt",), ("wird geklärt durch", "geklärt durch")),
    },
    "fr": {
        "see": (("voir", "voir aussi"), ()),
        "satisfies": (("satisfait",), ("est satisfait par", "est satisfaite par")),
        "verifies": (("vérifie",), ("est vérifié par", "est vérifiée par")),
        "implements": (("implémente",), ("est implémenté par", "est implémentée par")),
        "depends-on": (("dépend de",), ("est requis par", "est requise par")),
        "supersedes": (("remplace",), ("est remplacé par", "est remplacée par")),
        "derives-from": (("découle de", "dérive de"), ("sert de base à",)),
        "validates": (("valide",), ("est validé par", "est validée par")),
        "mitigates": (("atténue",), ("est atténué par", "est atténuée par")),
        "evaluates": (("évalue",), ("est évalué par", "est évaluée par")),
        "evidences": (("atteste",), ("est attesté par", "est attestée par")),
        "results-from": (("résulte de",), ("donne lieu à",)),
        "justifies": (("justifie",), ("est justifié par", "est justifiée par")),
        "affects": (("affecte",), ("est affecté par", "est affectée par")),
        "addresses": (("traite",), ("est traité par", "est traitée par")),
        "fixes": (("corrige",), ("est corrigé par", "est corrigée par")),
        "solves": (("résout",), ("est résolu par", "est résolue par")),
        "resolves": (("règle",), ("est réglé par", "est réglée par")),
    },
    "es": {
        "see": (("véase", "véase también", "ver", "ver también"), ()),
        "satisfies": (("satisface",), ("es satisfecho por", "es satisfecha por")),
        "verifies": (("verifica",), ("es verificado por", "es verificada por")),
        "implements": (("implementa",), ("es implementado por", "es implementada por")),
        "depends-on": (("depende de",), ("es requerido por", "es requerida por")),
        "supersedes": (
            ("reemplaza", "sustituye"),
            (
                "es reemplazado por",
                "es reemplazada por",
                "es sustituido por",
                "es sustituida por",
            ),
        ),
        "derives-from": (("se deriva de",), ("sirve de base para",)),
        "validates": (("valida",), ("es validado por", "es validada por")),
        "mitigates": (("mitiga",), ("es mitigado por", "es mitigada por")),
        "evaluates": (("evalúa",), ("es evaluado por", "es evaluada por")),
        "evidences": (
            ("aporta evidencia de",),
            ("está respaldado por", "está respaldada por"),
        ),
        "results-from": (("resulta de",), ("da lugar a",)),
        "justifies": (("justifica",), ("es justificado por", "es justificada por")),
        "affects": (("afecta",), ("es afectado por", "es afectada por")),
        "addresses": (("aborda",), ("es abordado por", "es abordada por")),
        "fixes": (("corrige",), ("es corregido por", "es corregida por")),
        "solves": (("soluciona",), ("es solucionado por", "es solucionada por")),
        "resolves": (("resuelve",), ("es resuelto por", "es resuelta por")),
    },
    "it": {
        "see": (("vedi", "vedi anche"), ()),
        "satisfies": (("soddisfa",), ("è soddisfatto da", "è soddisfatta da")),
        "verifies": (("verifica",), ("è verificato da", "è verificata da")),
        "implements": (("implementa",), ("è implementato da", "è implementata da")),
        "depends-on": (("dipende da",), ("è richiesto da", "è richiesta da")),
        "supersedes": (("sostituisce",), ("è sostituito da", "è sostituita da")),
        "derives-from": (("deriva da",), ("è alla base di",)),
        "validates": (("valida",), ("è validato da", "è validata da")),
        "mitigates": (("mitiga",), ("è mitigato da", "è mitigata da")),
        "evaluates": (("valuta",), ("è valutato da", "è valutata da")),
        "evidences": (("attesta",), ("è attestato da", "è attestata da")),
        "results-from": (("risulta da",), ("dà luogo a",)),
        "justifies": (("giustifica",), ("è giustificato da", "è giustificata da")),
        "affects": (("influisce su",), ("è influenzato da", "è influenzata da")),
        "addresses": (("affronta",), ("è affrontato da", "è affrontata da")),
        "fixes": (("corregge",), ("è corretto da", "è corretta da")),
        "solves": (("fornisce una soluzione a",), ("trova soluzione in",)),
        "resolves": (("risolve",), ("è risolto da", "è risolta da")),
    },
}


# Shared phrases such as Spanish/Italian "verifica" are one alias, not duplicate
# registrations. Keep conflicting directions/types separate for validation.
def builtin_vocabulary() -> dict[str, dict[str, tuple[str, ...]]]:
    combined: dict[str, dict[str, tuple[str, ...]]] = {}
    for pack in LANGUAGE_PACKS.values():
        for key, aliases in pack.items():
            entry = combined.setdefault(key, {})
            for direction, phrases in zip(("forward", "inverse"), aliases, strict=True):
                if phrases:
                    entry[direction] = tuple(
                        dict.fromkeys((*entry.get(direction, ()), *phrases))
                    )
    return combined


BUILTIN = builtin_vocabulary()
CONJUNCTIONS = ("and", "und", "et", "y", "e", "ed")
