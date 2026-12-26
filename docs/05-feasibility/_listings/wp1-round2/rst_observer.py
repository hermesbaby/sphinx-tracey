"""Experimental native rST observer within MyST eval-rst, not a production adapter."""
from __future__ import annotations
from docutils import nodes
from docutils.parsers.rst.states import Inliner
from myst_parser.parsers import sphinx_ as myst
from myst_parser.mdit_to_docutils.base import make_document, token_line, MockRSTParser
from myst_parser.config.main import read_topmatter, merge_file_level, TopmatterReadError
from myst_parser.warnings_ import create_warning
import re
from pathlib import Path

# Period and colon may be terminal punctuation, deliberately only fixed REQ fixture.
PAT=re.compile(r"(?<![\w^\\/])(?:\^)?REQ-\d{3}(?![\w/_-]|[.:][\w])")

def aligned(text, output):
    """Align in native output order. Reject any non-reversible inline transformation."""
    cursor=0; allowed=[]
    for node in output:
        if isinstance(node,nodes.Text):
            spelling=str(node).replace("\x00","\\")
            if not text.startswith(spelling,cursor):return None
            allowed.append((cursor,cursor+len(spelling),node))
        else:
            spelling=node.rawsource
            # Explicit link may emit a second, generated target for an already consumed span.
            if isinstance(node,nodes.target) and not node.astext() and spelling in text[:cursor]:
                continue
            if not spelling or not text.startswith(spelling,cursor):return None
            if isinstance(node,(nodes.emphasis,nodes.strong)):
                delim=2 if isinstance(node,nodes.strong) else 1
                if spelling[delim:-delim]==node.astext():
                    allowed.append((cursor+delim,cursor+len(spelling)-delim,node))
        cursor+=len(spelling)
    if cursor!=len(text):return None
    return allowed

def physical(raw,text,line,candidate):
    """Strict full-line match at the physical node line; no unbounded string search."""
    lines=raw.splitlines(keepends=True)
    before=text[:candidate.start()]; idx=line-1+before.count("\n")
    logical=text.split("\n")[before.count("\n")]
    if not 0<=idx<len(lines):return None
    hits=list(re.finditer(re.escape(logical.encode()),lines[idx]))
    if len(hits)!=1:return None
    col=len(before.rsplit("\n",1)[-1].encode())
    a=sum(map(len,lines[:idx]))+hits[0].start()+col
    b=a+len(candidate.group().encode())
    return (a,b) if raw[a:b]==candidate.group().encode() else None

class Renderer(myst.SphinxRenderer):
    def render_restructuredtext(self,token):
        # Mirror pinned MyST path, retaining MockRSTParser semantics.
        newdoc=make_document()
        newdoc["source"]=self.document["source"]
        newdoc.settings=self.document.settings
        newdoc.reporter=self.reporter
        pseudosource="\n"*token_line(token)+token.content
        inliner=Inliner()
        native=inliner.parse
        observed=[]
        def observe(text,lineno,memo,parent):
            output,messages=native(text,lineno,memo,parent)
            regions=aligned(text,output)
            if regions is None:
                observed.append((text,lineno,None,None))
            else:
                for a,b,node in regions:
                    for m in PAT.finditer(text,a,b):
                        # regex endpos can hide a suffix: enforce complete original token.
                        if m.end()==b and b<len(text) and text[b].isalnum():continue
                        observed.append((text,lineno,m,node))
            return output,messages
        # Instance-local wrapper avoids Inliner subclass init_customizations issue.
        inliner.parse=observe
        MockRSTParser(inliner=inliner).parse(pseudosource,newdoc)
        records=[]
        for text,lineno,m,node in observed:
            if node is None:
                records.append({"status":"unmapped-inline","text":text,"line":lineno})
                continue
            owner=node.parent
            while owner is not None and not isinstance(owner,(nodes.paragraph,nodes.title,nodes.term)):
                owner=owner.parent
            if owner is None:continue
            p=owner
            generated=False
            while p is not None:
                if isinstance(p,nodes.substitution_definition):generated=True
                p=p.parent
            if generated:continue
            path=Path(owner.source) if owner.source else None
            line=lineno if isinstance(owner,nodes.title) and path==Path(self.document["source"]) else owner.line
            span=physical(path.read_bytes(),text,line,m) if path and path.is_file() and line else None
            records.append(dict(token=m.group(),source=str(path),line=line,native_node_line=owner.line,span=span,kind=owner.tagname))
        self.document.setdefault("rst_probe",[]).extend(records)
        for node in newdoc:
            if node["names"]:self.document.note_explicit_target(node,node)
        self.current_node.extend(newdoc.children)

class Parser(myst.MystParser):
    def parse(self,inputstring,document):
        config=document.settings.env.myst_config
        try:topmatter=read_topmatter(inputstring)
        except TopmatterReadError:pass
        else:
            if topmatter:config=merge_file_level(config,topmatter,lambda wtype,msg:create_warning(document,msg,wtype,line=1,append_to=document))
        parser=myst.create_md_parser(config,Renderer)
        parser.options["document"]=document
        parser.render(inputstring)

def setup(app):
    app.add_source_parser(Parser,override=True)
    return {"version":"0","parallel_read_safe":False,"parallel_write_safe":False}
