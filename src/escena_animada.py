import math
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 1080, 1920
FPS = 30
FUENTE_TTF = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _fuente(tamanio):
    try:
        return ImageFont.truetype(FUENTE_TTF, tamanio)
    except OSError:
        return ImageFont.load_default()


def _ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _escala_entrada(t, duracion_entrada=0.6):
    if t >= duracion_entrada:
        return 1.0
    return max(0.0, _ease_out_back(t / duracion_entrada))


def _cuerpo_elipse(draw, cx, cy, rx, ry, color):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)


def _icono_cohete(draw, cx, cy, escala, color, color2):
    e = escala
    draw.polygon([(cx, cy - 220 * e), (cx - 60 * e, cy - 40 * e), (cx + 60 * e, cy - 40 * e)], fill=color)
    draw.rectangle([cx - 60 * e, cy - 40 * e, cx + 60 * e, cy + 140 * e], fill=color)
    draw.polygon([(cx - 60 * e, cy + 60 * e), (cx - 130 * e, cy + 160 * e), (cx - 60 * e, cy + 140 * e)], fill=color2)
    draw.polygon([(cx + 60 * e, cy + 60 * e), (cx + 130 * e, cy + 160 * e), (cx + 60 * e, cy + 140 * e)], fill=color2)
    _cuerpo_elipse(draw, cx, cy - 60 * e, 25 * e, 25 * e, color2)
    draw.polygon([(cx - 30 * e, cy + 140 * e), (cx + 30 * e, cy + 140 * e), (cx, cy + 210 * e)], fill=(255, 170, 60))


def _icono_robot(draw, cx, cy, escala, color, color2):
    e = escala
    draw.rounded_rectangle([cx - 90 * e, cy - 130 * e, cx + 90 * e, cy + 40 * e], radius=30 * e, fill=color)
    draw.rectangle([cx - 8 * e, cy - 180 * e, cx + 8 * e, cy - 130 * e], fill=color)
    _cuerpo_elipse(draw, cx, cy - 190 * e, 14 * e, 14 * e, color2)
    draw.rounded_rectangle([cx - 50 * e, cy - 90 * e, cx - 15 * e, cy - 55 * e], radius=6 * e, fill=color2)
    draw.rounded_rectangle([cx + 15 * e, cy - 90 * e, cx + 50 * e, cy - 55 * e], radius=6 * e, fill=color2)
    draw.rounded_rectangle([cx - 110 * e, cy + 60 * e, cx + 110 * e, cy + 190 * e], radius=25 * e, fill=color)


def _icono_cerebro(draw, cx, cy, escala, color, color2):
    e = escala
    for dx in (-45, 45):
        _cuerpo_elipse(draw, cx + dx * e, cy, 90 * e, 110 * e, color)
    _cuerpo_elipse(draw, cx, cy, 70 * e, 95 * e, color2)
    for dx, dy in [(-60, -40), (-20, -70), (30, -60), (60, 10), (-60, 40), (20, 60)]:
        _cuerpo_elipse(draw, cx + dx * e, cy + dy * e, 18 * e, 18 * e, color)


def _icono_bombilla(draw, cx, cy, escala, color, color2):
    e = escala
    _cuerpo_elipse(draw, cx, cy - 20 * e, 90 * e, 100 * e, color)
    draw.rectangle([cx - 30 * e, cy + 60 * e, cx + 30 * e, cy + 110 * e], fill=color2)
    draw.rectangle([cx - 30 * e, cy + 115 * e, cx + 30 * e, cy + 130 * e], fill=color2)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        x1, y1 = cx + 110 * e * math.cos(rad), cy - 20 * e + 110 * e * math.sin(rad)
        x2, y2 = cx + 150 * e * math.cos(rad), cy - 20 * e + 150 * e * math.sin(rad)
        draw.line([(x1, y1), (x2, y2)], fill=color, width=int(6 * e) or 1)


def _icono_lupa(draw, cx, cy, escala, color, color2):
    e = escala
    draw.ellipse([cx - 90 * e, cy - 130 * e, cx + 90 * e, cy + 50 * e], outline=color, width=int(24 * e) or 1)
    draw.line([(cx + 55 * e, cy + 15 * e), (cx + 140 * e, cy + 100 * e)], fill=color2, width=int(30 * e) or 1)


