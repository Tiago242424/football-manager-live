# ROOMS: feature images as shops (econ act "room"), replayed by engine/econ.js (tests/rooms_engine.mjs).
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
a = subprocess.run(["node", os.path.join(HERE, "rooms_engine.mjs")], capture_output=True, text=True); print(a.stdout.strip()); print(a.stderr.strip()[-400:])
sys.exit(a.returncode)
