import json
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idea_generator import generar_idea
from script_writer import escribir_guion
from tts import generar_voz
from video_builder import construir_video

RAIZ = Path(__file__).resolve().parent.parent
CONFIG_DIR = RAIZ / "config"
FOTOS_DIR = RAIZ / "assets" / "fotos"
MUSICA_DIR = RAIZ / "assets" / "musica"
OUTPUT_DIR = RAIZ / "output"


def _fotos_para(idea):
    producto = idea.get("producto") or {}
    nombre_foto = producto.get("foto")
    if nombre_foto and (FOTOS_DIR / nombre_foto).exists():
        return [FOTOS_DIR / nombre_foto]
    disponibles = sorted([*FOTOS_DIR.glob("*.jpg"), *FOTOS_DIR.glob("*.jpeg"), *FOTOS_DIR.glob("*.png")])
    return disponibles[:4]


def _musica():
    disponibles = sorted([*MUSICA_DIR.glob("*.mp3"), *MUSICA_DIR.glob("*.wav"), *MUSICA_DIR.glob("*.m4a")])
    return disponibles[0] if disponibles else None


def generar_video_del_dia(publicar=False):
    negocio = json.loads((CONFIG_DIR / "negocio.json").read_text(encoding="utf-8"))
    idea = generar_idea()
    resultado = escribir_guion(idea, negocio)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    nombre_base = f"{date.today().isoformat()}_{idea['tema']}"
    audio_wav = OUTPUT_DIR / f"{nombre_base}.wav"
    video_mp4 = OUTPUT_DIR / f"{nombre_base}.mp4"

    generar_voz(resultado["guion"], audio_wav)
    construir_video(
        fotos=_fotos_para(idea),
        audio_voz=audio_wav,
        guion=resultado["guion"],
        salida=video_mp4,
        musica=_musica(),
        titulo_placeholder=negocio["nombre"],
    )

    caption_completo = resultado["caption"] + "\n\n" + " ".join(resultado.get("hashtags", []))
    reporte = {"idea": idea, "guion": resultado, "video": str(video_mp4)}
    (OUTPUT_DIR / f"{nombre_base}.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")

    if publicar:
        _publicar_en_redes(video_mp4, caption_completo, resultado["caption"])

    return reporte


def _publicar_en_redes(video_mp4, caption_completo, titulo_corto):
    resultados = {}

    if os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        from publishers import youtube
        resultados["youtube"] = youtube.publicar(video_mp4, titulo_corto, caption_completo)

    if os.environ.get("META_ACCESS_TOKEN"):
        from publishers import hosting, meta
        url_publica = hosting.subir_video_a_release(video_mp4)
        resultados["meta"] = meta.publicar(url_publica, caption_completo)

    if os.environ.get("TIKTOK_ACCESS_TOKEN"):
        from publishers import tiktok
        resultados["tiktok"] = tiktok.publicar(video_mp4, titulo_corto)

    return resultados


if __name__ == "__main__":
    publicar = "--publicar" in sys.argv
    reporte = generar_video_del_dia(publicar=publicar)
    print(json.dumps(reporte, ensure_ascii=False, indent=2))
