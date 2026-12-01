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


def _fotos_para(idea, canal_dir):
    fotos_dir = canal_dir / "fotos"
    producto = idea.get("producto") or {}
    nombre_foto = producto.get("foto")
    if nombre_foto and (fotos_dir / nombre_foto).exists():
        return [fotos_dir / nombre_foto]
    disponibles = sorted([*fotos_dir.glob("*.jpg"), *fotos_dir.glob("*.jpeg"), *fotos_dir.glob("*.png")])
    return disponibles[:4]


def _musica(canal_dir):
    musica_dir = canal_dir / "musica"
    disponibles = sorted([*musica_dir.glob("*.mp3"), *musica_dir.glob("*.wav"), *musica_dir.glob("*.m4a")])
    return disponibles[0] if disponibles else None


def generar_video_del_dia(canal="ciencia-tecnologia", publicar=False):
    canal_dir = RAIZ / "canales" / canal
    output_dir = RAIZ / "output" / canal
    output_dir.mkdir(parents=True, exist_ok=True)

    canal_info = json.loads((canal_dir / "canal.json").read_text(encoding="utf-8"))
    idea = generar_idea(canal_dir)
    resultado = escribir_guion(idea, canal_info)

    nombre_base = f"{date.today().isoformat()}_{idea['tema']}"
    audio_wav = output_dir / f"{nombre_base}.wav"
    video_mp4 = output_dir / f"{nombre_base}.mp4"

    titulo_pantalla = idea.get("dato", {}).get("titulo") if idea.get("tipo") == "datos" else canal_info["nombre"]
    tema_texto = f"{idea.get('tema', '')} {idea.get('tema_nombre', '')}"

    generar_voz(resultado["guion"], audio_wav)
    construir_video(
        fotos=_fotos_para(idea, canal_dir),
        audio_voz=audio_wav,
        guion=resultado["guion"],
        salida=video_mp4,
        musica=_musica(canal_dir),
        titulo_placeholder=titulo_pantalla,
        tema_texto=tema_texto,
    )

    caption_completo = resultado["caption"] + "\n\n" + " ".join(resultado.get("hashtags", []))
    reporte = {"canal": canal, "idea": idea, "guion": resultado, "video": str(video_mp4)}
    (output_dir / f"{nombre_base}.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")

    if publicar:
        reporte["publicacion"] = _publicar_en_redes(video_mp4, caption_completo, resultado["caption"])

    return reporte


def _publicar_en_redes(video_mp4, caption_completo, titulo_corto):
    resultados = {}

    if os.environ.get("YOUTUBE_REFRESH_TOKEN"):
        from publishers import youtube
        resultados["youtube"] = youtube.publicar(video_mp4, titulo_corto, caption_completo)

    necesita_url_publica = os.environ.get("META_ACCESS_TOKEN")
    url_publica = None
    if necesita_url_publica:
        from publishers import hosting
        url_publica = hosting.subir_video_a_release(video_mp4)

    if os.environ.get("META_IG_USER_ID"):
        from publishers import meta
        resultados["instagram"] = meta.publicar_instagram(url_publica, caption_completo)

    if os.environ.get("META_PAGE_ID"):
        from publishers import meta
        resultados["facebook"] = meta.publicar_facebook_reel(url_publica, caption_completo)

    if os.environ.get("TIKTOK_ACCESS_TOKEN"):
        from publishers import tiktok
        resultados["tiktok"] = tiktok.publicar(video_mp4, titulo_corto)

    return resultados


if __name__ == "__main__":
    args = sys.argv[1:]
    publicar = "--publicar" in args
    canal = next((a.split("=", 1)[1] for a in args if a.startswith("--canal=")), "ciencia-tecnologia")
    reporte = generar_video_del_dia(canal=canal, publicar=publicar)
    print(json.dumps(reporte, ensure_ascii=False, indent=2))
