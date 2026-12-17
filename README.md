# codepunk-reels

Pipeline de Reels educativos animados con Manim. Cada episodio es código y el render corre siempre en un contenedor.

```
├── Containerfile        # imagen de render (Manim + tipografías de la marca)
├── Makefile             # build / preview / render / frame
├── requirements.txt     # deps extra (fase 3)
├── k8sviz/              # librería: estilo + componentes (Chip, Pod, Namespace, Node…)
└── episodios/
    └── ep03_rbac/
        ├── guion.md     # narración y tiempos
        └── escena.py    # clase Escena
```

## Fase 1 — VM + Podman + render local

### VM (VMware)
- Ubuntu Server 26.04 LTS · 4 vCPU · 8 GB RAM · 40 GB de disco (thin)
- Red en modo **Bridged** (o NAT con reenvío del puerto 22) para entrar por SSH desde Windows
- En el instalador marca **Install OpenSSH server**
- Tip: edita desde Windows con VS Code + extensión **Remote - SSH**

### Dentro de la VM
```bash
sudo apt update && sudo apt install -y podman git make
git clone <tu-repo> codepunk-reels && cd codepunk-reels
make build                 # primera vez: descarga Manim e instala tipografías
make preview EP=ep03_rbac  # render rápido
make render  EP=ep03_rbac  # final 1080x1920
```
Los videos quedan en `media/<episodio>/videos/...`. Para bajarlos a Windows:
`scp usuario@ip-vm:~/codepunk-reels/media/ep03_rbac/videos/escena/1920p60/Escena.mp4 .`

### Episodio nuevo
1. `cp -r episodios/ep04_rbac2 episodios/ep05_tema`
2. Escribe `guion.md`, `narracion.txt` (texto exacto para el TTS con marcas `{nombre}`) y `escena.py`
3. `make voz EP=ep05_tema` → voz de ElevenLabs + `audio/ep05_tema/tiempos.json`
4. `make preview EP=ep05_tema`, itera y al final `make final EP=ep05_tema` → `salida/ep05_tema.mp4`

### Voz (ElevenLabs)
- Configuración común en `voz.json` (voz, modelo `eleven_v4`, formato). La API key va en `.env` (`ELEVENLABS_API_KEY=...`, `chmod 600`), nunca en git.
- `make voz` corre en la VM (necesita red), no en el contenedor de render.
- Solo llama a la API si cambió el texto o `voz.json`. Si solo mueves marcas, recalcula los tiempos sin gastar créditos. `FORCE=1` genera una toma nueva; la anterior queda en `voz.prev.mp3`.
- En la escena: `T, VOZ = cargar_tiempos("ep05_tema", T_ESTIMADO)`. Sin voz usa los estimados; con voz, `fin` = duración + 1.6 s para el logo.
- Las marcas van entre llaves porque Eleven v4 usa corchetes para sus audio tags (`[excited]`).

### Subtítulos (.srt)
- `make voz` también genera `audio/<EP>/subtitulos.srt`; `make srt EP=...` los regenera sin gastar créditos (usa `alignment.json`).
- No se queman en el video: el `.srt` se sube aparte (YouTube, TikTok, LinkedIn). `make final` lo copia a `salida/<EP>.srt`.
- `fonetica.json` traduce lo escrito para la voz a cómo se lee (`"quiubcitiel": "kubectl"`). Agrega ahí cada término nuevo.

## Seguridad del contenedor
El render corre con `--network=none`, `--cap-drop=ALL`, `no-new-privileges` y uid sin privilegios.
Esto importa en la fase 3, cuando el código de las escenas lo genere un LLM.

## Siguientes fases
- **Fase 2:** GitHub Actions; render en cada push y el MP4 como artifact
- **Fase 3:** DAG de Airflow: guion → LLM → render → TTS → Whisper → ffmpeg → almacenamiento