def _icono_chip(draw, cx, cy, escala, color, color2):
    e = escala
    draw.rounded_rectangle([cx - 90 * e, cy - 90 * e, cx + 90 * e, cy + 90 * e], radius=14 * e, fill=color)
    draw.rounded_rectangle([cx - 40 * e, cy - 40 * e, cx + 40 * e, cy + 40 * e], radius=8 * e, fill=color2)
    for dx in (-90, 90):
        for dy in (-50, 0, 50):
            draw.rectangle([cx + dx * e - 20 * e, cy + dy * e - 6 * e, cx + dx * e + 20 * e, cy + dy * e + 6 * e], fill=color)
    for dy in (-90, 90):
        for dx in (-50, 0, 50):
            draw.rectangle([cx + dx * e - 6 * e, cy + dy * e - 20 * e, cx + dx * e + 6 * e, cy + dy * e + 20 * e], fill=color)


def _icono_atomo(draw, cx, cy, escala, color, color2, t):
    e = escala
    _cuerpo_elipse(draw, cx, cy, 24 * e, 24 * e, color2)
    for i, (rx, ry, vel) in enumerate([(160, 60, 1.0), (160, 60, -1.3), (60, 160, 0.8)]):
        angulo = t * vel + i * 2
        giro = i * 60
        ex = math.cos(math.radians(giro)) * (rx * e * math.cos(angulo)) - math.sin(math.radians(giro)) * (ry * e * math.sin(angulo))
        ey = math.sin(math.radians(giro)) * (rx * e * math.cos(angulo)) + math.cos(math.radians(giro)) * (ry * e * math.sin(angulo))
        draw.ellipse([cx - rx * e, cy - ry * e, cx + rx * e, cy + ry * e], outline=color, width=int(5 * e) or 1)
        _cuerpo_elipse(draw, cx + ex, cy + ey, 14 * e, 14 * e, color)


def _icono_dinosaurio(draw, cx, cy, escala, color, color2):
    e = escala
    _cuerpo_elipse(draw, cx, cy, 130 * e, 90 * e, color)
    draw.polygon([(cx - 90 * e, cy - 40 * e), (cx - 220 * e, cy - 180 * e), (cx - 160 * e, cy - 190 * e), (cx - 60 * e, cy - 70 * e)], fill=color)
    _cuerpo_elipse(draw, cx - 220 * e, cy - 190 * e, 28 * e, 22 * e, color)
    draw.polygon([(cx + 100 * e, cy), (cx + 260 * e, cy + 60 * e), (cx + 230 * e, cy + 80 * e), (cx + 90 * e, cy + 40 * e)], fill=color)
    for dx in (-60, 20, 60):
        draw.rectangle([cx + dx * e - 14 * e, cy + 60 * e, cx + dx * e + 14 * e, cy + 150 * e], fill=color)
    _cuerpo_elipse(draw, cx - 220 * e, cy - 185 * e, 6 * e, 6 * e, color2)


def _icono_generico(draw, cx, cy, escala, color, color2):
    e = escala
    puntos = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        radio = 140 * e if i % 2 == 0 else 60 * e
        puntos.append((cx + radio * math.cos(ang), cy - radio * math.sin(ang)))
    draw.polygon(puntos, fill=color)
    fuente = _fuente(int(110 * e) or 1)
    draw.text((cx, cy), "?", font=fuente, fill=color2, anchor="mm")


ICONOS = {
    "cohete": (["espacio", "planeta", "estrella", "universo", "astronom", "galaxia", "luna", "marte"], _icono_cohete),
    "robot": (["intelig", "robot", " ia ", "algoritmo", "inteligencia_artificial"], _icono_robot),
    "cerebro": (["biolog", "cerebro", "cuerpo", "celula", "humano"], _icono_cerebro),
    "bombilla": (["invent", "historia"], _icono_bombilla),
    "lupa": (["curios"], _icono_lupa),
    "chip": (["futuro", "chip", "circuito", "robotica"], _icono_chip),
    "dinosaurio": (["dinosaurio", "dino", "jurasico", "cretacico", "paleontolog"], _icono_dinosaurio),
    "atomo": (["fisica", "atomo", "relatividad", "cuantic", "particula"], _icono_atomo),
}

