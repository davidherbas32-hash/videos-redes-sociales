# Videos automáticos para redes sociales

Pipeline automatizado que, todos los días, genera un video corto (vertical, para Reels/Shorts/TikTok)
y opcionalmente lo publica solo en tus redes.

Soporta varios **canales** (marcas de contenido), cada uno con su propia carpeta en `canales/`:

- **`canales/ciencia-tecnologia/`** — canal activo ahora. Datos curiosos de ciencia y tecnología,
  guion 100% original (nunca reutiliza video de otros creadores), para hacer crecer un canal nuevo.
- **`canales/micromercado/`** — pipeline del micromercado, ya probado, en pausa por ahora.

## Cómo funciona (todo local y gratis, excepto publicar)

```
idea_generator.py   → elige el tema del día (calendario.json) y rota entre los datos de temas.json
script_writer.py    → escribe el guion y el caption (con Claude API si hay ANTHROPIC_API_KEY,
                       o con una plantilla si no la hay — nunca falla por falta de presupuesto)
tts.py               → convierte el guion en voz con Piper (TTS neuronal, 100% local y gratis)
video_builder.py     → arma el video final con ffmpeg: fotos con efecto Ken Burns (si hay) o, si no
                        hay fotos, una escena animada (escena_animada.py) + voz + música de fondo +
                        subtítulos quemados, en 1080x1920
orchestrator.py       → corre todo el pipeline y, si se le pide, publica en Facebook/Instagram/YouTube/TikTok
```

Costo de generar el video: **$0**. El único costo posible es la publicación automática (ver abajo),
y es opcional: el video siempre se genera y queda en `output/<canal>/` aunque no publiques nada.

### Video de un tema puntual ("dibujos animados")

Además del pipeline diario, `src/video_personalizado.py` genera un video suelto a partir de un
título, un tema y un guion que tú le pases (por ejemplo, un tema que me escribas en el chat):

```bash
python src/video_personalizado.py \
  --titulo "¿Las aves son dinosaurios?" \
  --tema "dinosaurios" \
  --guion "Texto que se va a narrar..."
```

Usa `escena_animada.py`: un motor de *motion graphics* 100% local y gratis (sin IA de imagen de
pago) que dibuja un ícono animado según palabras clave del tema (cohete para espacio, robot para
IA, cerebro para biología, bombilla para inventos, lupa para curiosidades, chip para tecnología,
átomo para física, dinosaurio, y una forma genérica para cualquier otro tema) con una entrada con
rebote, flotado suave y partículas de fondo. Es el mismo motor que usa el pipeline diario cuando no
hay fotos reales disponibles.

## Probarlo ahora mismo (sin publicar nada)

```bash
pip install -r requirements.txt
python src/orchestrator.py --canal=ciencia-tecnologia
```

Esto genera `output/ciencia-tecnologia/<fecha>_<tema>.mp4` y un `.json` con el guion usado. Ábrelo y
mira si te gusta antes de activar la publicación automática.

## Personalizar el contenido

- `canales/ciencia-tecnologia/canal.json` — nombre de marca del canal y tono de voz.
- `canales/ciencia-tecnologia/calendario.json` — qué categoría de dato toca cada día de la semana
  (espacio, IA, biología, inventos, curiosidades, tecnología del futuro, física).
- `canales/ciencia-tecnologia/temas.json` — banco de datos curiosos (35 ya escritos, 5 por
  categoría). Agrega más cuando quieras, es solo una lista JSON.
- `canales/ciencia-tecnologia/fotos/` — imágenes libres de derechos de ciencia/tecnología (ver el
  README de esa carpeta). Si no pones ninguna, el video sale con un fondo de color y el título del
  dato — funciona, pero se ve mucho mejor con imágenes reales.
- `canales/ciencia-tecnologia/musica/` — una pista de música de fondo libre de derechos (opcional).

## Automatizarlo todos los días (GitHub Actions)

Ya incluido en `.github/workflows/video-diario.yml`: corre todos los días a las 10:00 (hora Bolivia)
**para el canal `ciencia-tecnologia`**, genera el video y lo deja descargable como "artifact" del
workflow. Para que **además** publique solo, agrega los secretos de abajo en
**Settings → Secrets and variables → Actions** de este repo. También puedes correrlo a mano desde la
pestaña **Actions → Video diario → Run workflow**, eligiendo canal y si publica o no.

## Activar la publicación automática por red social

La publicación en sí **no tiene costo** en ninguna de las tres — lo único que exigen es crear una
app de desarrollador y pasar su revisión. Son pasos que solo tú puedes hacer (requieren tu cuenta
de negocio/identidad), yo no puedo crearlos por ti, pero aquí va exactamente qué hacer en cada una.

### 1. Crear la Página de Facebook (necesaria también para Instagram)

