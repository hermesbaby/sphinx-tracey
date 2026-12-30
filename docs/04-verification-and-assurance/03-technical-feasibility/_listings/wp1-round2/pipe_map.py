"""Selected top-level Markdown pipe-row transformation map, checked with native parser."""
from __future__ import annotations
from markdown_it import MarkdownIt
from markdown_it.rules_block.table import escapedSplit
try:
    from markdown_it.common.utils import mdTrim
except ImportError:
    # markdown-it-py 3.0 native table implementation uses str.strip.
    mdTrim = str.strip
from csv_map import Field,exact_span
import re

def trim(field):
    value=mdTrim(field.text)
    if not value:return Field("",[])
    start=field.text.index(value)
    return Field(value,field.spans[start:start+len(value)])

def cells(raw,offset):
    text=raw.decode().rstrip("\r\n")
    chars=[];spans=[];out=[];pos=offset
    for c in text:
        width=len(c.encode())
        if c=="|":
            if chars and chars[-1]=="\\":
                chars[-1]="|";spans[-1]=(spans[-1][0],pos+width)
            else:
                out.append(Field("".join(chars),spans));chars=[];spans=[]
        else:
            chars.append(c);spans.append((pos,pos+width))
        pos+=width
    out.append(Field("".join(chars),spans))
    # This mapper is only for whole top-level lines, not nested block prefixes.
    if out and not mdTrim(out[0].text):out.pop(0)
    if out and not mdTrim(out[-1].text):out.pop()
    result=[trim(f) for f in out]
    native=escapedSplit(mdTrim(text))
    if native and not native[0]:native.pop(0)
    if native and not native[-1]:native.pop()
    if [f.text for f in result]!=[mdTrim(x) for x in native]:
        raise ValueError("native split mismatch")
    return result

def main():
    source="""| ID | Text | Ref |
|---|---|---|
| ^REQ-000 | Müller \\| escaped | REQ-042 |
| ^REQ-000 || REQ-042 |
| ^REQ-000 | duplicate REQ-042 | duplicate REQ-042 |
| ^REQ-000 | shorter |
| ^REQ-000 | extra | REQ-042 | REQ-999 |
"""
    for sep in ("\n","\r\n"):
        raw=source.replace("\n",sep).encode();lines=raw.splitlines(keepends=True)
        ts=MarkdownIt("commonmark").enable("table").parse(source)
        in_body=False;row=None;actual=[]
        for t in ts:
            if t.type=="tbody_open":in_body=True
            if t.type=="tbody_close":in_body=False
            if in_body and t.type=="tr_open":
                idx=t.map[0];row=cells(lines[idx],sum(map(len,lines[:idx])));col=0
            elif in_body and t.type=="inline":
                f=row[col] if col<len(row) else Field("",[])
                assert f.text==t.content,(f.text,t.content)
                for m in re.finditer(r"\^?REQ-\d{3}",f.text):
                    span=exact_span(raw,f,m.start(),m.end());assert span
                    actual.append((m.group(),span))
                col+=1
        assert len(actual)==10,actual
        assert not any(token=="REQ-999" for token,_ in actual)
        assert len(set(span for _,span in actual))==len(actual)
        print("Pipe mapping:",repr(sep),len(actual),"exact spans; escaped delimiters, empty/padded cells, repeated text, discarded extra cell PASS")
if __name__=="__main__":main()
