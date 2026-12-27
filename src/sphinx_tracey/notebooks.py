"""Coexist with MyST-NB's native notebook parser in the HermesBaby stack."""

from myst_nb.sphinx_ import Parser as NativeNotebookParser

from .parser import Parser


class NotebookParser(NativeNotebookParser, Parser):
    """Native notebook handling; Tracey's MyST parser for ordinary Markdown.

    MyST-NB delegates ordinary Markdown and translated messages to its base
    parser. The cooperative MRO selects Tracey's existing Markdown adapter
    for exactly those inputs without replacing native notebook processing.
    """

    supported = ("myst-nb",)
