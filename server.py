from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os

app = Flask(__name__)

HTML = """
<h1>IA DE THOR</h1>
<p>Inteligência artificial especializada em SA-MP</p>
<input id="q" placeholder="Pergunte sobre SA-MP">
<button onclick="enviar()">Enviar</button>
<div id="resposta"></div>

<script>
async function enviar() {
 const q = document.getElementById("q").value;
 const r = await fetch("/perguntar", {
  method:"POST",
  headers:{"Content-Type":"application/json"},
  body:JSON.stringify({pergunta:q})
 });
 const d = await r.json();
 document.getElementById("resposta").innerText =
 d.resposta || d.erro;
}
</script>
"""

@app.route("/")
def inicio():
    return render_template_string(HTML)

@app.route("/perguntar", methods=["POST"])
def perguntar():
    pergunta = request.json.get("pergunta", "").strip()

    if not pergunta:
        return jsonify({"erro": "Digite uma pergunta."}), 400

    chave = os.environ.get("OPENAI_API_KEY")
    if not chave:
        return jsonify({"erro": "IA ainda não configurada."}), 503

    try:
        client = OpenAI(api_key=chave)
        resposta = client.responses.create(
            model="gpt-4.1-mini",
            instructions="Você é THOR AI, especialista em SA-MP, GTA San Andreas Multiplayer, scripts, mods e servidores. Responda em português.",
            input=pergunta
        )
        return jsonify({"resposta": resposta.output_text})
    except Exception:
        return jsonify({"erro": "Não foi possível responder agora."}), 500
