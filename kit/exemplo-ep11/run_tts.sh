#!/bin/bash
# Espera o pip TERMINAR (o processo), não só aparecer "ERROR" no log: o aviso
# "ERROR: pip's dependency resolver..." é inofensivo e derrubava o script antigo (ep10).
cd /home/claude/ep
while pgrep -f "pip install" > /dev/null; do sleep 10; done
grep -q "Successfully installed" pip.log || { echo PIPFAIL >> tts.log; exit 1; }
for s in hook erro conta acucar minutos horas dias semana virada cta; do python3 tts.py $s >> tts.log 2>&1; done
echo TODOS_FIM >> tts.log
