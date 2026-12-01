import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 1080, 1920
FPS = 30


def duracion_audio(ruta_audio):
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta_audio)],
        capture_output=True, text=True, check=True,
    )
    return float(salida.stdout.strip())


def _placeholder(texto, destino):
    img = Image.new("RGB", (ANCHO, ALTO), (30, 110, 70))
    draw = ImageDraw.Draw(img)
    try:
        fuente = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 70)
    except OSError:
        fuente = ImageFont.load_default()
    lineas = texto.split("\n")
    y = ALTO // 2 - 35 * len(lineas)
    for linea in lineas:
        ancho_linea = draw.textlength(linea, font=fuente)
        draw.text(((ANCHO - ancho_linea) / 2, y), linea, font=fuente, fill="white")
        y += 90
    img.save(destino)


def _segundos_a_srt_timestamp(segundos):
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    segs = segundos % 60
    milis = int(round((segs - int(segs)) * 1000))
    return f"{horas:02d}:{minutos:02d}:{int(segs):02d},{milis:03d}"


def generar_srt(guion, duracion_total, ruta_srt):
    oraciones = [o.strip() for o in re.split(r"(?<=[.!?])\s+", guion.strip()) if o.strip()]
    if not oraciones:
        oraciones = [guion.strip()]

    total_caracteres = sum(len(o) for o in oraciones)
    bloques = []
    inicio = 0.0
    for oracion in oraciones:
        proporcion = len(oracion) / total_caracteres if total_caracteres else 1 / len(oraciones)
        fin = inicio + duracion_total * proporcion
        bloques.append((inicio, fin, oracion))
        inicio = fin

    with open(ruta_srt, "w", encoding="utf-8") as f:
        for i, (ini, fin, texto) in enumerate(bloques, start=1):
            f.write(f"{i}\n{_segundos_a_srt_timestamp(ini)} --> {_segundos_a_srt_timestamp(fin)}\n{texto}\n\n")


def _clip_ken_burns(imagen, duracion, salida):
    frames = max(int(duracion * FPS), 1)
    vf = (
        f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase,"
        f"crop={ANCHO}:{ALTO},"
        f"zoompan=z='min(zoom+0.0012,1.15)':d={frames}:s={ANCHO}x{ALTO}:fps={FPS}"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loop", "1", "-i", str(imagen), "-t", str(duracion), "-vf", vf,
         "-an", str(salida)],
        check=True, capture_output=True,
    )


def construir_video(fotos, audio_voz, guion, salida, musica=None, titulo_placeholder="Tu Micromercado"):
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    duracion = duracion_audio(audio_voz)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        if not fotos:
            placeholder = tmp / "placeholder.jpg"
            _placeholder(titulo_placeholder, placeholder)
            fotos = [placeholder]

        duracion_por_foto = duracion / len(fotos)
        clips = []
        for i, foto in enumerate(fotos):
            clip = tmp / f"clip_{i}.mp4"
            _clip_ken_burns(foto, duracion_por_foto, clip)
            clips.append(clip)

        lista_concat = tmp / "lista.txt"
        lista_concat.write_text("".join(f"file '{c}'\n" for c in clips), encoding="utf-8")
        video_sin_audio = tmp / "video_mudo.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista_concat),
             "-c", "copy", str(video_sin_audio)],
            check=True, capture_output=True,
        )

        audio_final = tmp / "audio_final.m4a"
        if musica:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(audio_voz), "-i", str(musica),
                 "-filter_complex",
                 "[1:a]volume=0.15,aloop=loop=-1:size=2e9[musica];"
                 "[0:a][musica]amix=inputs=2:duration=first:dropout_transition=2[audio]",
                 "-map", "[audio]", "-c:a", "aac", str(audio_final)],
                check=True, capture_output=True,
            )
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(audio_voz), "-c:a", "aac", str(audio_final)],
                check=True, capture_output=True,
            )

        srt = tmp / "subtitulos.srt"
        generar_srt(guion, duracion, srt)

        estilo = "FontSize=16,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,Outline=2,Alignment=2,MarginV=160"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(video_sin_audio), "-i", str(audio_final),
             "-vf", f"subtitles={srt}:force_style='{estilo}'",
             "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-c:a", "aac", "-shortest", str(salida)],
            check=True, capture_output=True,
        )

    return salida
