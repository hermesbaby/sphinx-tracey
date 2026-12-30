"""EXP-09 feasibility: native structure parity and conservative CSV token edits."""
from __future__ import annotations
import csv, io, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from importlib.metadata import version

def run(root, builder, name, *args):
    cmd=[sys.executable,"-m","sphinx","-W","-b",builder,"-d",str(root/name/"doctrees"),*args,str(root/"src"),str(root/name/"out")]
    p=subprocess.run(cmd,capture_output=True,text=True)
    (root/(name+".log")).write_text(p.stdout+p.stderr)
    print(f"{name}: exit={p.returncode}")
    if p.returncode: print((p.stdout+p.stderr)[-3500:])
    return p.returncode

def csv_spans(raw):
    """Finite state scanner for RFC-style comma/quote/doubled quote records.
    Return physical content spans including quotes. No dialect autodetection."""
    rows=[]; row=[]; i=0; start=0; quoted=False
    while i<len(raw):
        b=raw[i]
        if i==start and b==34: quoted=True; i+=1; continue
        if quoted and b==34:
            if i+1<len(raw) and raw[i+1]==34: i+=2; continue
            quoted=False; i+=1; continue
        if not quoted and b in (44,10,13):
            row.append((start,i))
            if b!=44:
                rows.append(row); row=[]
                if b==13 and i+1<len(raw) and raw[i+1]==10: i+=1
            i+=1;start=i;continue
        i+=1
    if quoted: raise ValueError("unclosed quote")
    if row or start<len(raw): rows.append(row+[(start,len(raw))])
    return rows

def csv_rows(raw):
    return list(csv.reader(io.StringIO(raw.decode("utf-8"),newline=""),strict=True))

def edit_csv(raw):
    rows=csv_rows(raw); spans=csv_spans(raw)
    assert len(rows)==len(spans)
    edits=[]
    for row_i,(row,span_row) in enumerate(zip(rows,spans)):
        assert len(row)==len(span_row)
        for cell,(a,b) in zip(row,span_row):
            # Cross-check physical scanner against stdlib parser for each cell.
            if a==b: assert cell==""; continue
            assert csv_rows(raw[a:b])==[[cell]]
            if cell.startswith("^REQ-000"):
                offset=a+(raw[a:a+1]==b'"')
                assert raw[offset:offset+8]==b"^REQ-000"
                edits.append((offset,offset+8,f"^REQ-{len(edits)+1:03}".encode()))
    out=raw
    for a,b,v in reversed(edits): out=out[:a]+v+out[b:]
    expected=[list(r) for r in rows]
    n=0
    for row in expected:
        for i,cell in enumerate(row):
            if cell.startswith("^REQ-000"):
                n+=1;row[i]=f"^REQ-{n:03}"+cell[8:]
    assert csv_rows(out)==expected
    # Compare every untouched physical byte, including quoting, CRLF and UTF-8.
    chunks=[];cursor=0
    for a,b,v in edits: chunks.append(raw[cursor:a]);chunks.append(v);cursor=b
    chunks.append(raw[cursor:]);assert b"".join(chunks)==out
    assert len(raw)==len(out)
    assert not edit_csv_noop(out)
    return edits,out

def edit_csv_noop(raw): return any(c.startswith("^REQ-000") for row in csv_rows(raw) for c in row)

