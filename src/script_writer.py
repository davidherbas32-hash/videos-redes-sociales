import json
import os
import re

import requests

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")


def _plantilla_ofertas(idea, canal):
    producto = idea.get("producto")
    nombre_negocio = canal["nombre"]

    if idea["tema"] in ("oferta_semana", "oferta_finde") and producto:
        guion = (
            f"¡Hola! En {nombre_negocio} tenemos {producto['producto']} en oferta: "
            f"antes {canal['moneda']}{producto['precio_normal']}, ahora solo "
            f"{canal['moneda']}{producto['precio_oferta']}. {producto['descripcion']}. "
            f"¡Te esperamos, {canal['horario']}!"
        )
        caption = f"Oferta en {producto['producto']} 🔥 Solo en {nombre_negocio}."
    elif idea["tema"] == "producto_destacado" and producto:
        guion = (
            f"Hoy te mostramos {producto['producto']} en {nombre_negocio}. "
            f"{producto['descripcion']}. Por solo {canal['moneda']}{producto['precio_oferta']}. "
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
            f"Recuerda que {nombre_negocio} te atiende {canal['horario']}. "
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


def _plantilla_datos(idea, canal):
    dato = idea.get("dato") or {}
    guion = f"{dato.get('titulo', '')}. {dato.get('dato', '')} Sígueme para más datos como este."
    caption = f"{dato.get('titulo', 'Dato curioso')} 🤯"
    hashtags = ["#datoscuriosos", "#ciencia", "#tecnologia", f"#{idea['tema']}"]
    return {"guion": guion, "caption": caption, "hashtags": hashtags}


def _plantilla(idea, canal):
    if idea["tipo"] == "ofertas":
        return _plantilla_ofertas(idea, canal)
    return _plantilla_datos(idea, canal)


def _prompt_ofertas(idea, canal):
    producto_txt = json.dumps(idea.get("producto"), ensure_ascii=False) if idea.get("producto") else "ninguno"
    return (
        "Escribe el guion de un video corto (15-25 segundos hablados, 50-70 palabras) para redes "
        "sociales de un micromercado de barrio en Bolivia. "
        f"Negocio: {canal['nombre']}. Tono: {canal['tono']}. "
        f"Tema de hoy: {idea['tema_nombre']}. Producto/oferta relacionado: {producto_txt}. "
        "El guion debe sonar hablado y natural, sin emojis ni asteriscos, listo para locutarlo."
    )


def _prompt_datos(idea, canal):
    dato = idea.get("dato") or {}
    return (
        "Escribe el guion de un short/reel viral de 15 a 25 segundos hablados (50 a 80 palabras) "
        "para un canal de datos curiosos de ciencia y tecnología en español. "
        f"Tono: {canal['tono']}. Categoría de hoy: {idea['tema_nombre']}. "
        f"Dato base (no lo copies literal, amplíalo y hazlo más interesante y verídico): "
        f"\"{dato.get('dato', '')}\". "
        "Empieza con un gancho fuerte en la primera frase (algo como una pregunta o una afirmación "
        "sorprendente) y termina invitando a seguir la cuenta para más datos. Sin emojis ni "
        "asteriscos, listo para locutarlo, y que todo lo que digas sea verídico."
    )


def _con_claude(idea, canal, api_key):
    prompt = _prompt_ofertas(idea, canal) if idea["tipo"] == "ofertas" else _prompt_datos(idea, canal)
    prompt += (
        " Responde SOLO en JSON con las claves: guion, caption (texto corto para el pie del post, "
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


def escribir_guion(idea, canal):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        try:
            return _con_claude(idea, canal, api_key)
        except Exception:
            pass
    return _plantilla(idea, canal)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    from idea_generator import generar_idea

    canal_nombre = sys.argv[1] if len(sys.argv) > 1 else "ciencia-tecnologia"
    canal_dir = Path(__file__).resolve().parent.parent / "canales" / canal_nombre
    canal = json.loads((canal_dir / "canal.json").read_text(encoding="utf-8"))
    idea = generar_idea(canal_dir)
    resultado = escribir_guion(idea, canal)
    json.dump(resultado, sys.stdout, ensure_ascii=False, indent=2)
