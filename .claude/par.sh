#!/bin/sh
# Uso: sh par.sh <nudo> <taus separados por coma> <salida.png> [archivo relativo a .claude/]
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --virtual-time-budget=30000 --dump-dom "http://127.0.0.1:8731/.claude/hoja.html?k=$1&t=$2&c=9&w=900&f=${4:-../nudos.html}" 2>/dev/null > "$TEMP/hoja-dom.html"
python - "$3" "$TEMP/hoja-dom.html" <<'PY'
import sys,re,base64
s=open(sys.argv[2],encoding='utf8').read()
m=re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)',s)
open('G:/Programacion/MisApps/Nudos/.claude/capturas/'+sys.argv[1],'wb').write(base64.b64decode(m.group(1)))
PY
