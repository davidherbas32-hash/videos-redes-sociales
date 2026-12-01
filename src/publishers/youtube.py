import os
from pathlib import Path

import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


def _access_token():
    respuesta = requests.post(TOKEN_URL, data={
        "client_id": os.environ["YOUTUBE_CLIENT_ID"],
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }, timeout=30)
    respuesta.raise_for_status()
    return respuesta.json()["access_token"]


def publicar(video_path, titulo, descripcion, privado=False):
    video_path = Path(video_path)
    token = _access_token()
    metadatos = {
        "snippet": {"title": titulo[:100], "description": descripcion, "categoryId": "22"},
        "status": {"privacyStatus": "private" if privado else "public", "selfDeclaredMadeForKids": False},
    }

    inicio = requests.post(
        f"{UPLOAD_URL}?uploadType=resumable&part=snippet,status",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(video_path.stat().st_size),
        },
        json=metadatos, timeout=30,
    )
    inicio.raise_for_status()
    url_subida = inicio.headers["Location"]

    with open(video_path, "rb") as f:
        subida = requests.put(url_subida, headers={"Content-Type": "video/mp4"}, data=f, timeout=600)
    subida.raise_for_status()
    return subida.json()
