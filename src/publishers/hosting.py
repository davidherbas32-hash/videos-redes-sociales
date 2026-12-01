import os
from datetime import datetime
from pathlib import Path

import requests

API_URL = "https://api.github.com"


def subir_video_a_release(video_path, repo=None, token=None):
    repo = repo or os.environ["GITHUB_REPOSITORY"]
    token = token or os.environ["GITHUB_TOKEN"]
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    video_path = Path(video_path)

    tag = f"video-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
    release = requests.post(f"{API_URL}/repos/{repo}/releases", headers=headers, json={
        "tag_name": tag,
        "name": tag,
        "body": "Video generado automáticamente, usado solo como hosting temporal para publicarlo en redes.",
    }, timeout=30)
    release.raise_for_status()
    upload_url = release.json()["upload_url"].split("{")[0]

    with open(video_path, "rb") as f:
        asset = requests.post(
            upload_url,
            headers={**headers, "Content-Type": "video/mp4"},
            params={"name": video_path.name},
            data=f, timeout=600,
        )
    asset.raise_for_status()
    return asset.json()["browser_download_url"]
