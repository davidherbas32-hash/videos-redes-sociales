import os
import time

import requests

GRAPH_URL = "https://graph.facebook.com/v21.0"


def publicar_instagram(video_url, caption, ig_user_id=None, access_token=None):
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


def publicar_facebook_reel(video_url, descripcion, page_id=None, access_token=None):
    page_id = page_id or os.environ["META_PAGE_ID"]
    access_token = access_token or os.environ["META_ACCESS_TOKEN"]

    inicio = requests.post(f"{GRAPH_URL}/{page_id}/video_reels", data={
        "upload_phase": "start",
        "access_token": access_token,
    }, timeout=30)
    inicio.raise_for_status()
    datos_inicio = inicio.json()
    video_id = datos_inicio["video_id"]
    upload_url = datos_inicio["upload_url"]

    subida = requests.post(upload_url, headers={
        "Authorization": f"OAuth {access_token}",
        "file_url": video_url,
    }, timeout=600)
    subida.raise_for_status()

    for _ in range(30):
        estado = requests.get(f"{GRAPH_URL}/{video_id}", params={
            "fields": "status",
            "access_token": access_token,
        }, timeout=30).json()
        if estado.get("status", {}).get("video_status") == "ready":
            break
        time.sleep(10)
    else:
        raise TimeoutError("Facebook tardó demasiado en procesar el video")

    publicacion = requests.post(f"{GRAPH_URL}/{page_id}/video_reels", data={
        "upload_phase": "finish",
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": descripcion,
        "access_token": access_token,
    }, timeout=30)
    publicacion.raise_for_status()
    return publicacion.json()
