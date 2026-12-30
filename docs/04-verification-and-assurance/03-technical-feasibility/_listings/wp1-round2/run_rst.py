"""Real Sphinx native/observed eval-rst parity, fixed REQ fixture only."""
import os, pickle, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).parent.resolve()
SAMPLE=r"""# Fixture

```{eval-rst}
Heading ^REQ-001
===================

^REQ-002 Müller REQ-042, *REQ-043* and `REQ-044 <https://example.org>`_.
Escaped \^REQ-099 and ``^REQ-090 REQ-091``.

.. note::

   ^REQ-003 Note REQ-045.

.. include:: part.rst.inc

.. list-table::
   :header-rows: 1

   * - ID
     - Body
   * - ^REQ-004
     - Reference REQ-046.

.. |generated| replace:: ^REQ-098


.. code-block:: text

   ^REQ-097 REQ-096
```
"""
def run(root,variant):
    env=os.environ.copy();env["RST_PROBE"]=str(int(variant))
    p=subprocess.run([sys.executable,"-m","sphinx","-W","-b","html","-d",str(root/f"d{variant}"),str(root/"src"),str(root/f"o{variant}")],env=env,capture_output=True,text=True)
    if p.returncode:raise AssertionError(p.stdout+p.stderr)
def main():
  for sep in ("\n","\r\n"):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d);src=root/"src";src.mkdir()
      (src/"conf.py").write_text(f"import sys,os\nsys.path.insert(0,{str(ROOT)!r})\nextensions=['myst_parser']\nif os.environ.get('RST_PROBE')=='1': extensions.append('rst_observer')\nproject='Fixture'\n")
      (src/"index.md").write_bytes(SAMPLE.replace("\n",sep).encode())
      (src/"part.rst.inc").write_bytes(("Included ^REQ-005"+sep).encode())
      run(root,0);run(root,1)
      assert (root/"o0/index.html").read_bytes()==(root/"o1/index.html").read_bytes()
      tree=pickle.loads((root/"d1/index.doctree").read_bytes())
      records=tree["rst_probe"]
      for r in records:print(r)
      tok=[r["token"] for r in records if "token" in r]
      assert set(tok)=={"^REQ-001","^REQ-002","REQ-042","REQ-043","^REQ-003","REQ-045","^REQ-005","^REQ-004","REQ-046"},tok
      mapped=[r for r in records if r.get("span")]
      assert len(mapped)==len(tok)==9
      for r in mapped:
        a,b=r["span"];raw=Path(r["source"]).read_bytes()
        assert raw[a:b]==r["token"].encode()
      print("HTML parity; mapped",len(mapped),"of",len(tok),"candidates",repr(sep))
if __name__=="__main__":main()
