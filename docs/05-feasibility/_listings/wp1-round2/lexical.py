"""WP1 lexical/family experiment. Native observation, not production grammar."""
from __future__ import annotations
import re
from collections import Counter
from myst_parser.config.main import MdParserConfig
from myst_parser.parsers.mdit import create_md_parser
from markdown_it.renderer import RendererHTML
from markdown_it.rules_inline import text as text_rule
from markdown_it.rules_inline.emphasis import tokenize as emphasis_rule
# Unicode word chars are included in maximal candidate boundaries so an ASCII
# prefix next to a non-ASCII letter cannot become a shorter valid identity.
RUN=re.compile(r"[\w^.:/\\-]+",re.UNICODE)
ID=re.compile(r"[A-Za-z0-9]+(?:[-_.:][A-Za-z0-9]+)*\Z")
# Fixture-only masks; native observation handles actual Markdown link/code/math.
MASK=re.compile(r"!?\[\[.*?\]\]|\[\^[^\]\n]+\]|~~.*?~~|<([A-Za-z][\w-]*)\b[^>]*>.*?</\1>|(?:https?://|mailto:)[^\s]+",re.S)
def identity(value):
    if not ID.fullmatch(value):return None
    m=re.search(r"[0-9]+\Z",value)
    if not m:return ("singleton",value),None
    prefix=value[:m.start()].rstrip("-_.:")
    if not re.search(r"[A-Za-z]",prefix):return None # provisional OD-01 policy
    return ("numbered",tuple(re.split("[-_.:]",prefix))),int(m.group())

def scan(text,plain,known):
    families={identity(k)[0] for k in known if identity(k) and identity(k)[0][0]=="numbered"}
    mask={i for m in MASK.finditer(text) for i in range(*m.span())}
    records=[]
    for m in RUN.finditer(text):
        raw=m.group()
        if raw.startswith("\\^"):continue
        define=raw.startswith("^")
        value=raw[1:] if define else raw.rstrip(".:")
        end=m.start()+len(value)+int(define)
        if not value or not all(i in plain and i not in mask for i in range(m.start(),end)):continue
        info=identity(value)
        if define:kind="definition" if info else "malformed"
        elif info and (value in known or info[0] in families):kind="reference"
        else:continue
        records.append((kind,text[m.start():end],m.start(),end))
    return records

def install(md,known):
    active=None
    def track(rule):
        def wrapper(state,silent):
            a=state.pos;ok=rule(state,silent)
            if ok and not silent and active is not None and state.tokens is active[0] and not state.linkLevel:
                active[1].update(range(a,state.pos))
            return ok
        return wrapper
    md.inline.ruler.at("text",track(text_rule))
    md.inline.ruler.at("emphasis",track(emphasis_rule))
    def fallback(state,silent):
        if not silent and active is not None and state.tokens is active[0] and not state.linkLevel:active[1].add(state.pos)
        return False
    md.inline.ruler.push("tracey_observe_fallback",fallback)
    def inline(state):
        nonlocal active
        for t in state.tokens:
            if t.type!="inline":continue
            if t.children is None:t.children=[]
            active=(t.children,set())
            try:
                state.md.inline.parse(t.content,state.md,state.env,t.children)
                t.meta["probe_candidates"]=scan(t.content,active[1],known)
            finally:active=None
    md.core.ruler.at("inline",inline)

def sig(ts):
    return [(t.type,t.tag,t.nesting,t.content,t.map,t.attrs,sig(t.children or [])) for t in ts]

def main():
    known={"REQ-001","REQ-CAMERA-001","req-002","AUTH","REQCAMERA-003"}
    assert identity("REQ-001")==identity("REQ_001")==identity("REQ.001")==identity("REQ:001")==identity("REQ001")
    assert identity("REQ-CAMERA-001")[0]==identity("REQ_CAMERA.002")[0]
    assert identity("REQCAMERA-003")[0]!=identity("REQ-CAMERA-001")[0]
    assert identity("req-001")[0]!=identity("REQ-001")[0]
    assert identity("REQ-000")[1]==0 and identity("AUTH")[0]==("singleton","AUTH")
    cfg=MdParserConfig(enable_extensions={"dollarmath","strikethrough","substitution"})
    md=create_md_parser(cfg,RendererHTML);install(md,known)
    base=create_md_parser(cfg,RendererHTML)
    cases=[
        ("^REQ-001 ^REQ_001 ^REQ.001 ^REQ:001 ^REQ001",["d:^REQ-001","d:^REQ_001","d:^REQ.001","d:^REQ:001","d:^REQ001"]),
        ("^REQ-CAMERA-001 ^REQ_CAMERA.002 ^REQCAMERA-003 ^req-001",["d:^REQ-CAMERA-001","d:^REQ_CAMERA.002","d:^REQCAMERA-003","d:^req-001"]),
        ("^REQ ^AUTHENTICATION ^REQ-000 ^REQ:0",["d:^REQ","d:^AUTHENTICATION","d:^REQ-000","d:^REQ:0"]),
        ("^REQ- ^REQ. ^REQ: ^REQ_ ^REQ--001 ^REQ/001 ^123 ^^REQ-001",["m:^REQ-","m:^REQ.","m:^REQ:","m:^REQ_","m:^REQ--001","m:^REQ/001","m:^123","m:^^REQ-001"]),
        ("REQ-001. REQ-002: REQ_003 REQ004 req-000 AUTH.",["r:REQ-001","r:REQ-002","r:REQ_003","r:REQ004","r:req-000","r:AUTH"]),
        ("REQ-001abc REQ-001- REQ-001/2 OTHER-001 reqCAMERA-001 AUTH2",[]),
        ("éREQ-001 REQ-001é ^REQ-001é ^ÉREQ-001",["m:^REQ-001é","m:^ÉREQ-001"]),
        (r"\^REQ-001 `^REQ-001 REQ-001` $^REQ-001 REQ-001$ ~~^REQ-001 REQ-001~~",[]),
        ("[[example#^REQ-001]] ![[example#^REQ-001]] [^REQ-001]",[]),
        ("[REQ-001](https://example.org/REQ-001) ![REQ-001](image.png)",[]),
        ("<https://example.org/REQ-001> https://example.org/REQ-001 docs/REQ-001 ./REQ-001",[]),
        ("*REQ-001* **REQ-002**",["r:REQ-001","r:REQ-002"]),
        ("<span>REQ-001</span> <!-- REQ-001 --> {{REQ-001}}",[]),
    ]
    n=0
    for source,expected in cases:
        a=base.parse(source);b=md.parse(source)
        assert sig(a)==sig(b),source
        actual=[k[0]+":"+token for t in b for k,token,_,_ in t.meta.get("probe_candidates",[])]
        assert actual==expected,(source,actual,expected)
        n+=len(actual)
    print("Lexical:",len(cases),"fixture groups;",n,"expected candidates; native-token parity and family/slot checks PASS")
if __name__=="__main__":main()
