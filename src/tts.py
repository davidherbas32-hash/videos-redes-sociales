import subprocess
from pathlib import Path

import requests

VOICES_DIR = Path(__file__).resolve().parent.parent / "voices"
VOICE_NAME = "es_MX-ald-medium"
VOICE_BASE_URL = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_MX/ald/medium/{VOICE_NAME}"


def _descargar(url, destino):
    respuesta = requests.get(url, timeout=120)
    respuesta.raise_for_status()
    destino.write_bytes(respuesta.content)


def asegurar_voz():
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    modelo = VOICES_DIR / f"{VOICE_NAME}.onnx"
    config = VOICES_DIR / f"{VOICE_NAME}.onnx.json"
    if not modelo.exists():
        _descargar(f"{VOICE_BASE_URL}.onnx", modelo)
    if not config.exists():
        _descargar(f"{VOICE_BASE_URL}.onnx.json", config)
    return modelo


def generar_voz(texto, salida_wav):
    modelo = asegurar_voz()
    subprocess.run(
        ["piper", "-m", str(modelo), "-f", str(salida_wav)],
        input=texto.encode("utf-8"),
        check=True,
    )
    return Path(salida_wav)


if __name__ == "__main__":
    generar_voz("Esto es una prueba de la voz del micromercado.", "output/prueba_voz.wav")
