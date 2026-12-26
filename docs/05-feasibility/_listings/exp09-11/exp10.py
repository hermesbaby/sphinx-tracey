"""EXP-10 partial feasibility, fixture-oriented extraction (not production grammar)."""
from __future__ import annotations
import base64, hashlib, re, tempfile, urllib.parse, xml.etree.ElementTree as ET, zlib
from html.parser import HTMLParser
from pathlib import Path

MAX_XML=256*1024 # intentionally small bound for negative fixtures, not a production threshold
REF=re.compile(r"(?<![A-Za-z0-9_.:\-^/\\])REQ-\d+(?![A-Za-z0-9_:\-]|\.[A-Za-z0-9])")
def refs(text): return REF.findall(text)

class TextHTML(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[];self.depth=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"):self.depth+=1
        elif tag in ("br","div","p"):self.parts.append(" ")
    def handle_endtag(self,tag):
        if tag in ("script","style") and self.depth:self.depth-=1
        elif tag in ("div","p"):self.parts.append(" ")
    def handle_data(self,data):
        if not self.depth:self.parts.append(data)
def html_text(value):
    p=TextHTML();p.feed(value);return "".join(p.parts)

def xml(raw):
    if len(raw)>MAX_XML: raise ValueError("XML limit")
    # UTF-8 only for this probe; do not allow external entity/DTD declarations.
    s=raw.decode("utf-8-sig")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)",s,re.I):raise ValueError("DTD/entity")
    return ET.fromstring(s)

def tag(node): return node.tag.split("}")[-1]
def inflate_page(value):
    b=base64.b64decode(value.strip(),validate=True)
    p=zlib.decompressobj(-15);out=p.decompress(b,MAX_XML+1)
    if len(out)>MAX_XML or p.unconsumed_tail or not p.eof or p.unused_data:raise ValueError("inflate limit/invalid")
    return xml(urllib.parse.unquote_to_bytes(out))

def model_labels(root):
    pages=[root] if tag(root)=="mxGraphModel" else list(root.findall("diagram"))
    if not pages:raise ValueError("missing pages/model")
    for n,page in enumerate(pages):
        model=page if tag(page)=="mxGraphModel" else page.find("mxGraphModel")
        if model is None:model=inflate_page(page.text or "")
        if tag(model)!="mxGraphModel":raise ValueError("not a model")
        pid=page.get("id",str(n))
        # standard mxCell plus object/UserObject wrapper label examples.
        for cell in model.findall(".//mxCell"):
            if cell.get("value"):yield (pid,cell.get("id"),html_text(cell.get("value")))
        for obj in model.iter():
            if tag(obj) in ("object","UserObject") and obj.get("label"):
                yield (pid,obj.get("id"),html_text(obj.get("label")))

def svg_labels(root):
    if root.get("content") is not None:
        # Draw.io editable SVG: authoritative embedded model, never visit SVG fallback.
        yield from model_labels(xml(root.get("content").encode()))
        return
    def walk(el,path):
        kind=tag(el)
        if kind in ("script","style","metadata","defs","title","desc","path"):return
        if kind=="switch":
            # Prefer formatted source over equivalent fallback SVG text in fixture.
            children=list(el);preferred=next((x for x in children if tag(x)=="foreignObject"),None)
            if preferred is not None:yield from walk(preferred,path+"/foreignObject");return
            # no guessing multiple unsupported alternatives
            if len(children)==1:yield from walk(children[0],path+"/0")
            return
        if kind in ("foreignObject","text"):
            # In SVG text/tspan, concatenation preserves split identifier.
            def parts(n):
                if tag(n) in ("script","style","metadata"):return ""
                out=n.text or ""
                for child in n:
                    out+=parts(child)+(child.tail or "")
                return out
            yield ("svg",el.get("id",path),parts(el));return
        for i,k in enumerate(el):yield from walk(k,path+"/"+str(i))
    yield from walk(root,"svg")

def parse_labels(path,root,active=()):
    if path.is_symlink():raise ValueError("symlink")
    path=path.resolve()
    if not path.is_relative_to(root.resolve()) or path in active:raise ValueError("escape/cycle")
    if path.suffix==".svg":return list(svg_labels(xml(path.read_bytes())))
    if path.suffix==".drawio":return list(model_labels(xml(path.read_bytes())))
    out=[]
    for i,line in enumerate(path.read_text().splitlines(),1):
        s=line.strip()
        if path.suffix==".puml":
            if s.startswith("'") or s.startswith("@"):continue
            if s.startswith("!include "):
                arg=s[9:].strip()
                if not re.fullmatch(r"[A-Za-z0-9_./-]+\.puml",arg):raise ValueError("unsafe include")
                out+=parse_labels(path.parent/arg,root,active+(path,));continue
            if s.startswith("!"):continue
            # Deliberately constrained grammar: component quoted label, arrow label,
            # single-line note. Unrecognized syntax is not claimed supported.
            m=re.fullmatch(r'component\s+"([^"]*)"\s+as\s+\w+',s)
            if not m:m=re.fullmatch(r"\w+\s+[-.]+>\s+\w+\s*:\s*(.+)",s)
            if not m:m=re.fullmatch(r"note\s+(?:left|right)\s+of\s+\w+\s*:\s*(.+)",s)
            if m:out.append((path.name,i,m[1]))
        elif path.suffix==".mmd":
            if s.startswith("%%") or s.startswith("click "):continue
            # limited flowchart labels: no general Mermaid grammar asserted
            for m in re.finditer(r'\w+\["([^"]*)"\]|--[>-]+\|([^|]+)\|',s):
                out.append((path.name,i,m[1] or m[2]))
        else:raise ValueError("unsupported")
    return out

