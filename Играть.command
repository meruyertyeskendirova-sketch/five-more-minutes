#!/bin/bash
# «Ещё пять минут»: двойной щелчок открывает игру в браузере.
# Скрипт раздаёт папку game только этому компьютеру, интернет не нужен.
cd "$(dirname "$0")/game" || { echo "Не нашлась папка game рядом с этим файлом."; read -r -p "Enter закроет окно. "; exit 1; }
clear
echo
echo "  ЕЩЁ ПЯТЬ МИНУТ"
echo
for PORT in 8765 8766 8767 8768 8769; do
  URL="http://localhost:$PORT/"
  if curl -s -m 2 "$URL" | grep -q "Ещё пять минут"; then echo "  Игра уже запущена, открываю её в браузере."; open "$URL"; exit 0; fi
  nc -z 127.0.0.1 "$PORT" 2>/dev/null || break   # порт свободен
done
PY=""
for p in /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  [ "$p" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1 && continue   # без инструментов Apple этот python3 только просит их установить
  [ -x "$p" ] && "$p" -c 1 2>/dev/null && { PY="$p"; break; }
done
echo "  Открываю игру в браузере: $URL"
echo "  Не закрывай это окно, пока играешь. Когда закончишь, просто закрой его."
echo
( for _ in 1 2 3 4 5 6 7 8 9 10; do sleep .3; curl -s -m 1 -o /dev/null "$URL" && break; done; open "$URL" ) &
if [ -n "$PY" ]; then
  exec "$PY" -c '
import http.server, mimetypes, sys
for e, t in {".js": "text/javascript", ".json": "application/json", ".webp": "image/webp", ".woff2": "font/woff2", ".glb": "model/gltf-binary", ".mp3": "audio/mpeg"}.items(): mimetypes.add_type(t, e)
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache"); super().end_headers()
    def log_message(self, *a): pass
try: http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
except KeyboardInterrupt: pass
except OSError as e: print("  Не получилось запустить игру:", e); input("  Enter закроет окно. ")
' "$PORT"
elif [ -x /usr/bin/ruby ]; then
  exec /usr/bin/ruby -run -e httpd . -p "$PORT" -b 127.0.0.1 2>/dev/null
fi
echo "  На этом компьютере нет Python. Поставь его с python.org и открой файл ещё раз."
read -r -p "  Enter закроет окно. "
