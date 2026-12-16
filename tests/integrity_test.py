# Market integrity and economy safety: attack scenarios on engine/econ.js (tests/integrity_engine.mjs), then the same logs in the browser
# (tests/econ_parity_test.py on tests/data_integ, port 9311) to prove the client replay rejects exactly the same events.
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); port = sys.argv[1] if len(sys.argv) > 1 else "9311"
a = subprocess.run(["node", os.path.join(HERE, "integrity_engine.mjs")], capture_output=True, text=True); print(a.stdout.strip())
b = subprocess.run([sys.executable, os.path.join(HERE, "econ_parity_test.py"), port], capture_output=True, text=True, env=dict(os.environ, DATA="data_integ")); print(b.stdout.strip())
sys.exit(0 if a.returncode == 0 and "FAIL" not in b.stdout else 1)
