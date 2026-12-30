"""Explore native specialized scope ancestry using round-one observer."""
from __future__ import annotations
import os,pickle,re,subprocess,sys,tempfile
from pathlib import Path
from docutils import nodes
PREVIOUS=Path(__file__).resolve().parent.parent/"wp1"
SAMPLE="""# Fixture ^REQ-001

::::{dropdown} Parent ^REQ-201

:::{card} Child ^REQ-202

^REQ-203 Body REQ-042.

:::

Unidentified paragraph REQ-042.

::::

:::{admonition} Advice ^REQ-204

Text REQ-042.
:::

:::{figure} sample.svg

^REQ-205 Figure caption REQ-042.
:::

:::{glossary}

Term ^REQ-206
  Glossary description REQ-042.
:::

> ^REQ-207 Quotation REQ-042.
>
> Second paragraph REQ-042.

Footnote reference [^1].

[^1]: ^REQ-208 Footnote content REQ-042.

- List paragraph REQ-042.
- Another paragraph REQ-042.

^REQ-209
"""
def ancestors(node):
    while node is not None:
        yield node;node=node.parent
def position(raw,record,candidate):
    # A full logical inline line must be unique in the relevant invocation.
    # This is selected single-line mapping, not a general directive transform.
    if "\n" in record["content"]:return None
    lines=raw.splitlines(keepends=True)
    if record.get("directive"):
        _,mapping,outer_source=record["directive"][0]
        if outer_source!=record["source"]:return None
    else:mapping=record["map"]
    if not mapping:return None
    a,b=mapping
    if not 1<=a<b<=len(lines)+1:return None
    prefix=sum(map(len,lines[:a-1]));window=b"".join(lines[a-1:b-1])
    needle=record["content"].encode()
    matches=list(re.finditer(re.escape(needle),window))
    if len(matches)!=1:return None
    start=prefix+matches[0].start()+len(record["content"][:candidate["start"]].encode())
    end=start+len(candidate["token"].encode())
    return (start,end) if raw[start:end]==candidate["token"].encode() else None

def main():
  with tempfile.TemporaryDirectory() as d:
    root=Path(d);src=root/"src";src.mkdir()
    (src/"sample.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><text x="10" y="20">Example</text></svg>')
    (src/"index.md").write_text(SAMPLE)
    (src/"conf.py").write_text(f"import sys,os\nsys.path.insert(0,{str(PREVIOUS)!r})\nsys.path.insert(0,{str(Path(__file__).parent.resolve())!r})\nextensions=['myst_parser','sphinx_design',os.environ['SCOPE_PROBE']]\nproject='Fixture'\nmyst_enable_extensions=['colon_fence','deflist']\n")
    for variant in ("observer","scope_observer"):
      env=os.environ.copy();env["SCOPE_PROBE"]=variant
      p=subprocess.run([sys.executable,"-m","sphinx","-W","-b","html","-d",str(root/variant/"doctree"),str(src),str(root/variant/"html")],capture_output=True,text=True,env=env)
      assert p.returncode==0,p.stdout+p.stderr
    assert (root/"observer/html/index.html").read_bytes()==(root/"scope_observer/html/index.html").read_bytes()
    tree=pickle.loads((root/"scope_observer/doctree/index.doctree").read_bytes())
    print("Unattached",[(r["content"],r["map"]) for r in tree["trace_probe_unattached"]])
    assert not tree["trace_probe_unattached"]
    records=[]
    def select_scope(node,record,candidate):
      if isinstance(node,nodes.title):
        if isinstance(node.parent,nodes.section) and node.parent.parent is tree and node.parent is tree.children[0]:return tree
        return node.parent
      if isinstance(node,nodes.caption) and isinstance(node.parent,nodes.figure):return node.parent
      if isinstance(node,nodes.term) and isinstance(node.parent,nodes.definition_list_item):return node.parent
      if isinstance(node,nodes.rubric) and node.parent.get("design_component")=="dropdown":return node.parent
      if any(isinstance(n,nodes.Element) and n.get("design_component")=="card-title" for n in ancestors(node)):
        return next(n for n in ancestors(node) if isinstance(n,nodes.Element) and n.get("design_component")=="card")
      if isinstance(node,nodes.paragraph):
        if isinstance(node.parent,nodes.footnote):return node.parent
        if isinstance(node.parent,nodes.block_quote) and node.parent.children[0] is node:return node.parent
        if record["content"].strip()==candidate["token"]:
          pos=node.parent.children.index(node)
          if pos and isinstance(node.parent.children[pos-1],nodes.bullet_list):return node.parent.children[pos-1]
          raise AssertionError("unsupported detached marker")
      return node
    identified={}
    references=[]
    spans=[]
    raw=(src/"index.md").read_bytes()
    for node in tree.findall(nodes.Element):
      for r in node.get("probe",[]):
        for c in r["candidates"]:
          span=position(raw,r,c)
          assert span,(r,c)
          spans.append(span)
          if c["kind"]=="definition":
            owner=select_scope(node,r,c)

            assert id(owner) not in identified
            identified[id(owner)]=c["token"][1:]
            records.append((c["token"],owner.get("design_component",owner.tagname)))
          elif c["kind"]=="reference":references.append((node,c["token"]))
    expected={"^REQ-001":"document","^REQ-201":"dropdown","^REQ-202":"card","^REQ-203":"paragraph","^REQ-204":"admonition","^REQ-205":"figure","^REQ-206":"definition_list_item","^REQ-207":"block_quote","^REQ-208":"footnote","^REQ-209":"bullet_list"}
    assert dict(records)==expected,(records,expected)
    from collections import Counter
    ownership=Counter(next((identified[id(n)] for n in ancestors(node) if id(n) in identified),None) for node,_ in references)
    assert ownership=={"REQ-203":1,"REQ-201":1,"REQ-204":1,"REQ-205":1,"REQ-206":1,"REQ-207":2,"REQ-208":1,"REQ-209":2},ownership
    old=pickle.loads((root/"observer/doctree/index.doctree").read_bytes())
    olddefs={c["token"] for n in old.findall(nodes.Element) for r in n.get("probe",[]) for c in r["candidates"] if c["kind"]=="definition"}
    print("Round-one dropped definitions:",sorted(set(expected)-olddefs))
    print("Recovered native specialized scopes:",records)
    print("Ten innermost reference owners:",dict(ownership))
    assert position(b"same REQ-042\nsame REQ-042\n",{"content":"same REQ-042","map":(1,3),"directive":()}, {"token":"REQ-042","start":5}) is None
    assert len(set(spans))==len(spans)==20
    assert all(a[1]<=b[0] for a,b in zip(sorted(spans),sorted(spans)[1:]))
    print("Twenty unique physical spans; HTML parity and no unattached observations PASS")
if __name__=="__main__":main()
