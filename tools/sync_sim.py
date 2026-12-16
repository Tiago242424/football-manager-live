# Copies engine/sim.js into both inline copies in index.html: the worker source (script#simsrc) and the one in the main module. Run after every engine edit.
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); h=open(R+'/index.html').read(); s=open(R+'/engine/sim.js').read()
m='<script id="simsrc" type="text/plain">'; a=h.index(m)+len(m); b=h.index('</script>',a); h=h[:a]+s+h[b:]
k=h.index('// Deterministic match simulation core', h.index('const SAFE_T')); o=h.index('\nconst Sim = {',k); oe=h.index('\n',o+1)
ns=s.index('\nconst Sim = {'); ne=s.index('\n',ns+1)
h=h[:k]+s[:ne]+h[oe:]; open(R+'/index.html','w').write(h); print('synced')
