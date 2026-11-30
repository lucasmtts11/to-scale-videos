#!/bin/bash
cd /home/claude/ep
while ! grep -q "Successfully installed" pip.log; do sleep 10; if grep -qi "^ERROR" pip.log; then echo PIPFAIL >> tts.log; exit 1; fi; done
for s in hook erro peso calorias sal minutos hora dias semanas cta; do python3 tts.py $s >> tts.log 2>&1; done
echo TODOS_FIM >> tts.log
