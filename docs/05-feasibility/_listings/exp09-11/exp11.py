"""EXP-11: real Sphinx clean/incremental/parallel fixture and placement model."""
import json, os, pickle, subprocess, sys, tempfile, time
from pathlib import Path
from exp09 import run

def doc(owner,name):
    return f"# {owner}\n\n```{{figure}} assets/shared.svg\n:name: {name}\n\n^{owner} Figure\n```\n"

def main(root):
    src=root/"src";(src/"assets").mkdir(parents=True)
    (src/"conf.py").write_text('extensions=["myst_parser","exp11_extension"]\nproject="Tracey reuse probe"\nmaster_doc="index"\n')
    (src/"index.md").write_text("# Root\n\n{ref}`first` and {ref}`second`.\n\n```{toctree}\na\nb\n```\n")
    (src/"a.md").write_text(doc("FIG-001","first"))
    (src/"b.md").write_text(doc("FIG-002","second"))
    shared=src/"assets/shared.svg";unused=src/"assets/unused.svg"
    shared.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="50"><text id="a" x="0" y="20">REQ-001</text><text id="b" x="0" y="40">REQ-001</text></svg>')
    unused.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-999</text></svg>')
    def model(name):return json.loads((root/name/"out/tracey-probe.json").read_text())
    assert run(root,"html","incremental")==0
    initial=model("incremental");print("initial physical occurrences/placements/edges:",len(initial["physical_occurrences"]),len(initial["placements"]),initial["edges"])
    assert len(initial["physical_occurrences"])==2 and len(initial["placements"])==2
    def parsed(name):return json.loads((root/name/"out/tracey-probe-metrics.json").read_text())["parsed_assets"]
    assert parsed("incremental")==1
    print("master parsed unique asset once across two placements")
    assert run(root,"html","incremental")==0
    assert model("incremental")==initial and parsed("incremental")==0
    print("unchanged build: cached asset, zero extraction")
    assert initial["edges"]==[["FIG-001","REQ-001"],["FIG-002","REQ-001"]]
    html=(root/"incremental/out/index.html").read_text()
    assert "a.html#first" in html and "b.html#second" in html
    assert 'id="first"' in (root/"incremental/out/a.html").read_text()
    print("native HTML figure destinations: PASS")
    original=(src/"a.md").read_bytes(),(src/"b.md").read_bytes()
    time.sleep(1.05);shared.write_text(shared.read_text().replace("REQ-001","REQ-002"))
    assert run(root,"html","incremental")==0
    after=model("incremental")
    assert original==((src/"a.md").read_bytes(),(src/"b.md").read_bytes())
    assert after["edges"]==[["FIG-001","REQ-002"],["FIG-002","REQ-002"]]
    log=(root/"incremental.log").read_text()
    print("dependency-only edit:",next((x for x in log.splitlines() if "added" in x and "changed" in x),"see log"),after["edges"])
    assert run(root,"html","clean")==0
    assert run(root,"html","parallel","-j","2")==0
    assert model("clean")==after==model("parallel")
    assert parsed("clean")==parsed("parallel")==parsed("incremental")==1
    print("clean/incremental/parallel model equality: PASS")
    time.sleep(1.05)
    (src/"index.md").write_text("# Root\n\n{ref}`first`.\n\n```{toctree}\na\n```\n")
    (src/"b.md").unlink()
    assert run(root,"html","incremental")==0
    removed=model("incremental");assert removed["edges"]==[["FIG-001","REQ-002"]] and len(removed["placements"])==1
    assert run(root,"html","clean-removed","-j","2")==0
    assert removed==model("clean-removed")
    print("removed placement: PASS; old HTML remains:",(root/"incremental/out/b.html").exists())
    assert "REQ-999" not in json.dumps(removed)
    print("unused resource excluded; physical occurrence and placement separation: PASS")
    print("EXP-11 partial: master unique SVG extraction and content-hash cache demonstrated; native SVG figure dependencies only, not full transitive graph/CSV/diagram includes or PDF links.")
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tracey-exp11-") as directory:main(Path(directory))
