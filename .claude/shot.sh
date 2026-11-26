#!/bin/sh
# Hoja de contacto de un nudo. Uso: sh .claude/shot.sh <nudo> <salida.png> [d] [c]
# Necesita el servidor: python -m http.server 8731 --bind 127.0.0.1 (en la carpeta del proyecto).
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --virtual-time-budget=30000 --dump-dom "http://127.0.0.1:8731/.claude/hoja.html?k=$1&d=${3:-0.5}&c=${4:-4}&w=900" 2>/dev/null > "$TEMP/hoja-dom.html"
python - "$2" "$TEMP/hoja-dom.html" <<'PY'
import sys,re,base64
s=open(sys.argv[2],encoding='utf8').read()
print(re.search(r'<title>(.*?)</title>',s).group(1))
m=re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)',s)
open('G:/Programacion/MisApps/Nudos/.claude/capturas/'+sys.argv[1],'wb').write(base64.b64decode(m.group(1)))
PY
