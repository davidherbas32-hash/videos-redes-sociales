import json
import os
import re

import requests

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")


def _plantilla(idea, negocio):
    producto = idea.get("producto")
    nombre_negocio = negocio["nombre"]

    if idea["tema"] in ("oferta_semana", "oferta_finde") and producto:
        guion = (
            f"¡Hola! En {nombre_negocio} tenemos {producto['producto']} en oferta: "
            f"antes {negocio['moneda']}{producto['precio_normal']}, ahora solo "
            f"{negocio['moneda']}{producto['precio_oferta']}. {producto['descripcion']}. "
            f"¡Te esperamos, {negocio['horario']}!"
        )
        caption = f"Oferta en {producto['producto']} 🔥 Solo en {nombre_negocio}."
    elif idea["tema"] == "producto_destacado" and producto:
        guion = (
            f"Hoy te mostramos {producto['producto']} en {nombre_negocio}. "
            f"{producto['descripcion']}. Por solo {negocio['moneda']}{producto['precio_oferta']}. "
            f"Ven y aprovecha."
        )
        caption = f"{producto['producto']} te está esperando en {nombre_negocio}."
    elif idea["tema"] == "tip_ahorro":
        guion = (
            f"Un consejo de {nombre_negocio} para ahorrar en casa: compra lo que necesitas "
            f"para la semana de una sola vez y revisa nuestras ofertas antes de salir a comprar."
        )
        caption = "Tip de ahorro para la familia 💡"
    elif idea["tema"] == "recordatorio":
        guion = (
            f"Recuerda que {nombre_negocio} te atiende {negocio['horario']}. "
            f"Te esperamos con todo lo que necesitas para tu casa."
        )
        caption = f"{nombre_negocio} siempre cerca de ti 🏠"
    else:
        guion = (
            f"Gracias por otra semana junto a {nombre_negocio}. "
            f"Seguimos trabajando para traerte los mejores precios."
        )
        caption = "Gracias por acompañarnos esta semana 🙏"

    return {"guion": guion, "caption": caption, "hashtags": ["#micromercado", "#ofertas", "#bolivia"]}


def _con_claude(idea, negocio, api_key):
    producto_txt = json.dumps(idea.get("producto"), ensure_ascii=False) if idea.get("producto") else "ninguno"
    prompt = (
        "Escribe el guion de un video corto (15-25 segundos hablados, 50-70 palabras) para redes "
        "sociales de un micromercado de barrio en Bolivia. "
        f"Negocio: {negocio['nombre']}. Tono: {negocio['tono']}. "
        f"Tema de hoy: {idea['tema_nombre']}. Producto/oferta relacionado: {producto_txt}. "
        "El guion debe sonar hablado y natural, sin emojis ni asteriscos, listo para locutarlo. "
        "Responde SOLO en JSON con las claves: guion, caption (texto corto para el pie del post, "
        "puede llevar emojis) y hashtags (lista de 4 a 6 hashtags en español sin espacios)."
    )

    response = requests.post(
        ANTHROPIC_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": ANTHROPIC_MODEL,
            "max_tokens": 400,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=30,
    )
    response.raise_for_status()
    texto = response.json()["content"][0]["text"]
    match = re.search(r"\{.*\}", texto, re.DOTALL)
    return json.loads(match.group(0))


def escribir_guion(idea, negocio):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        try:
            return _con_claude(idea, negocio, api_key)
        except Exception:
            pass
    return _plantilla(idea, negocio)


if __name__ == "__main__":
    import sys

    from idea_generator import generar_idea

    negocio = json.loads(open("config/negocio.json", encoding="utf-8").read())
    idea = generar_idea()
    resultado = escribir_guion(idea, negocio)
    json.dump(resultado, sys.stdout, ensure_ascii=False, indent=2)
