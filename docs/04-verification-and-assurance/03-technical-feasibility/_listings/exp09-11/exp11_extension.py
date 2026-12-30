"""Experimental native Sphinx dependency/placement collection, not Tracey."""
from pathlib import Path
import hashlib, json, re
from docutils import nodes
from exp10 import parse_labels, refs

def purge(app,env,docname):
    getattr(env,"tracey_probe",{}).pop(docname,None)

def merge(app,env,docnames,other):
    records=getattr(env,"tracey_probe",{})
    for name in docnames:
        if name in getattr(other,"tracey_probe",{}):records[name]=other.tracey_probe[name]
    env.tracey_probe=records

def collect(app,doctree):
    env=app.env; doc=env.docname; root=Path(str(app.srcdir)).resolve()
    records=getattr(env,"tracey_probe",{})
    entries=[]
    for i,figure in enumerate(doctree.findall(nodes.figure)):
        captions=list(figure.findall(nodes.caption));caption=captions[0].astext() if captions else ""
        own=re.search(r"\^(FIG-\d+)",caption)
        for img in figure.findall(nodes.image):
            uri=img["uri"]
            if not uri.endswith(".svg"):continue
            # Sphinx normalizes image URIs relative to srcdir before this event.
            path=(root/uri).resolve()
            if not path.is_relative_to(root):raise ValueError("outside root")
            env.note_dependency(path)
            entries.append({"asset":path.relative_to(root).as_posix(),"document":doc,"placement":i,"owner":own[1] if own else None})
    records[doc]=entries;env.tracey_probe=records

def assemble(app,env):
    # Master only, after parallel read/merge: parse each physical asset/version once.
    root=Path(str(app.srcdir)).resolve()
    placements=[e for doc in sorted(env.tracey_probe) for e in env.tracey_probe[doc]]
    previous=getattr(env,"tracey_probe_cache",{});cache={};parsed=0
    for asset in sorted({p["asset"] for p in placements}):
        path=root/asset;digest=hashlib.sha256(path.read_bytes()).hexdigest()
        key=(asset,digest)
        if key in previous:cache[key]=previous[key]
        else:
            labels=parse_labels(path,root)
            cache[key]=[[p,l,j,r] for p,l,label in labels for j,r in enumerate(refs(label))]
            parsed+=1
    env.tracey_probe_cache=cache
    by_asset={asset:(digest,occ) for (asset,digest),occ in cache.items()}
    env.tracey_probe_flat=[dict(p,digest=by_asset[p["asset"]][0],occurrences=by_asset[p["asset"]][1]) for p in placements]
    env.tracey_probe_parsed=parsed

def export(app,exc):
    if exc:return
    flat=app.env.tracey_probe_flat
    unique=sorted({(e["asset"],*occ) for e in flat for occ in e["occurrences"]})
    edges=sorted({(e["owner"],occ[-1]) for e in flat if e["owner"] for occ in e["occurrences"]})
    out={"physical_occurrences":unique,"placements":flat,"edges":edges}
    (Path(str(app.outdir))/"tracey-probe.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
    (Path(str(app.outdir))/"tracey-probe-metrics.json").write_text(json.dumps({"parsed_assets":app.env.tracey_probe_parsed}))

def setup(app):
    app.connect("env-purge-doc",purge)
    app.connect("env-merge-info",merge)
    app.connect("doctree-read",collect)
    app.connect("env-updated",assemble)
    app.connect("build-finished",export)
    return {"version":"0.1","parallel_read_safe":True,"parallel_write_safe":True}
