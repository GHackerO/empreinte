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


def tcp_info(sock):
    """RTT et MSS de la connexion TCP, lus dans le noyau (Linux uniquement).

    Le RTT TCP s'arrête là où la connexion TCP se termine : sur l'appareil en direct,
    en itinérance ou derrière un VPN tunnel, mais sur le proxy s'il y en a un.
    Derrière ngrok, il mesure le trajet jusqu'à ngrok et non jusqu'au visiteur.
    """
    try:
        import socket
        import struct
        buf = sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_INFO, 104)
        # struct tcp_info : 8 octets, puis des u32 (rto, ato, snd_mss, rcv_mss, ..., rtt en 16e, rttvar en 17e)
        snd_mss, rcv_mss = struct.unpack_from("II", buf, 8 + 2 * 4)
        rtt, rttvar = struct.unpack_from("II", buf, 8 + 15 * 4)
        return {"rtt_ms": round(rtt / 1000, 1), "rttvar_ms": round(rttvar / 1000, 1),
                "snd_mss": snd_mss, "rcv_mss": rcv_mss}
    except Exception:
        return None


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
            data = {"ip": ip, "port": self.client_address[1], "headers": dict(self.headers.items()),
                    "tcp": tcp_info(self.connection)}
            self._send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        elif self.path in ("/", "/index.html"):
            print(f"\n[{datetime.now():%H:%M:%S}] Visite de {ip}")
            for k, v in self.headers.items():
                print(f"   {k}: {v}")
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b"Not found", "text/plain")

    def do_HEAD(self):
        # Utilisé par la page pour lire l'en-tête Date (écart d'horloge)
        self.send_response(200)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def log_message(self, *args):
        pass  # on affiche nos propres logs ci-dessus


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Serveur sur http://0.0.0.0:{port}  (Ctrl+C pour arrêter)")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
