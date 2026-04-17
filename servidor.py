#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
servidor.py — Servidor Local para Transportes Verona
=====================================================
Inicia el servidor con:  python servidor.py
Luego abre en tu navegador:  http://localhost:8000
Desde otro dispositivo en la misma red WiFi:  http://<IP-DE-TU-PC>:8000

Para encontrar la IP de tu PC en Windows, ejecuta en cmd:  ipconfig
Busca "Dirección IPv4" bajo tu adaptador de red activo.
"""

import http.server
import json
import os
import sys
import socket
import threading

# ─── Configuración ───────────────────────────────────────────────
PORT = 8081
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.json")
SERVE_DIR = os.path.dirname(os.path.abspath(__file__))

# Estructura de base de datos vacía
EMPTY_DB = {
    "facturas": [],
    "gastos": [],
    "ingresos": [],
    "clientes": [],
    "vehiculos": [],
    "creditos": [],
    "security": {
        "workerPin": "0000",
        "adminPin": "1234"
    },
    "currentMonth": None,
    "currentYear": None,
    "updated_at": ""
}
# ─────────────────────────────────────────────────────────────────


def get_local_ip():
    """Obtiene la IP local de la máquina en la red."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def load_db():
    """Lee la base de datos del archivo JSON."""
    if not os.path.exists(DB_FILE):
        save_db(EMPTY_DB)
        return dict(EMPTY_DB)
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Asegurar que existan las claves básicas
        for key, val in EMPTY_DB.items():
            if key not in data:
                data[key] = val
        return data
    except Exception as e:
        print(f"[ERROR] No se pudo leer la base de datos: {e}")
        return dict(EMPTY_DB)


def save_db(data):
    """Guarda la base de datos en el archivo JSON."""
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[ERROR] No se pudo guardar la base de datos: {e}")
        return False


class FinanzasHandler(http.server.SimpleHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def log_message(self, format, *args):
        # Solo mostrar errores, no cada request (menos spam en consola)
        if args and len(args) > 1 and str(args[1]).startswith(("4", "5")):
            print(f"[{self.address_string()}] {format % args}")

    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def end_headers(self):
        # Forzar no-cache en TODOS los archivos para desarrollo
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_GET(self):
        # ── API: Leer base de datos ──────────────────────────────
        if self.path == "/api/data":
            data = load_db()
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(body)
            return

        # ── Archivos estáticos (HTML, CSS, JS, imágenes) ─────────
        super().do_GET()

    def do_POST(self):
        # ── API: Guardar base de datos ───────────────────────────
        if self.path == "/api/data":
            try:
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length)
                new_data = json.loads(raw.decode("utf-8"))

                # Eliminar campo supabase si existe (no se guarda)
                new_data.pop("supabase", None)

                ok = save_db(new_data)
                if ok:
                    self.send_response(200)
                    body = b'{"ok":true}'
                else:
                    self.send_response(500)
                    body = b'{"ok":false,"error":"Error al guardar"}'

                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(body)
            except Exception as e:
                print(f"[ERROR] POST /api/data: {e}")
                self.send_response(500)
                body = f'{{"ok":false,"error":"{str(e)}"}}'.encode()
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(body)
            return

        self.send_response(404)
        self.end_headers()


def run_server():
    local_ip = get_local_ip()

    # Crear DB si no existe
    if not os.path.exists(DB_FILE):
        save_db(EMPTY_DB)
        print(f"[INFO] Base de datos creada: {DB_FILE}")

    server = http.server.HTTPServer(("0.0.0.0", PORT), FinanzasHandler)

    print("=" * 60)
    print("  TRANSPORTES VERONA — Servidor Local Iniciado")
    print("=" * 60)
    print(f"  Base de datos: {DB_FILE}")
    print()
    print(f"  Acceso LOCAL  (esta PC):")
    print(f"    http://localhost:{PORT}")
    print()
    print(f"  Acceso por WiFi (otros dispositivos en la misma red):")
    print(f"    http://{local_ip}:{PORT}")
    print()
    print("  Presiona Ctrl+C para detener el servidor.")
    print("=" * 60)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Servidor detenido.")
        server.server_close()
        sys.exit(0)


if __name__ == "__main__":
    run_server()
