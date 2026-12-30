"""WP-1 first probe: native observational hook, scope/position feasibility."""
from __future__ import annotations
import json, os, pickle, re, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
from importlib.metadata import version
from docutils import nodes
from myst_parser.config.main import MdParserConfig
from myst_parser.parsers.mdit import create_md_parser
from markdown_it.renderer import RendererHTML
from observer import install_observer

ROOT = Path(__file__).resolve().parent
SAMPLE = """---
myst:
  enable_extensions: [deflist, colon_fence, dollarmath, substitution, strikethrough]
  substitutions:
    example: '^REQ-000'
---

# Fixture

## Section ^REQ-001

Müller sees REQ-042. REQ-042: REQ_003 AUTH.

^REQ-002 Leading paragraph
continues with REQ-042.

- ^REQ-010 List introduction
  - child REQ-042

^REQ-000
: Definition text REQ-042.

Setext ^REQ-011
---------------

| ID | Description | Reference |
|---|---|---|
| ^REQ-012 | same REQ-042 | same REQ-042 |

:::{list-table} Native list table
:header-rows: 1

* - ID
  - Text
* - ^REQ-013
  - Body REQ-042
:::

:::{note} 
^REQ-014 Note paragraph REQ-042.
:::

:::{include} part.md.inc
:start-line: 1
:end-line: 2
:::

`^REQ-090 REQ-042` \\^REQ-091 \\^REQ-042
[$REQ-042$](https://example.com/REQ-042)
![^REQ-092 REQ-042](https://example.com/icon.png)
[[example#^REQ-093]] ![[example#^REQ-094]]
<!-- ^REQ-095 REQ-042 -->
<span>^REQ-096 REQ-042</span>
~~^REQ-097 REQ-042~~
{{example}}
$^REQ-098 REQ-042$

- `literal ^REQ-099`

```text
^REQ-100 REQ-042
```

^REQ--001
^REQ/001
^123
^REQ-
"""

def signature(tokens):
    def clean(t):
        return (t.type,t.tag,t.nesting,t.content,t.map,t.attrs,
                [clean(c) for c in t.children or []])
    return [clean(t) for t in tokens]

def lexical():
    cfg=MdParserConfig(enable_extensions={"deflist","colon_fence","dollarmath","substitution","strikethrough"})
    base=create_md_parser(cfg,RendererHTML)
    md=create_md_parser(cfg,RendererHTML)
    install_observer(md)
    a=base.parse(SAMPLE); b=md.parse(SAMPLE)
    assert signature(a)==signature(b), "native token parity failed"
    observed=[c for t in b for c in t.meta.get("probe_candidates",[])]
    print("top-level native token parity PASS; candidates",Counter(x["kind"] for x in observed))
    assert {x["token"] for x in observed if x["kind"]=="definition"}=={
        "^REQ-001","^REQ-002","^REQ-010","^REQ-000","^REQ-011","^REQ-012"}
    assert {x["token"] for x in observed if x["kind"]=="malformed"}=={
        "^REQ--001","^REQ/001","^123","^REQ-"}
    assert Counter(x["token"] for x in observed if x["kind"]=="reference")=={
        "REQ-042":7,"REQ_003":1,"AUTH":1}
    return b

def run(root, probe, builder, name):
    env=os.environ.copy();env["WP1_PROBE"]=str(int(probe))
    cmd=[sys.executable,"-m","sphinx","-W","--keep-going","-b",builder,
         "-d",str(root/name/"doctrees"),str(root/"src"),str(root/name/"out")]
    p=subprocess.run(cmd,env=env,capture_output=True,text=True)
    (root/(name+".log")).write_text(p.stdout+p.stderr)
    if p.returncode: print((p.stdout+p.stderr)[-4000:]);raise AssertionError(name)
    print(name,"PASS")

def metadata(tree):
    for node in tree.findall(nodes.Element):
        for record in node.get("probe",[]):
            yield node,record

def scope(node):
    # A small selected-scope demonstrator; not complete precedence semantics.
    if isinstance(node,nodes.title) and isinstance(node.parent,nodes.section):
        return node.parent
    if isinstance(node,nodes.term) and isinstance(node.parent,nodes.definition_list_item):
        return node.parent
    for p in ancestors(node):
        if isinstance(p,nodes.row):
            return p
        if isinstance(p,nodes.list_item) and p.children and p.children[0] is node:
            return p
    return node

def ancestors(node):
    while node is not None:
        yield node;node=node.parent

def naive_positions(raw, record, candidate):
    if not record["map"]: return None
    start,end=record["map"]
    lines=raw.splitlines(keepends=True)
    base=sum(map(len,lines[:start-1]))
    window=b"".join(lines[start-1:end-1])
    token=candidate["token"].encode()
    found=[base+m.start() for m in re.finditer(re.escape(token),window)]
    return (found[0],found[0]+len(token)) if len(found)==1 else None

