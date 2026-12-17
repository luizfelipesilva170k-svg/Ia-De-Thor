from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>THOR AI</title>
<style>
body{background:#080d09;color:white;font-family:Arial;margin:0}
header{background:#111b13;padding:20px;border-bottom:2px solid #36e65b}
h1,h2{color:#39ed61}
main{max-width:700px;margin:auto;padding:20px}
#chat{height:55vh;overflow:auto;background:#101810;padding:12px;border-radius:10px}
.msg{padding:12px;margin:10px 0;border-radius:8px;white-space:pre-wrap}
.user{background:#194426}
.bot{background:#263229}
.controls{display:flex;gap:8px;margin-top:12px}
input{flex:1;min-width:0;padding:14px;background:#111;color:white;border:1px solid #39ed61;border-radius:8px}
button{background:#39ed61;border:0;padding:12px;border-radius:8px;font-weight:bold}
</style>
</head>
<body>
<header>
<h1>THOR AI</h1>
<p>SAN ANDREAS MULTIPLAYER • ASSISTENTE SA-MP</p>
</header>
<main>
<h2>Central de inteligência</h2>
<div id="chat">
<div class="msg bot">Olá! Sou a THOR AI. Pergunte sobre SA-MP!</div>
</div>
<div class="controls">
<input id="q" placeholder="Digite sua pergunta...">
<button onclick="enviar()">ENVIAR</button>
</div>
</main>
<script>
async function enviar(){
 const campo=document.getElementById("q");
 const chat=document.getElementById("chat");
 const pergunta=campo.value.trim();
 if(!pergunta)return;
 campo.value="";
 const u=document.createElement("div");
 u.className="msg user";
 u.textContent=pergunta;
 chat.appendChild(u);
 const b=document.createElement("div");
 b.className="msg bot";
 b.textContent="THOR AI está pensando...";
 chat.appendChild(b);
 chat.scrollTop=chat.scrollHeight;
 try{
  const r=await fetch("/perguntar",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({pergunta})
  });
  const d=await r.json();
  b.textContent=d.resposta||d.erro||"Erro desconhecido.";
 }catch(e){
  b.textContent="Erro de conexão com o servidor.";
 }
 chat.scrollTop=chat.scrollHeight;
}
document.getElementById("q").addEventListener("keydown",e=>{
 if(e.key==="Enter")enviar();
});
</script>
</body>
</html>
"""

@app.route("/")
def inicio():
    return render_template_string(HTML)

@app.route("/perguntar", methods=["POST"])
def perguntar():
    dados = request.get_json(silent=True) or {}
    pergunta = dados.get("pergunta", "").strip()

    if not pergunta:
        return jsonify({"erro": "Digite uma pergunta."}), 400

    chave = os.environ.get("OPENAI_API_KEY")
    if not chave:
        return jsonify({"erro": "OPENAI_API_KEY não configurada no Render."}), 503

    try:
        client = OpenAI(api_key=chave)
        resposta = client.responses.create(
            model="gpt-4.1-mini",
            instructions="Você é THOR AI, especialista em SA-MP e GTA San Andreas Multiplayer. Ajude com scripts, mods, servidores e erros. Responda em português.",
            input=pergunta
        )
        return jsonify({"resposta": resposta.output_text})

    except Exception as e:
        app.logger.exception("Erro na API de IA")
        return jsonify({"erro": "Falha na IA: " + str(e)[:300]}), 500