PALETAS = {
    "cohete": ((20, 25, 60), (70, 40, 120), (240, 240, 255), (255, 170, 60)),
    "robot": ((15, 40, 50), (30, 110, 120), (210, 230, 230), (255, 200, 60)),
    "cerebro": ((50, 15, 40), (150, 40, 90), (255, 210, 225), (255, 255, 255)),
    "bombilla": ((40, 35, 10), (140, 110, 20), (255, 225, 90), (120, 90, 50)),
    "lupa": ((15, 35, 35), (30, 100, 95), (230, 255, 250), (255, 255, 255)),
    "chip": ((10, 20, 30), (25, 70, 90), (120, 220, 200), (20, 60, 70)),
    "dinosaurio": ((20, 45, 20), (50, 110, 45), (90, 150, 60), (255, 255, 255)),
    "atomo": ((10, 15, 40), (35, 50, 110), (120, 200, 255), (255, 255, 255)),
    "generico": ((20, 20, 40), (60, 60, 120), (255, 210, 90), (30, 30, 30)),
}


def elegir_icono(texto):
    texto = f" {texto.lower()} "
    for nombre, (palabras, funcion) in ICONOS.items():
        if any(p in texto for p in palabras):
            return nombre, funcion
    return "generico", _icono_generico


def _fondo_degradado(color_arriba, color_abajo):
    img = Image.new("RGB", (ANCHO, ALTO))
    for y in range(ALTO):
        proporcion = y / ALTO
        color = tuple(int(color_arriba[i] + (color_abajo[i] - color_arriba[i]) * proporcion) for i in range(3))
        img.paste(color, (0, y, ANCHO, y + 1))
    return img


def construir_escena(titulo, tema_texto, duracion, salida_mp4):
    nombre_icono, dibujar_icono = elegir_icono(tema_texto)
    color_arriba, color_abajo, color_icono, color_icono2 = PALETAS.get(nombre_icono, PALETAS["generico"])

    random.seed(nombre_icono)
    particulas = [
        {"x": random.uniform(0, ANCHO), "y": random.uniform(0, ALTO), "r": random.uniform(4, 10), "vel": random.uniform(10, 30)}
        for _ in range(14)
    ]

    frames = max(int(duracion * FPS), 1)
    fuente_titulo = _fuente(62)
    fondo_base = _fondo_degradado(color_arriba, color_abajo)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i in range(frames):
            t = i / FPS
            img = fondo_base.copy()
            draw = ImageDraw.Draw(img)

            for p in particulas:
                y = (p["y"] - t * p["vel"]) % ALTO
                draw.ellipse([p["x"] - p["r"], y - p["r"], p["x"] + p["r"], y + p["r"]], fill=(255, 255, 255, 60))

            escala = _escala_entrada(t) * (1 + 0.02 * math.sin(t * 2))
            cy = ALTO * 0.42 + math.sin(t * 1.5) * 10
            if nombre_icono == "cohete":
                dibujar_icono(draw, ANCHO / 2, cy, max(escala, 0.001), color_icono, color_icono2)
            elif nombre_icono == "generico":
                dibujar_icono(draw, ANCHO / 2, cy, max(escala, 0.001), color_icono, color_icono2)
            else:
                try:
                    dibujar_icono(draw, ANCHO / 2, cy, max(escala, 0.001), color_icono, color_icono2, t)
                except TypeError:
                    dibujar_icono(draw, ANCHO / 2, cy, max(escala, 0.001), color_icono, color_icono2)

            alpha_texto = min(1.0, t / 0.8)
            if alpha_texto > 0:
                capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
                draw_capa = ImageDraw.Draw(capa)
                lineas = titulo.split("\n")
                y_texto = 160
                for linea in lineas:
                    draw_capa.text((ANCHO / 2, y_texto), linea, font=fuente_titulo, fill=(255, 255, 255, int(255 * alpha_texto)), anchor="mm")
                    y_texto += 80
                img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")

            img.save(tmp / f"f_{i:05d}.png")

        subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(FPS), "-i", str(tmp / "f_%05d.png"),
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(salida_mp4)],
            check=True, capture_output=True,
        )

    return Path(salida_mp4)