def main(root):
    from docutils import nodes
    import pickle
    src=root/"src";src.mkdir(parents=True,exist_ok=True)
    (src/"conf.py").write_text('extensions = ["myst_parser", "sphinx_design"]\nproject="Tracey feasibility"\nmyst_enable_extensions=["colon_fence","deflist"]\nmaster_doc="index"\nlatex_documents=[("index","tracey.tex","Tracey feasibility","Tracey","manual")]\n')
    (src/"cells.csv").write_bytes(b'ID,Description,Verifies\r\n"^REQ-001","Alpha, beta",REQ-042\r\n')
    (src/"included.rst.inc").write_text("Included paragraph ^REQ-010\n")
    (src/"index.md").write_text("""# Feasibility

## Pipe

| ID | Description | Verifies |
|---|---|---|
| ^REQ-001 | Alpha, beta | REQ-042 |

## List table (backticks)

```{list-table} List table
:header-rows: 1

* - ID
  - Description
  - Verifies
* - ^REQ-001
  - Alpha, beta
  - REQ-042
```

## Table wrapper

:::{table} Wrapped

| ID | Description | Verifies |
|---|---|---|
| ^REQ-001 | Alpha, beta | REQ-042 |
:::

## CSV inline

:::{csv-table} Inline
:header: ID, Description, Verifies

"^REQ-001","Alpha, beta",REQ-042
:::

## CSV external

:::{csv-table} External
:file: cells.csv
:header-rows: 1
:::

## Nested and multiline

::::{dropdown} Wrapper
:::{list-table} Nested
:header-rows: 1

* - ID
  - Description
  - Verifies
* - ^REQ-001
  - Alpha, beta

    Second paragraph.
  - REQ-042
:::
::::

:::{card} Card ^REQ-002
Body REQ-042.
:::

```{eval-rst}
.. list-table:: RST
   :header-rows: 1

   * - ID
     - Description
     - Verifies
   * - ^REQ-001
     - Alpha, beta
     - REQ-042

.. include:: included.rst.inc

.. glossary::

   Term ^REQ-003
   Alternative
      Definition REQ-042.
```
""")
    print("versions:", {n:version(n) for n in ("sphinx","myst-parser","docutils","sphinx-design","markdown-it-py")})
    good=(src/"index.md").read_text()
    bad=good.replace("```{eval-rst}",":::{eval-rst}").replace("      Definition REQ-042.\n```","      Definition REQ-042.\n:::")
    (src/"index.md").write_text(bad)
    assert run(root,"html","colon-eval-rst-negative")!=0
    assert "Unknown directive type: 'eval-rst'" in (root/"colon-eval-rst-negative.log").read_text()
    print("colon eval-rst: native unsupported")
    (src/"index.md").write_text(good)
    assert run(root,"html","html")==0
    tree=pickle.loads((root/"html/doctrees/index.doctree").read_bytes())
    ts=list(tree.findall(nodes.table))
    assert len(ts)==7, len(ts)
    table_data=[]
    for i,table in enumerate(ts):
        h=[e.astext() for e in table.findall(nodes.thead) for e in e.findall(nodes.entry)]
        body=[e.astext() for e in table.findall(nodes.tbody) for e in e.findall(nodes.entry)]
        assert h==["ID","Description","Verifies"],h
        assert body[0]=="^REQ-001" and body[-1]=="REQ-042",body
        assert body[1]==("Alpha, beta\n\nSecond paragraph." if i==5 else "Alpha, beta"),body
        row=list(table.findall(nodes.row))[-1]
        entry=list(row.findall(nodes.entry))[0]
        para=list(entry.findall(nodes.paragraph))[0]
        table_data.append({"table":i,"table_line":table.line,"row_line":row.line,"entry_line":entry.line,"paragraph_line":para.line,"paragraph_source":Path(para.source).name if para.source else None})
    print("table parity/positions:",json.dumps(table_data))
    gl=list(tree.findall(nodes.definition_list_item)); assert any("Alternative" in x.astext() and "REQ-003" in x.astext() for x in gl)
    assert any("Included paragraph ^REQ-010" in x.astext() and x.source and Path(x.source).name=="included.rst.inc" for x in tree.findall(nodes.paragraph))
    assert any(isinstance(x,nodes.container) and "Card ^REQ-002" in x.astext() for x in tree.findall(nodes.container))
    print("glossary alternatives, included rst paragraph, nested card/dropdown: native doctree PASS")
    raw='ID,Description,Verifies\r\n"^REQ-000","Müller, \"\"quoted\"\"\r\ncontinued",REQ-042\r\n^REQ-000,plain,REQ-042\r\n'.encode()
    edits,out=edit_csv(raw); print("CSV exact pending byte spans:",edits,"unchanged length:",len(raw),"parsed rows:",csv_rows(out))
    try: csv_rows(b'ID,Description\n"unterminated')
    except csv.Error: print("malformed CSV: rejected")
    else: raise AssertionError("malformed accepted")
    code=run(root,"latex","latex")
    if not code:
        from shutil import which
        if which("latexmk"):
            p=subprocess.run(["latexmk","-pdf","-interaction=nonstopmode","-halt-on-error","tracey.tex"],cwd=root/"latex/out",capture_output=True,text=True)
            (root/"pdf.log").write_text(p.stdout+p.stderr)
            print("native PDF compile:",p.returncode)
            if p.returncode:
                print((p.stdout+p.stderr)[-1800:])
                if which("tectonic"):
                    try:
                        q=subprocess.run(["tectonic","-C","--keep-logs","tracey.tex"],cwd=root/"latex/out",capture_output=True,text=True,timeout=45)
                        print("tectonic cached fallback:",q.returncode)
                        if q.returncode: print((q.stdout+q.stderr)[-1000:])
                        else: print("native PDF bytes:",(root/"latex/out/tracey.pdf").stat().st_size)
                    except subprocess.TimeoutExpired: print("tectonic cached fallback: timeout")
                    if os.environ.get("TRACEY_TECTONIC_ONLINE")=="1":
                        try:
                            q=subprocess.run(["tectonic","--keep-logs","tracey.tex"],cwd=root/"latex/out",capture_output=True,text=True,timeout=60)
                            print("tectonic online fallback:",q.returncode)
                            if q.returncode: print((q.stdout+q.stderr)[-1000:])
                            else: print("native PDF bytes:",(root/"latex/out/tracey.pdf").stat().st_size)
                        except subprocess.TimeoutExpired: print("tectonic online fallback: timeout")
            else: print("native PDF bytes:",(root/"latex/out/tracey.pdf").stat().st_size)
        else: print("native PDF compile: unavailable latexmk")
    print("EXP-09 partial: no production recognizer; doctree locations are not exact token offsets; CSV scanner covers one dialect, not full support.")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tracey-exp09-") as directory: main(Path(directory))