def positions(raw, record, candidate, node):
    """Selected native maps, whole logical inline line alignment and cell ordinal.
    Fail closed for non-exact alignments; no claim of general byte mapping."""
    if not record["map"]: return None
    start,end=record["map"]
    physical=raw.splitlines(keepends=True)
    logical=record["content"].split("\n")
    # markdown-it deflist term emits a zero-width line map in this version.
    if not 1<=start<=end<=len(physical)+1 or len(logical)!=max(1,end-start):
        return None
    before=record["content"][:candidate["start"]]
    index=before.count("\n")
    within=len(before.rsplit("\n",1)[-1])
    full=logical[index].encode()
    offset=sum(map(len,physical[:start+index-1]))
    line=physical[start+index-1]
    # A row's raw line is shared by every cell, so use native cell ordinal.
    # This fixture supports simple pipe rows only; escaped delimiters fail closed.
    if isinstance(node.parent,nodes.entry) and isinstance(node.parent.parent,nodes.row):
        if b"|" in line and b"\\|" not in line:
            row=node.parent.parent
            cells=list(re.finditer(rb"[^|]+",line.strip(b"\r\n")))
            cells=[m for m in cells if m.group().strip()]
            col=row.children.index(node.parent)
            if len(cells)!=len(row.children) or col>=len(cells):return None
            cell=cells[col]
            offset+=cell.start();line=cell.group()
    matches=list(re.finditer(re.escape(full),line))
    if len(matches)!=1:return None
    offset+=matches[0].start()+len(logical[index][:within].encode())
    candidate_bytes=candidate["token"].encode()
    if raw[offset:offset+len(candidate_bytes)]!=candidate_bytes:return None
    return (offset,offset+len(candidate_bytes))

def integration(root,newline,unicode_text):
    src=root/"src";src.mkdir(parents=True)
    (src/"conf.py").write_text(f"""
import os,sys
sys.path.insert(0,{str(ROOT)!r})
extensions=['myst_parser']
if os.environ.get('WP1_PROBE')=='1': extensions.append('observer')
project='WP1'
myst_enable_extensions=[]
suppress_warnings=['myst.strikethrough']
latex_documents=[('index','wp1.tex','WP1','Tracey','howto')]
""")
    # UTF8 + CRLF input to stress distinction between character and byte ranges.
    raw=(SAMPLE if unicode_text else SAMPLE.replace("Müller","Muller")).replace("\n",newline).encode()
    (src/"index.md").write_bytes(raw)
    (src/"part.md.inc").write_bytes(("Excluded ^REQ-199\n^REQ-015 Included REQ-042.\nExcluded ^REQ-198\n").replace("\n",newline).encode())
    run(root,False,"html","native")
    run(root,True,"html","observed")
    assert (root/"native/out/index.html").read_bytes()==(root/"observed/out/index.html").read_bytes()
    print("HTML byte parity PASS")
    tree=pickle.loads((root/"observed/doctrees/index.doctree").read_bytes())
    all_found=[]
    semantic=[]
    for node,record in metadata(tree):
        for c in record["candidates"]:
            physical=Path(record["source"]).read_bytes()
            span=positions(physical,record,c,node)
            naive=naive_positions(physical,record,c)
            all_found.append((c["kind"],c["token"],scope(node).tagname,record["map"],span,naive,Path(record["source"]).name))
            semantic.append((node,record,c))
    if newline=="\r\n" and unicode_text:
        for row in all_found: print(row)
    defs={r[1]:r[2] for r in all_found if r[0]=="definition"}
    expected={"^REQ-001":"section","^REQ-002":"paragraph","^REQ-010":"list_item",
              "^REQ-000":"definition_list_item","^REQ-011":"section","^REQ-012":"row",
              "^REQ-013":"row","^REQ-014":"paragraph","^REQ-015":"paragraph"}
    print("scope comparison:",{key:(expected[key],defs.get(key)) for key in expected})
    assert defs==expected,defs
    assert all(r[4] is not None for r in all_found),all_found
    assert len({(r[6],r[4]) for r in all_found})==len(all_found)
    for name in {r[6] for r in all_found}:
        spans=sorted(r[4] for r in all_found if r[6]==name)
        assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
    assert sum(r[5] is None for r in all_found)>=5
    print("exact selected spans PASS:",len(all_found),"versus naive missing/ambiguous:",sum(r[5] is None for r in all_found))
    assert (src/"index.md").read_bytes()==raw
    # Compare exact known physical positions of intentionally repeated references.
    line=next(l for l in raw.splitlines() if b"same REQ-042" in l)
    rowstart=raw.index(line)
    expected=[rowstart+m.start() for m in re.finditer(rb"REQ-042",line)]
    actual=[r[4][0] for r in all_found if r[1]=="REQ-042" and r[2]=="row" and r[4] and rowstart<=r[4][0]<rowstart+len(line)]
    assert actual==expected,(actual,expected)
    included=[r for r in all_found if r[6]=="part.md.inc"]
    assert [r[1] for r in included]==["^REQ-015","REQ-042"]
    assert included[0][4][0]==len(("Excluded ^REQ-199"+newline).encode())
    # Resolve selected reference ownership using identified scope forest.
    identified={id(scope(node)):c["token"][1:] for node,rec,c in semantic if c["kind"]=="definition"}
    ownership=[]
    for node,record,c in semantic:
        if c["kind"]=="reference":
            owner=next((identified[id(p)] for p in ancestors(node) if id(p) in identified),None)
            ownership.append((c["token"],owner))
    assert Counter(owner for _,owner in ownership)=={"REQ-001":4,"REQ-002":1,"REQ-010":1,"REQ-000":1,"REQ-012":2,"REQ-013":1,"REQ-014":1,"REQ-015":1},ownership
    print("innermost selected ownership PASS",Counter(owner for _,owner in ownership))
    print("source untouched PASS")
    # Simulate one pending edit on a disposable copy using the selected span.
    # This proves byte replacement only, not a complete allocation algorithm.
    pending=next(r for r in all_found if r[1]=="^REQ-000")
    a,b=pending[4]
    out=raw[:a]+b"^REQ-016"+raw[b:]
    assert out[:a]==raw[:a] and out[b:]==raw[b:] and out[a:b]==b"^REQ-016"
    assert out.count(b"^REQ-000")==raw.count(b"^REQ-000")-1
    print("selected pending span byte replacement PASS")


