"""Experimental propagation of native inline observations across temporary parents."""
from docutils import nodes
from myst_parser.parsers import sphinx_ as myst
from myst_parser.config.main import read_topmatter, merge_file_level, TopmatterReadError
from myst_parser.warnings_ import create_warning
from observer import Renderer as PreviousRenderer, install_observer

class Renderer(PreviousRenderer):
    def setup_render(self,*args,**kwargs):
        super().setup_render(*args,**kwargs)
        self.trace_observations=[]
        self.trace_context=[]
        self.trace_directives=[]
    def render_directive(self,token,name,arguments,**kwargs):
        self.trace_directives.append((name,token.map,self.document["source"]))
        try:return super().render_directive(token,name,arguments,**kwargs)
        finally:self.trace_directives.pop()
    def nested_render_text(self,text,lineno,inline=False,**kwargs):
        self.trace_context.append((text,lineno,inline))
        try:return super().nested_render_text(text,lineno,inline=inline,**kwargs)
        finally:self.trace_context.pop()
    def render_inline(self,token):
        parent=self.current_node
        start=len(parent.children)
        myst.SphinxRenderer.render_inline(self,token)
        candidates=token.meta.get("probe_candidates")
        if candidates and not self._generated_depth:
            self.trace_observations.append((parent,tuple(parent.children[start:]),dict(content=token.content,map=token.map,source=self.document["source"],context=self.trace_context[-1] if self.trace_context else None,directive=tuple(self.trace_directives),candidates=candidates)))
    def finalize_observations(self,document):
        survivors={id(n):n for n in document.findall()}
        lost=[]
        for original,children,record in self.trace_observations:
            if id(original) in survivors:owner=original
            else:
                parents={id(n.parent):n.parent for n in children if id(n) in survivors and n.parent is not None}
                owner=next(iter(parents.values())) if len(parents)==1 else None
            if owner is None:lost.append(record);continue
            owner.setdefault("probe",[]).append(record)
        document["trace_probe_unattached"]=lost

class Parser(myst.MystParser):
    def parse(self,inputstring,document):
        config=document.settings.env.myst_config
        try:topmatter=read_topmatter(inputstring)
        except TopmatterReadError:pass
        else:
            if topmatter:config=merge_file_level(config,topmatter,lambda wtype,msg:create_warning(document,msg,wtype,line=1,append_to=document))
        parser=myst.create_md_parser(config,Renderer)
        install_observer(parser);parser.options["document"]=document
        parser.render(inputstring)
        parser.renderer.finalize_observations(document)

def setup(app):
    app.add_source_parser(Parser,override=True)
    return {"version":"0","parallel_read_safe":False,"parallel_write_safe":False}
