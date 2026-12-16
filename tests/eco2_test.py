# ECO2 economy balance (docs/research/economy-balance.md): sealed-bid wage windows, minimum fees, release clauses, levy, wage cap and the
# ECO2_T gate, on engine/econ.js (tests/eco2_engine.mjs). The 3-season stress run is tools/econ_stress.mjs (slow, run by hand).
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
a = subprocess.run(["node", os.path.join(HERE, "eco2_engine.mjs")], capture_output=True, text=True); print(a.stdout.strip()); print(a.stderr.strip()[-400:])
sys.exit(a.returncode)
