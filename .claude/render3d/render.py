"""Genera las series PNG de una escena con Chrome y la copia local de Three.js."""
import argparse
import base64
import binascii
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

AQUI = Path(__file__).resolve().parent
SERIES = ("amarre", "giro-360")


def buscar_chrome(indicado):
    if indicado:
        encontrado = shutil.which(indicado) or indicado
        if Path(encontrado).is_file():
            return encontrado
        raise ValueError(f"No encontré Chrome en {indicado}")
    for comando in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if ruta := shutil.which(comando):
            return ruta
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(base):
            ruta = Path(os.environ[base]) / "Google/Chrome/Application/chrome.exe"
            if ruta.is_file():
                return str(ruta)
    mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if mac.is_file():
        return str(mac)
    raise ValueError("Indica la ruta a Chrome con --chrome.")


def publicar(temporal, salida):
    # El trabajo caro terminó. El bloqueo solo cubre el intercambio de carpetas.
    bloqueo = salida / ".publicando-render3d"
    try:
        bloqueo.mkdir()
    except FileExistsError:
        raise ValueError(f"Hay una publicación pendiente en {bloqueo}") from None
    anteriores, nuevas = [], []
    try:
        for nombre in SERIES:
            destino = salida / nombre
            if destino.is_symlink() or (destino.exists() and not destino.is_dir()):
                raise ValueError(f"La ruta de salida debe ser una carpeta local: {destino}")
            if destino.is_dir() and any(p.is_symlink() or not p.is_file() or
                    not re.fullmatch(r"[0-9]{3,}\.png", p.name) for p in destino.iterdir()):
                raise ValueError(f"Hay archivos distintos de los cuadros numerados en {destino}")
        for nombre in SERIES:
            destino = salida / nombre
            if destino.exists():
                destino.rename(temporal / ("anterior-" + nombre))
                anteriores.append(nombre)
            (temporal / nombre).rename(destino)
            nuevas.append(nombre)
    except BaseException:
        for nombre in reversed(nuevas):
            (salida / nombre).rename(temporal / nombre)
        for nombre in reversed(anteriores):
            (temporal / ("anterior-" + nombre)).rename(salida / nombre)
        raise
    finally:
        bloqueo.rmdir()


def renderizar(archivo, salida, chrome):
    contenido = archivo.read_bytes()
    datos = json.loads(contenido)
    if not isinstance(datos, dict) or not isinstance(datos.get("frames"), list) or not datos["frames"]:
        raise ValueError("Se necesita al menos un cuadro en frames.")
    tam = datos.get("size")
    giro = datos.get("spin")
    if type(tam) is not int or tam < 1 or not isinstance(giro, dict) or type(giro.get("n")) is not int or giro["n"] < 0:
        raise ValueError("Revisa size (entero positivo) y spin.n (entero desde cero).")
    cuenta = [len(datos["frames"]), giro["n"]]
    total = sum(cuenta)
    del datos
    salida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".render3d-", dir=salida) as trabajo, \
            tempfile.TemporaryDirectory(prefix="chrome-nudos-", ignore_cleanup_errors=True) as sesion:
        temp = Path(trabajo)
        for serie in SERIES:
            (temp / serie).mkdir()
        prefijo = "/" + secrets.token_urlsafe(24) + "/"
        terminado = threading.Event()
        fallas = []
        recibidos = 0
        ultimo = time.monotonic()
        recursos = {"render.html":"text/html; charset=utf-8", "cordon.js":"application/javascript",
                    "three.module.min.js":"application/javascript"}

        class Servicio(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def responder(self, codigo, cuerpo=b"", tipo="text/plain; charset=utf-8"):
                self.send_response(codigo)
                self.send_header("Content-Type", tipo)
                self.send_header("Content-Length", str(len(cuerpo)))
                self.end_headers()
                if cuerpo:
                    self.wfile.write(cuerpo)

            def do_GET(self):
                ruta = urlsplit(self.path).path
                if ruta == prefijo + "escena.json":
                    self.responder(200, contenido, "application/json")
                elif ruta.startswith(prefijo) and (nombre := ruta[len(prefijo):]) in recursos:
                    self.responder(200, (AQUI / nombre).read_bytes(), recursos[nombre])
                else:
                    self.responder(404)

            def do_POST(self):
                nonlocal recibidos, ultimo
                if not self.path.startswith(prefijo):
                    self.responder(404)
                    return
                ruta = self.path[len(prefijo):]
                try:
                    cuerpo = self.rfile.read(int(self.headers["Content-Length"]))
                    if ruta == "error":
                        raise ValueError(cuerpo.decode("utf-8", "replace"))
                    if ruta == "fin":
                        if recibidos != total:
                            raise ValueError(f"Llegaron {recibidos} de {total} cuadros.")
                        self.responder(204)
                        terminado.set()
                        return
                    serie = 0 if recibidos < cuenta[0] else 1
                    n = recibidos + 1 - (cuenta[0] if serie else 0)
                    if recibidos >= total or ruta != f"cuadro/{SERIES[serie]}/{n}":
                        raise ValueError(f"Cuadro inesperado: {ruta}")
                    prefijo_png = b"data:image/png;base64,"
                    if not cuerpo.startswith(prefijo_png):
                        raise ValueError("Chrome no produjo un PNG. Revisa size y la memoria disponible.")
                    png = base64.b64decode(cuerpo[len(prefijo_png):], validate=True)
                    if (not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) < 33 or
                            struct.unpack(">II", png[16:24]) != (tam, tam) or png[25] != 6):
                        raise ValueError(f"Dimensiones o canal alfa incorrectos en {ruta}")
                    (temp / SERIES[serie] / f"{n:03d}.png").write_bytes(png)
                    recibidos += 1
                    ultimo = time.monotonic()
                    if recibidos % 12 == 0 or recibidos == total:
                        print(f"{recibidos}/{total} cuadros", flush=True)
                    self.responder(204)
                except (ValueError, OSError, TypeError, binascii.Error) as e:
                    fallas.append(str(e))
                    terminado.set()
                    self.responder(400, str(e).encode("utf-8"))

        with ThreadingHTTPServer(("127.0.0.1", 0), Servicio) as servidor, \
                tempfile.TemporaryFile() as registro:
            hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
            hilo.start()
            url = f"http://127.0.0.1:{servidor.server_port}{prefijo}render.html?lote"
            args = [chrome, "--headless=new", "--no-first-run", "--no-default-browser-check",
                    "--disable-background-networking", "--disable-dev-shm-usage",
                    "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                    f"--user-data-dir={sesion}", url]
            proceso = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=registro,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                while not terminado.wait(0.25):
                    if proceso.poll() is not None or time.monotonic() - ultimo > 120:
                        registro.seek(0)
                        detalle = registro.read()[-3000:].decode("utf-8", "replace")
                        raise RuntimeError("Chrome se cerró o dejó de entregar cuadros.\n" + detalle)
                if fallas:
                    raise ValueError(fallas[0])
            finally:
                if proceso.poll() is None:
                    proceso.terminate()
                    try:
                        proceso.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proceso.kill()
                        proceso.wait()
                servidor.shutdown()
                hilo.join()
        publicar(temp, salida)
        print(f"Listos {cuenta[0]} de amarre y {cuenta[1]} de giro en {salida}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("escena", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--chrome", help="Ruta al ejecutable de Chrome o Chromium.")
    opciones = parser.parse_args()
    try:
        renderizar(opciones.escena, opciones.salida.resolve(), buscar_chrome(opciones.chrome))
    except (ValueError, OSError, RuntimeError) as error:
        sys.exit(f"Error: {error}")
