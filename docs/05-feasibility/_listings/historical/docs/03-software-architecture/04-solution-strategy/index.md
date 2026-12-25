# Solution strategy

Recognize strict paired definition candidates, malformed spans and bare references at the parser boundary, preserve source offsets and escaped state, use parsed structural tree for scope, collect global registry before resolution, normalize typed edges, generate views and export. Reuse shared core for Sphinx and CLI. Prefer documented extension interfaces; isolate version-sensitive hooks. Pure doctree text matching may lose escape/source information; evaluate before commitment.
