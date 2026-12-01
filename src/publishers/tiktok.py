import os
from pathlib import Path

import requests

API_URL = "https://open.tiktokapis.com/v2/post/publish/video/init/"


def publicar(video_path, titulo, access_token=None, privacy_level="SELF_ONLY"):
    video_path = Path(video_path)
    access_token = access_token or os.environ["TIKTOK_ACCESS_TOKEN"]
    tamanio = video_path.stat().st_size

    inicio = requests.post(API_URL, headers={
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }, json={
        "post_info": {
            "title": titulo[:150],
            "privacy_level": privacy_level,
            "disable_duet": False,
            "disable_comment": False,
            "disable_stitch": False,
        },
        "source_info": {
            "source": "FILE_UPLOAD",
            "video_size": tamanio,
            "chunk_size": tamanio,
            "total_chunk_count": 1,
        },
    }, timeout=30)
    inicio.raise_for_status()
    datos = inicio.json()["data"]

    with open(video_path, "rb") as f:
        contenido = f.read()
    subida = requests.put(datos["upload_url"], headers={
        "Content-Type": "video/mp4",
        "Content-Range": f"bytes 0-{tamanio - 1}/{tamanio}",
    }, data=contenido, timeout=600)
    subida.raise_for_status()

    return datos["publish_id"]
