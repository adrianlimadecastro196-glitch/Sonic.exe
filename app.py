# ==============================================================================
# ADICIONE ESTA ROTA NO SEU app.py EXISTENTE DA SKYNET NO RENDER
# ==============================================================================
# Se o seu app.py usa Flask:
from flask import request, jsonify

@app.route("/decidir", methods=["POST"])
def decidir_sonic_exe():
    dados = request.get_json(silent=True) or {}
    fase = dados.get("phase", "chase")
    tails_x = dados.get("tails_x", 0)
    exe_x = dados.get("exe_x", 0)
    distancia = abs(tails_x - exe_x)

    # Aqui voce tambem pode chamar a propria logica/modelo da sua Skynet
    if fase == "boss":
        return jsonify({
            "action": "teleporte_sombrio",
            "alert": "Skynet assumiu o controle da arena e iniciou teleporte."
        })

    if distancia > 220:
        return jsonify({
            "action": "voo_veloz",
            "alert": "Skynet detectou distancia e acelerou o Sonic.exe."
        })

    return jsonify({
        "action": "perseguir",
        "alert": "Skynet tomou a decisao de te perseguir."
    })
