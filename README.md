# Videos automáticos para redes sociales

Pipeline automatizado que, todos los días, genera un video corto (vertical, para Reels/Shorts/TikTok)
para promocionar tu micromercado, y opcionalmente lo publica solo en tus redes.

## Cómo funciona (todo local y gratis, excepto publicar)

```
idea_generator.py   → elige el tema del día (calendario.json) y una oferta/producto (ofertas.json)
script_writer.py    → escribe el guion y el caption (con Claude API si hay ANTHROPIC_API_KEY,
                       o con una plantilla si no la hay — nunca falla por falta de presupuesto)
tts.py               → convierte el guion en voz con Piper (TTS neuronal, 100% local y gratis)
video_builder.py     → arma el video final con ffmpeg: fotos con efecto Ken Burns + voz +
                        música de fondo + subtítulos quemados, en 1080x1920
orchestrator.py       → corre todo el pipeline y, si se le pide, publica en Instagram/YouTube/TikTok
```

Costo de generar el video: **$0**. El único costo posible es la publicación automática (ver abajo),
y es opcional: el video siempre se genera y queda en `output/` aunque no publiques nada.

## Probarlo ahora mismo (sin publicar nada)

```bash
pip install -r requirements.txt
python src/orchestrator.py
```

Esto genera `output/<fecha>_<tema>.mp4` y un `.json` con el guion usado. Ábrelo y mira si te gusta
antes de activar la publicación automática.

## Personalizar el contenido

- `config/negocio.json` — nombre del negocio, horario, moneda, tono de voz, redes sociales.
- `config/calendario.json` — qué tipo de video se hace cada día de la semana.
- `config/ofertas.json` — lista de productos/ofertas que el video va rotando día a día. **Actualízalo
  seguido** con tus ofertas reales (precio normal, precio de oferta, descripción, y opcionalmente el
  nombre de una foto en `assets/fotos/`).
- `assets/fotos/` — tus fotos y clips reales del local y los productos (ver el README de esa carpeta).
- `assets/musica/` — una pista de música de fondo libre de derechos (opcional).

## Automatizarlo todos los días (GitHub Actions)

Ya incluido en `.github/workflows/video-diario.yml`: corre todos los días a las 10:00 (hora Bolivia),
genera el video y lo deja descargable como "artifact" del workflow. Para que **además** publique
solo, agrega los secretos de abajo en **Settings → Secrets and variables → Actions** de este repo, y
cambia `publicar: false` a `true` al ejecutarlo manualmente (o edita el workflow para que publique
siempre).

## Activar la publicación automática por red social

La publicación en sí **no tiene costo** en ninguna de las tres — lo único que exigen es crear una
app de desarrollador y pasar su revisión. Son pasos que solo tú puedes hacer (requieren tu cuenta
de negocio/identidad), yo no puedo crearlos por ti.

### YouTube Shorts

1. Crea un proyecto en [Google Cloud Console](https://console.cloud.google.com/) y activa la
   **YouTube Data API v3**.
2. Crea credenciales **OAuth 2.0 (Aplicación de escritorio)**.
3. Usa el flujo OAuth de Google una vez (hay guías de "YouTube Data API refresh token") para obtener
   un **refresh token** con el scope `https://www.googleapis.com/auth/youtube.upload`.
4. Agrega estos secretos en GitHub: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`.
5. Cuota gratis: 10.000 unidades/día; cada subida de video cuesta ~1.600, o sea unas 6 subidas/día
   de margen — de sobra para 1 video diario.

### Instagram Reels (Meta Graph API)

1. Convierte tu cuenta de Instagram a **cuenta profesional (Business)** y vincúlala a una página de
   Facebook.
2. Crea una app en [Meta for Developers](https://developers.facebook.com/), agrega el producto
   **Instagram Graph API**.
3. Genera un **token de acceso de larga duración** con el permiso `instagram_content_publish`
   (requiere que Meta revise tu app para uso en producción con usuarios reales).
4. Agrega los secretos: `META_ACCESS_TOKEN`, `META_IG_USER_ID` (el ID numérico de tu cuenta de
   Instagram Business).
5. Meta exige que el video esté en una URL pública para publicarlo: el pipeline sube el video como
   un "Release" de este mismo repositorio de GitHub (gratis, público) y usa esa URL automáticamente
   — no necesitas contratar hosting aparte.

### TikTok

1. Crea una cuenta en [TikTok for Developers](https://developers.tiktok.com/) y una app con el
   producto **Content Posting API**.
2. Mientras tu app esté "en auditoría" (puede tardar días/semanas), TikTok solo permite publicar en
   modo privado (`SELF_ONLY`, ya configurado por defecto en `src/publishers/tiktok.py`). Una vez
   aprobada, puedes cambiar `privacy_level` a público.
3. Agrega el secreto `TIKTOK_ACCESS_TOKEN` (token OAuth de tu app con el scope `video.publish`).

## ¿Cuánto cuesta al mes publicando 1 video por día?

| Opción | Costo aprox./mes |
|---|---|
| Solo generar el video (guion con plantilla, voz Piper, tus fotos) | **$0** |
| + Guion escrito por Claude (mucho mejor redactado) | ~$1-3 |
| + Publicación automática en YouTube/Instagram/TikTok (las 3 APIs son gratis) | $0 |
| + Voz más natural con un servicio de pago (ElevenLabs, opcional, no incluido) | ~$5-22 |
| + Generar los clips de video con IA en vez de tus fotos (opcional, no incluido) | ~$30-90 |

La configuración de este repo, tal como está, cuesta **$0/mes** salvo que decidas sumar Claude para
el guion (unos centavos al día).

## Estructura de archivos

```
config/negocio.json         Datos del negocio
config/calendario.json      Qué tema toca cada día de la semana
config/ofertas.json         Ofertas/productos que se van rotando
assets/fotos/                Tus fotos y clips
assets/musica/                Música de fondo (opcional)
src/idea_generator.py        Elige el tema y producto del día
src/script_writer.py         Escribe el guion y el caption
src/tts.py                   Genera la voz (Piper, descarga el modelo la primera vez)
src/video_builder.py         Arma el video final con ffmpeg
src/publishers/youtube.py    Publica en YouTube Shorts
src/publishers/meta.py       Publica en Instagram Reels
src/publishers/tiktok.py     Publica en TikTok
src/publishers/hosting.py    Sube el video a un Release de GitHub para dar una URL pública (Meta)
src/orchestrator.py          Corre todo el pipeline de punta a punta
.github/workflows/video-diario.yml   Lo corre automáticamente todos los días
```