def placements(tree):
    """Selected placement eligibility; not detached-anchor/specialized precedence."""
    found=[]
    for node,record in metadata(tree):
        for c in record["candidates"]:
            if c["kind"]!="definition":continue
            value=record["content"]
            leading=not value[:c["start"]].strip()
            trailing=not value[c["end"]:].strip()
            owner=scope(node)
            if isinstance(owner,nodes.row):
                entry=next((x for x in ancestors(node) if isinstance(x,nodes.entry)),None)
                col=owner.children.index(entry)
                ok=isinstance(owner.parent,nodes.tbody) and ((col==0 and leading) or (col==len(owner.children)-1 and trailing))
            else:
                ok=(leading or trailing) and not (isinstance(node,nodes.paragraph) and value.strip()==c["token"])
            found.append((c["token"],owner,ok))
    counts=Counter(id(owner) for _,owner,ok in found if ok)
    return {token:("invalid-placement" if not ok else "duplicate-scope" if counts[id(owner)]>1 else "eligible") for token,owner,ok in found}

def negative_placement(root):
    src=root/"src";src.mkdir()
    (src/"conf.py").write_text(f"import sys\nsys.path.insert(0,{str(ROOT)!r})\nextensions=['myst_parser','observer']\nproject='negative'\n")
    (src/"index.md").write_text("""# Boundary controls

Embedded ^REQ-201 marker.

^REQ-202

^REQ-203 text ^REQ-204

| ^REQ-205 Header | Middle | End |
|---|---|---|
| ^REQ-206 Good | Text | End |
| First | ^REQ-207 Invalid | End |
| First | Text | Good ^REQ-208 |
| ^REQ-209 First | Text | Last ^REQ-210 |
""")
    run(root,True,"html","negative")
    tree=pickle.loads((root/"negative/doctrees/index.doctree").read_bytes())
    observed=placements(tree)
    expected={f"^REQ-{i}":status for i,status in enumerate([
        "invalid-placement","invalid-placement","duplicate-scope","duplicate-scope",
        "invalid-placement","eligible","invalid-placement","eligible","duplicate-scope","duplicate-scope"],201)}
    assert observed==expected,(observed,expected)
    print("selected placement negative controls PASS",observed)

if __name__=="__main__":
    print("versions",{p:version(p) for p in ["Sphinx","myst-parser","markdown-it-py","docutils","sphinx-design"]})
    lexical()
    for newline in ("\n","\r\n"):
        for unicode_text in (False,True):
            print("variant",repr(newline),"UTF-8" if unicode_text else "ASCII")
            with tempfile.TemporaryDirectory(prefix="tracey-wp1-") as directory:
                integration(Path(directory),newline,unicode_text)
    with tempfile.TemporaryDirectory(prefix="tracey-wp1-negative-") as directory:
        negative_placement(Path(directory))
