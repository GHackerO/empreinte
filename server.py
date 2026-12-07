#!/usr/bin/env python3
"""Mini serveur pour voir ce qu'un serveur reçoit d'un visiteur.

Usage : python3 server.py [port]     (port par défaut : 8000)
Puis ouvre http://<IP-de-ton-PC>:8000 depuis ton téléphone (même Wi-Fi),
ou http://localhost:8000 sur le PC. Chaque visite est aussi affichée dans le terminal.
Aucune dépendance : bibliothèque standard uniquement.
"""
import json
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        # Demande au navigateur d'envoyer les Client Hints détaillés (Chrome/Edge)
        self.send_header("Accept-CH", "Sec-CH-UA-Full-Version-List, Sec-CH-UA-Platform-Version, "
                         "Sec-CH-UA-Model, Sec-CH-UA-Arch, Sec-CH-UA-Bitness")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def client_ip(self):
        # Derrière un proxy (ngrok, Cloudflare…), l'IP réelle est dans X-Forwarded-For
        fwd = self.headers.get("X-Forwarded-For")
        return fwd.split(",")[0].strip() if fwd else self.client_address[0]

    def do_GET(self):
        ip = self.client_ip()
        if self.path.startswith("/headers"):
            data = {"ip": ip, "port": self.client_address[1], "headers": dict(self.headers.items())}
            self._send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        elif self.path in ("/", "/index.html"):
            print(f"\n[{datetime.now():%H:%M:%S}] Visite de {ip}")
            for k, v in self.headers.items():
                print(f"   {k}: {v}")
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b"Not found", "text/plain")

    def log_message(self, *args):
        pass  # on affiche nos propres logs ci-dessus


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Serveur sur http://0.0.0.0:{port}  (Ctrl+C pour arrêter)")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
