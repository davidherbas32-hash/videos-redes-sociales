import os
import time

import requests

GRAPH_URL = "https://graph.facebook.com/v21.0"


def publicar(video_url, caption, ig_user_id=None, access_token=None):
    ig_user_id = ig_user_id or os.environ["META_IG_USER_ID"]
    access_token = access_token or os.environ["META_ACCESS_TOKEN"]

    creacion = requests.post(f"{GRAPH_URL}/{ig_user_id}/media", data={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": access_token,
    }, timeout=30)
    creacion.raise_for_status()
    creation_id = creacion.json()["id"]

    for _ in range(30):
        estado = requests.get(f"{GRAPH_URL}/{creation_id}", params={
            "fields": "status_code",
            "access_token": access_token,
        }, timeout=30).json()
        if estado.get("status_code") == "FINISHED":
            break
        if estado.get("status_code") == "ERROR":
            raise RuntimeError(f"Meta no pudo procesar el video: {estado}")
        time.sleep(10)
    else:
        raise TimeoutError("Meta tardó demasiado en procesar el video")

    publicacion = requests.post(f"{GRAPH_URL}/{ig_user_id}/media_publish", data={
        "creation_id": creation_id,
        "access_token": access_token,
    }, timeout=30)
    publicacion.raise_for_status()
    return publicacion.json()
