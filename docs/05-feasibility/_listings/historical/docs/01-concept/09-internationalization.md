# Internationalization

Canonical relationship keys and JSON properties are language-independent. Authoring vocabularies may include several explicitly enabled language packs (initial proposals: English and German; French examples demonstrate extensibility). Forward, inverse and neutral phrases are configurable. Generated view labels and diagnostics use Sphinx localization where translations are available; changing output language must not change the engineering graph.

Punctuation separators (comma, ampersand, plus) work regardless of language. Language packs supply known additive conjunctions. Arbitrary single-word separators are optional and disabled by default, since words such as “except”, “or” and “not” must not silently establish relationships.

See [relationship grammar](../02-system-requirements/06-relationship-resolution.md).