1. Entra a [facebook.com/pages/create](https://www.facebook.com/pages/create) y crea una Página
   nueva para el canal (no un perfil personal) — nómbrala como el canal, por ejemplo "Dato Curioso".
2. Si también quieres publicar en Instagram: crea una cuenta de Instagram nueva para el canal,
   pásala a **cuenta profesional** (Configuración → Cuenta → Cambiar a cuenta profesional → Creador
   de contenido) y vincúlala a la Página de Facebook que creaste (Configuración de la Página →
   Cuentas vinculadas).

### 2. Meta Graph API (Facebook Reels y/o Instagram Reels)

1. Ve a [developers.facebook.com](https://developers.facebook.com/) → **Mis apps** → **Crear app** →
   tipo "Otro" → "Empresa". Ponle el nombre del canal.
2. En el panel de la app, agrega el producto **Graph API** (y si vas a usar Instagram, también
   **Instagram Graph API**).
3. En **Herramientas → Explorador de la API Graph**, selecciona tu app, tu Página, y genera un
   **token de acceso de usuario** con los permisos `pages_manage_posts`, `pages_read_engagement` y,
   si usas Instagram, `instagram_content_publish` e `instagram_basic`.
4. Ese token dura ~1 hora. Para uno de larga duración (60 días, renovable), sigue la guía oficial
   ["Long-Lived Access Tokens"](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived)
   — es un solo request con `curl` que te dan ahí.
5. **Mientras la app esté en "Modo desarrollo"**, solo puede publicar con cuentas de personas que
   agregues como "Testers" en el panel de la app (tú mismo sirve). Para publicar sin esa limitación
   necesitas pasar la **Revisión de la app** de Meta (App Review) pidiendo esos mismos permisos —
   tarda entre días y un par de semanas, y Meta te pide explicar y grabar cómo se usa el permiso.
6. Secretos a agregar en GitHub:
   - `META_ACCESS_TOKEN` — el token de larga duración.
   - `META_PAGE_ID` — el ID numérico de tu Página (Configuración de la Página → Acerca de).
   - `META_IG_USER_ID` — el ID numérico de tu cuenta de Instagram Business (se obtiene con una
     consulta `GET /{page-id}?fields=instagram_business_account` en el Explorador de la API Graph).
   - Agrega los que vayas a usar (puedes activar solo Facebook, solo Instagram, o ambos).

### 3. YouTube Shorts

1. Crea el canal de YouTube para "Dato Curioso" (o el nombre que elijas) desde tu cuenta de Google.
2. Ve a [Google Cloud Console](https://console.cloud.google.com/), crea un proyecto y activa la
   **YouTube Data API v3** (Biblioteca de APIs → buscar → Habilitar).
3. En **APIs y servicios → Credenciales**, crea credenciales **OAuth 2.0 → Aplicación de escritorio**.
   Anota el `client_id` y `client_secret`.
4. En **Pantalla de consentimiento OAuth**, agrégate a ti mismo como "Usuario de prueba" (mientras la
   app esté en modo prueba; para producción sin ese límite, Google también pide una revisión).
5. Obtén el **refresh token** una sola vez, corriendo esto en tu computadora (no en este contenedor,
   porque necesita abrir un navegador):
   ```bash
   pip install google-auth-oauthlib
   python -c "
   from google_auth_oauthlib.flow import InstalledAppFlow
   flow = InstalledAppFlow.from_client_config({
       'installed': {
           'client_id': 'TU_CLIENT_ID',
           'client_secret': 'TU_CLIENT_SECRET',
           'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
           'token_uri': 'https://oauth2.googleapis.com/token',
       }
   }, scopes=['https://www.googleapis.com/auth/youtube.upload'])
   creds = flow.run_local_server(port=0)
   print('REFRESH TOKEN:', creds.refresh_token)
   "
   ```
   Se abre el navegador, inicias sesión con la cuenta del canal y aceptas. El token que imprime es
   el que necesitas.
6. Secretos a agregar en GitHub: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`.
7. Cuota gratis: 10.000 unidades/día; cada subida de video cuesta ~1.600 — de sobra para 1 video diario.

### 4. TikTok

1. Crea la cuenta de TikTok del canal desde la app o [tiktok.com](https://www.tiktok.com/).
2. Crea una cuenta de desarrollador en [developers.tiktok.com](https://developers.tiktok.com/) y una
   app nueva con el producto **Content Posting API**.
3. Mientras tu app esté "en auditoría" (puede tardar días/semanas), TikTok solo permite publicar en
   modo privado (`SELF_ONLY`, ya configurado por defecto en `src/publishers/tiktok.py`). Una vez
   aprobada, puedes cambiar `privacy_level` a `PUBLIC_TO_EVERYONE`.
4. Completa el flujo OAuth de tu app (TikTok te da la URL de autorización en el panel) para obtener
   un **access token** con el scope `video.publish`.
5. Secreto a agregar en GitHub: `TIKTOK_ACCESS_TOKEN`.

## ¿Cuánto cuesta al mes publicando 1 video por día?

| Opción | Costo aprox./mes |
|---|---|
| Solo generar el video (guion con plantilla, voz Piper, tus imágenes) | **$0** |
| + Guion escrito por Claude (mucho mejor redactado) | ~$1-3 |
| + Publicación automática en YouTube/Facebook/Instagram/TikTok (las APIs son gratis) | $0 |

## Estructura de archivos

```
canales/ciencia-tecnologia/canal.json        Nombre del canal y tono de voz
canales/ciencia-tecnologia/calendario.json   Qué categoría toca cada día de la semana
canales/ciencia-tecnologia/temas.json        Banco de datos curiosos que se van rotando
canales/ciencia-tecnologia/fotos/             Imágenes de fondo
canales/ciencia-tecnologia/musica/            Música de fondo (opcional)
canales/micromercado/                         Mismo esquema, canal en pausa
src/idea_generator.py        Elige el tema y dato/producto del día (recibe --canal o la carpeta del canal)
src/script_writer.py         Escribe el guion y el caption
src/tts.py                   Genera la voz (Piper, descarga el modelo la primera vez)
src/video_builder.py         Arma el video final con ffmpeg
src/publishers/youtube.py    Publica en YouTube Shorts
src/publishers/meta.py       Publica en Facebook Reels y/o Instagram Reels
src/publishers/tiktok.py     Publica en TikTok
src/publishers/hosting.py    Sube el video a un Release de GitHub para dar una URL pública (Meta)
src/orchestrator.py          Corre todo el pipeline de punta a punta (--canal=, --publicar)
.github/workflows/video-diario.yml   Lo corre automáticamente todos los días
```
