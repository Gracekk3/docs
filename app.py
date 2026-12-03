
import os
import unicodedata
from pathlib import Path

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

# 1. Firemní dokumentace

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTATION_PATH = BASE_DIR / "docs" / "podpora.md"

try:
    documentation = DOCUMENTATION_PATH.read_text(
        encoding="utf-8"
    )
except FileNotFoundError:
    documentation = ""


# Odstranění diakritiky pro vyhledávání

def normalize(text):
    return "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if not unicodedata.combining(c)
    )


# 2. Test serveru

@app.get("/")
def home():
    return "VDF Support Backend is running"


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "mode": "documentation",
        "documentation": bool(documentation.strip())
    })


# 3. Zákaznická podpora

@app.post("/chat")
def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Neplatná data."}), 400

    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Dotaz je prázdný."}), 400

    message = message.strip()

    if len(message) > 2000:
        return jsonify({"error": "Dotaz je příliš dlouhý."}), 400

    if not documentation.strip():
        return jsonify({
            "error": "Chybí firemní dokumentace."
        }), 500

    dotaz = normalize(message)

    temata = {
        "e104": "2. Chyba E104",
        "aktualizaci": "3. Hra se po aktualizaci nespustí",
        "nespusti": "1. Instalace a první spuštění",
        "instalace": "1. Instalace a první spuštění",
        "pada": "4. Hra padá během hraní",
        "fps": "5. Problémy s výkonem",
        "seka": "5. Problémy s výkonem",
        "vykon": "5. Problémy s výkonem",
        "prihlas": "6. Přihlášení do účtu",
        "heslo": "6. Přihlášení do účtu",
        "dlc": "8. DLC",
        "knihovn": "7. Zakoupená hra se nezobrazuje",
        "penize": "9. Vrácení platby",
        "refund": "9. Vrácení platby",
        "vraceni": "9. Vrácení platby"
    }

    reply = (
        "Dokumentace neobsahuje řešení tohoto problému. "
        "Uveďte prosím verzi hry, operační systém "
        "a přesné chybové hlášení. "
        "Problém bude potřeba předat pracovníkovi podpory."
    )

    for slovo, nadpis in temata.items():
        if slovo in dotaz:
            zacatek = documentation.find("## " + nadpis)

            if zacatek != -1:
                konec = documentation.find("\n---", zacatek)

                if konec == -1:
                    konec = len(documentation)

                reply = documentation[zacatek:konec].strip()
                reply = reply.replace("## ", "").replace("**", "")
                break

    return jsonify({"reply": reply})


# 4. Lokální spuštění

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))

    app.run(
        host="127.0.0.1",
        port=port,
        debug=False
    )
    
