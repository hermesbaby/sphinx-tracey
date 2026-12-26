"""Cross-check physical CSV cell mapping against real MyST directive doctrees."""
from __future__ import annotations
import os,pickle,subprocess,sys,tempfile
from pathlib import Path
from docutils import nodes
from csv_map import fields,exact_span

def main():
  with tempfile.TemporaryDirectory() as d:
    root=Path(d);src=root/"src";src.mkdir()
    (src/"conf.py").write_text("extensions=['myst_parser']\nproject='CSV fixture'\n")
    data1=b'ID,Description,Ref\r\n"^REQ-000","M\xc3\xbcller, quoted",REQ-042\r\n^REQ-000,plain,REQ-042\r\n'
    data2=b"ID;Description;Ref\r\n'^REQ-000';'M\xc3\xbcller; quoted';REQ-042\r\n^REQ-000;plain;REQ-042\r\n"
    inline="ID,Description,Ref\n^REQ-000,Müller,REQ-042\n^REQ-000,plain,REQ-042\n"
    (src/"external.csv").write_bytes(data1);(src/"semicolon.csv").write_bytes(data2)
    doc=("# Fixture\n\n```{csv-table} External comma\n:file: external.csv\n:header-rows: 1\n```\n\n"
         "```{csv-table} External semicolon\n:file: semicolon.csv\n:delim: ;\n:quote: \"'\"\n:header-rows: 1\n```\n\n"
         "```{csv-table} Inline\n:header-rows: 1\n\n"+inline+"```\n")
    raw=doc.replace("\n","\r\n").encode();(src/"index.md").write_bytes(raw)
    p=subprocess.run([sys.executable,"-m","sphinx","-W","-b","html","-d",str(root/"doctree"),str(src),str(root/"html")],capture_output=True,text=True)
    assert p.returncode==0,p.stdout+p.stderr
    tree=pickle.loads((root/"doctree/index.doctree").read_bytes());tables=list(tree.findall(nodes.table))
    assert len(tables)==3
    inline_bytes=inline.replace("\n","\r\n").encode()
    origin=raw.index(inline_bytes);assert raw.count(inline_bytes)==1
    for table,(data,opts,offset) in zip(tables,[(data1,{},0),(data2,{"delim":";","quote":"'"},0),(inline_bytes,{},origin)]):
      mapped=fields(data,opts)
      native=[[entry.astext() for entry in row.children] for row in table.findall(nodes.row)]
      assert native==[[f.text for f in row] for row in mapped],(native,mapped)
      spans=[exact_span(data,row[0],0,8) for row in mapped[1:]]
      assert all(spans)
      physical=[(a+offset,b+offset) for a,b in spans]
      print(table.children[0].astext(),": native row/cell parity; pending physical ranges",physical)
    assert (src/"index.md").read_bytes()==raw
    print("Three actual directive variants, six pending physical byte spans PASS")
if __name__=="__main__":main()
