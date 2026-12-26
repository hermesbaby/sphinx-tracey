"""Reproduce the six stand-alone probes on the installed dependency stack."""
from importlib.metadata import version
from pathlib import Path
import subprocess,sys

def main():
    for m in ("Sphinx","myst-parser","docutils","markdown-it-py","mdit-py-plugins","sphinx-design"):
        print(m,version(m),flush=True)
    for script in ("lexical.py","pipe_map.py","csv_map.py","run_csv.py","run_rst.py","scopes.py"):
        print("===",script,"===",flush=True)
        subprocess.run([sys.executable,str(Path(__file__).parent/script)],check=True)
    print("ALL SIX PROBES PASS",flush=True)
if __name__=="__main__":main()