def encode(page):
    p=zlib.compressobj(wbits=-15);v=urllib.parse.quote_from_bytes(page,safe="").encode()
    return base64.b64encode(p.compress(v)+p.flush()).decode()

def expect_error(name,func):
    try:func()
    except (ValueError,ET.ParseError,zlib.error):print(name+": rejected")
    else:raise AssertionError(name+" accepted")

def main(root):
    model=b'<mxGraphModel><root><mxCell id="REQ-900" value="REQ-001 &amp;lt;b&amp;gt;REQ-002&amp;lt;/b&amp;gt;"/><mxCell id="3" value="^REQ-003 REQ-004" style="REQ-999"/></root></mxGraphModel>'
    # model label strings contain HTML (after XML attribute decoding).
    model=model.replace(b'&amp;lt;',b'&lt;').replace(b'&amp;gt;',b'&gt;')
    uncompressed=b'<mxfile><diagram id="page1">'+model+b'</diagram></mxfile>'
    compressed=('<mxfile><diagram id="page1">'+encode(model)+'</diagram></mxfile>').encode()
    (root/"plain.drawio").write_bytes(uncompressed);(root/"compressed.drawio").write_bytes(compressed)
    e=ET.Element("svg",{"content":compressed.decode()});ET.SubElement(e,"text").text="REQ-001 REQ-999"
    (root/"editable.drawio.svg").write_bytes(ET.tostring(e))
    (root/"plain.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><defs><text>REQ-900</text></defs><text id="a">REQ-<tspan>001</tspan></text><switch><foreignObject id="b"><div xmlns="http://www.w3.org/1999/xhtml">REQ-002 <a href="REQ-998">label</a></div></foreignObject><text>REQ-002 REQ-999</text></switch><path id="REQ-903" d="M0 0"/><text>^REQ-003 REQ-004</text></svg>')
    (root/"part.puml").write_text('component "Part REQ-002" as REQ900\n')
    (root/"diagram.puml").write_text('@startuml\ncomponent "REQ-001" as REQ900\n!include part.puml\nREQ900 --> X : REQ-004\nnote right of X : ^REQ-003\n\' REQ-999\n@enduml\n')
    (root/"chart.mmd").write_text('flowchart LR\nREQ999["REQ-001"] -->|REQ-002| B["^REQ-003 REQ-004"]\n%% REQ-900\nclick B "https://example.org/REQ-901"\n')
    expected={"plain.drawio":["REQ-001","REQ-002","REQ-004"],"compressed.drawio":["REQ-001","REQ-002","REQ-004"],"editable.drawio.svg":["REQ-001","REQ-002","REQ-004"],"plain.svg":["REQ-001","REQ-002","REQ-004"],"diagram.puml":["REQ-001","REQ-002","REQ-004"],"chart.mmd":["REQ-001","REQ-002","REQ-004"]}
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}
    for name,want in expected.items():
        labels=parse_labels(root/name,root);got=[r for _,_,txt in labels for r in refs(txt)]
        assert got==want,(name,labels,got)
        print(name,got,"locators:",[(p,l) for p,l,_ in labels])
    assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}
    print("source hashes unchanged:",len(before))
    expect_error("DTD/external entity",lambda:xml(b'<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///etc/passwd">]><svg>&x;</svg>'))
    expect_error("bounded decompression",lambda:inflate_page(encode(b"<x>"+b"A"*(MAX_XML+1)+b"</x>")))
    (root/"cycle.puml").write_text("!include cycle.puml\n")
    expect_error("cyclic include",lambda:parse_labels(root/"cycle.puml",root))
    (root/"escape.puml").write_text("!include ../outside.puml\n")
    expect_error("external path",lambda:parse_labels(root/"escape.puml",root))
    (root/"url.puml").write_text("!include https://example.org/a.puml\n")
    expect_error("remote include",lambda:parse_labels(root/"url.puml",root))
    print("EXP-10 partial: constrained PlantUML/Mermaid patterns, XML/codec prototype; no rendering, full grammar, registry or allocator integration.")
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tracey-exp10-") as directory:main(Path(directory))
