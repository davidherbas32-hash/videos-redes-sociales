import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tts import generar_voz
from video_builder import construir_video_animado

RAIZ = Path(__file__).resolve().parent.parent


def generar(titulo, tema, guion, salida=None, musica=None):
    salida = Path(salida) if salida else RAIZ / "output" / "personalizados" / f"{tema.replace(' ', '_')}.mp4"
    salida.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = salida.with_suffix(".wav")

    generar_voz(guion, audio_wav)
    construir_video_animado(
        titulo=titulo,
        tema_texto=tema,
        audio_voz=audio_wav,
        guion=guion,
        salida=salida,
        musica=Path(musica) if musica else None,
    )
    return salida


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Genera un video animado a partir de un tema puntual.")
    parser.add_argument("--titulo", required=True, help="Título que aparece en pantalla")
    parser.add_argument("--tema", required=True, help="Palabra clave del tema (elige el icono animado)")
    parser.add_argument("--guion", required=True, help="Texto que se narra")
    parser.add_argument("--salida", default=None)
    parser.add_argument("--musica", default=None)
    args = parser.parse_args()

    ruta = generar(args.titulo, args.tema, args.guion, args.salida, args.musica)
    print(ruta)
