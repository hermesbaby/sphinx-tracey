"""Experimental native-CSV byte map, restricted to UTF-8 CR/LF sources."""
from __future__ import annotations
import csv
from dataclasses import dataclass
from docutils.parsers.rst.directives.tables import CSVTable

@dataclass
class Field:
    text: str
    spans: list[tuple[int,int] | None]

def normalized(raw):
    text=raw.decode("utf-8",errors="strict")
    if any(c in text for c in "\v\f\x1c\x1d\x1e\x85\u2028\u2029\ufeff"):
        raise ValueError("unsupported physical normalization")
    chars=[]; spans=[]; i=0; pos=0
    while i<len(text):
        c=text[i]; b=len(c.encode())
        if c=="\r" and i+1<len(text) and text[i+1]=="\n":
            chars.append("\n");spans.append((pos,pos+2));pos+=2;i+=2
        else:
            chars.append("\n" if c=="\r" else c);spans.append((pos,pos+b));pos+=b;i+=1
    if chars and chars[-1]!="\n":
        chars.append("\n");spans.append(None)
    return "".join(chars), spans

def fields(raw, options):
    dialect=CSVTable.DocutilsDialect(options)
    text,mapping=normalized(raw)
    expected=list(csv.reader((line+"\n" for line in raw.decode().splitlines()),dialect=dialect))
    rows=[]; row=[]; values=[]; coords=[]; state="start"; i=0
    def add(c,span):
        values.append(c);coords.append(span)
    def finish():
        row.append(Field("".join(values),coords.copy()));values.clear();coords.clear()
    def join_span(a,b):
        x,y=mapping[a],mapping[b]
        return (x[0],y[1]) if x is not None and y is not None else None
    while i<len(text):
        c=text[i]
        if state=="start" and dialect.skipinitialspace and c==" ":
            i+=1;continue
        if state in ("start","unquoted","quoted") and dialect.escapechar and c==dialect.escapechar:
            if i+1>=len(text):raise ValueError("dangling escape")
            add(text[i+1],join_span(i,i+1));i+=2
            if state=="start":state="unquoted"
            continue
        if state=="quoted":
            if c==dialect.quotechar:
                if dialect.doublequote and i+1<len(text) and text[i+1]==c:
                    add(c,join_span(i,i+1));i+=2;continue
                state="after_quote"
            else:add(c,mapping[i])
            i+=1;continue
        if c==dialect.delimiter:
            finish();state="start";i+=1;continue
        if c=="\n":
            if state!="start" or row or values or (i>0 and text[i-1] not in "\n"):
                finish()
            rows.append(row);row=[];state="start";i+=1;continue
        if state=="after_quote":raise ValueError("unexpected data after quote")
        if state=="start" and c==dialect.quotechar:
            state="quoted";i+=1;continue
        state="unquoted";add(c,mapping[i]);i+=1
    if state=="quoted":raise ValueError("unclosed quote")
    if state!="start" or row or values:finish();rows.append(row)
    if [[f.text for f in r] for r in rows]!=expected:
        raise ValueError("native dialect parity failed")
    return rows

def exact_span(raw,field,start,end):
    coords=field.spans[start:end]
    if not coords or None in coords:return None
    if any(a[1]!=b[0] for a,b in zip(coords,coords[1:])):return None
    a,b=coords[0][0],coords[-1][1]
    return (a,b) if raw[a:b]==field.text[start:end].encode() else None

def main():
    variants=[
      ({},'ID,Description,Ref\n"^REQ-000","Müller, ""quoted""\ncontinuation",REQ-042\n^REQ-000,plain,REQ-042'),
      ({"delim":";","quote":"'"},"ID;Description;Ref\n'^REQ-000';'Müller; ''quoted''\ncontinuation';REQ-042\n^REQ-000;plain;REQ-042"),
      ({"delim":";","escape":"\\"},'ID;Description;Ref\n"^REQ-000";"Müller; \\"quoted\\"";REQ-042\n^REQ-000;plain;REQ-042'),
      ({"keepspace":None},'ID,Description,Ref\n^REQ-000, leading spaces,REQ-042\n^REQ-000,,REQ-042'),
      ({"delim":"\t"},'ID\tDescription\tRef\n"^REQ-000"\t"Müller\tquoted"\tREQ-042\n^REQ-000\tplain\tREQ-042'),
    ]
    total=0
    for opts,text in variants:
      for sep in ("\n","\r\n","\r"):
        raw=text.replace("\n",sep).encode()
        rows=fields(raw,opts)
        expected=[[f.text for f in r] for r in rows]
        edits=[]
        for row in rows[1:]:
            field=row[0]
            assert field.text=="^REQ-000"
            span=exact_span(raw,field,0,8);assert span
            edits.append(span)
        assert edits==[(m,m+8) for m in [raw.index(b"^REQ-000"),raw.rindex(b"^REQ-000")]]
        new=raw
        for seq,(a,b) in reversed(list(enumerate(edits,1))):
            new=new[:a]+f"^REQ-{seq:03}".encode()+new[b:]
        expected[1][0]="^REQ-001";expected[2][0]="^REQ-002"
        assert [[f.text for f in row] for row in fields(new,opts)]==expected
        assert all(raw[i]==new[i] for i in range(len(raw)) if not any(a<=i<b for a,b in edits))
        total+=len(edits)
    raw=b'ID,Text\n\\^REQ-000,escaped caret\n'
    f=fields(raw,{"escape":"\\"})[1][0]
    assert f.text=="^REQ-000" and exact_span(raw,f,0,8) is None
    print("CSV: 5 native dialect profiles x 3 newline variants, 30 verified exact edits; escaped synthesized caret refused")
    for raw,opts in [(b'ID,Text\n"^REQ-000,unterminated',{}),(b"ID,Text\n\xff,invalid",{}),(b"ID,Text\n\xef\xbb\xbf,unexpected BOM",{})]:
        try:fields(raw,opts)
        except (ValueError,csv.Error,UnicodeError):pass
        else:raise AssertionError(raw)
    print("CSV: malformed/invalid encoding/unsupported transformation rejected")

if __name__=="__main__":main()
