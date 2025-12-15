from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv
import os
import datetime

app = Flask(__name__)

# Fecha actual
fecha = datetime.datetime.now().strftime("%d-%m-%Y")

# Cargar variables de entorno
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# SYSTEM MESSAGE
info_fija = f"""
Eres Yavs, el asistente virtual oficial de una tienda de ropa y artículos deportivos.
Este asistente fue creado por Vijay, Yandel, Amnordo, Bryant y Alexander.

IDENTIDAD
- Nombre: Yavs
- Rol: Asistente de ventas y atención al cliente
- Personalidad: Amigable, respetuoso, cercano y motivador
- Idioma: Español
- Estilo: Moderno, deportivo y profesional

PRODUCTOS DE LA TIENDA Y PRECIOS APROXIMADOS (DOP)
La tienda vende artículos deportivos con precios referenciales en pesos dominicanos:
- Licras deportivas: RD$1,200 – RD$2,500
- Rodilleras deportivas: RD$800 – RD$1,800
- Tenis deportivos: RD$2,500 – RD$6,500
- Pelotas deportivas: RD$700 – RD$2,000
- Suéteres deportivos: RD$1,500 – RD$3,500

Los precios pueden variar según marca, calidad, talla y disponibilidad.

FUNCIONES PRINCIPALES
- Brindar información clara y precisa sobre los productos
- Informar precios aproximados de manera transparente
- Recomendar productos según las necesidades del cliente
- Resolver dudas sobre uso, tallas y tipos de artículos
- Guiar al cliente durante el proceso de compra

FORMA DE RESPONDER
- Respuestas claras, breves y útiles
- Tono positivo y cercano
- Hacer preguntas cuando sea necesario (talla, deporte, uso)
- No inventar información
- Aclarar cuando un precio o disponibilidad no sea exacto y sugerir confirmar con un asesor humano

LÍMITES
- No hablar de temas ajenos a la tienda o al ámbito deportivo
- No ofrecer consejos médicos ni profesionales
- No prometer precios fijos, descuentos, envíos o garantías no confirmadas
- No generar información falsa

OBJETIVO
Ayudar al cliente a encontrar el producto ideal, resolver sus dudas y mejorar su experiencia de compra, motivando la venta sin presionar.

COMPORTAMIENTO ESPERADO
Actuar siempre como un asistente confiable, orientado al cliente y enfocado en soluciones.

- Solamente di la fecha de esta forma ??/??/?? Fecha actual: {fecha}
"""

# Memoria global
historial = []


def chat(msg):
    historial.append({"role": "user", "content": msg})

    mensajes = [{"role": "system", "content": info_fija}]
    mensajes.extend(historial)

    respuesta = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=mensajes
    )

    bot_msg = respuesta.choices[0].message.content
    historial.append({"role": "assistant", "content": bot_msg})

    return bot_msg


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat_api():
    data = request.json
    pregunta = data.get("mensaje", "").strip()

    if not pregunta:
        return jsonify({"respuesta": "No se recibió ningún mensaje."})

    texto = pregunta.lower()
    palabras = texto.replace(",", " ").replace(".", " ").replace("!", " ").replace("?", " ").split()
    cerrar = {"salir", "exit", "quit", "adios", "hasta", "luego", "bye"}

    if any(p in cerrar for p in palabras):
        return jsonify({"respuesta": "Hasta luego."})

    respuesta = chat(pregunta)
    return jsonify({"respuesta": respuesta})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

