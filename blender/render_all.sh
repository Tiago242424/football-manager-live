#!/bin/bash
# renders a broadcast (landscape) and a behind-the-goal (portrait) backdrop for every club
cd /home/claude/fm/blender
CL='VAZ:#1f5fbf:#f4f7ff SCO:#e8735a:#3a1410 RIN:#c8102e:#ffffff MDO:#e9b44c:#1b1b1b CVE:#1d8a4e:#ffffff ALA:#7b2cbf:#f2e9ff UPI:#0f3d2e:#e9c46a EDC:#f4f4f4:#14213d'
LV=${LEVEL:-2}; if [ $LV = 2 ]; then SUF=''; else SUF="-$LV"; fi
for view in ${VIEWS:-side goal}; do for c in $CL; do IFS=: read s a b <<< "$c"
  if [ $view = side ]; then R=1440x810; else R=810x1440; fi
  /tmp/bpyenv/bin/python -c "import sys; sys.argv=['x','--','/home/claude/fm/webapp/stadium/$s$SUF-$view','$view','$a','$b','$R','14','$LV']; exec(open('stadium.py').read())" > /tmp/render_$s_$view.log 2>&1
  echo "$s $view done $(date +%T)"; done; done
