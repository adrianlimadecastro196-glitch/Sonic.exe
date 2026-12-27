import os
import json
import random
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler

SKYNET_URL = os.environ.get("SKYNET_URL", "").rstrip("/")

def fallback_decision(state):
    phase = state.get("phase", "chase")
    tails_x = state.get("tails_x", 200)
    exe_x = state.get("exe_x", 50)
    distance = abs(tails_x - exe_x)

    if phase == "boss":
        actions = [
            ("teleporte_sombrio", "Skynet calculou sua rota e iniciou teleporte sombrio."),
            ("investida_fatal", "Skynet assumiu o controle total: investida inevitavel."),
            ("onda_corrompida", "Skynet detectou medo e disparou pulso de corrupcao.")
        ]
        action, alert = random.choice(actions)
        return {"action": action, "alert": alert, "source": "server_reserva"}

    if distance > 240:
        return {
            "action": "voo_veloz",
            "alert": "Skynet aumentou a velocidade de perseguicao.",
            "source": "server_reserva"
        }
    elif distance > 110:
        return {
            "action": "perseguir",
            "alert": "Skynet tomou a decisao de te perseguir.",
            "source": "server_reserva"
        }
    else:
        return {
            "action": "cercar",
            "alert": "Skynet fechou todas as saidas.",
            "source": "server_reserva"
        }

def ask_skynet(state):
    if not SKYNET_URL:
        return fallback_decision(state)

    endpoint = f"{SKYNET_URL}/decidir"
    payload = json.dumps(state).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            if "action" in data and "alert" in data:
                data["source"] = "skynet_online"
                return data
    except Exception:
        pass

    return fallback_decision(state)

class GameHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/skynet":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
            try:
                state = json.loads(body)
            except json.JSONDecodeError:
                state = {}

            decision = ask_skynet(state)
            response_bytes = json.dumps(decision).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(response_bytes)))
            self.end_headers()
            self.wfile.write(response_bytes)
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), GameHandler)
    print(f"Servidor rodando na porta {port}...")
    server.serve_forever()
