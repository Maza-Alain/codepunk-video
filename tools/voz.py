#!/usr/bin/env python3
"""Genera la voz de un episodio con ElevenLabs y los tiempos de cada marca.

Uso:  python3 tools/voz.py ep04_rbac2 [--force]   (o: make voz EP=ep04_rbac2)

Entrada:
  episodios/<EP>/narracion.txt   texto exacto para el TTS, con marcas {nombre}
                                 donde empieza cada animación. Ej.:
                                 {gancho}Un ClusterRole no siempre... {alcance}Un Role...
  voz.json                       voz, modelo y formato (comunes a todos los episodios)
  .env                           ELEVENLABS_API_KEY=...  (nunca en git)

Salida (fuera de git):
  audio/<EP>/voz.mp3             la voz (la anterior queda como voz.prev.mp3)
  audio/<EP>/tiempos.json        segundo en que empieza cada marca + duración
  audio/<EP>/alignment.json      alineación por carácter que devuelve la API

Solo llama a la API si cambió el texto o la configuración (hash); --force la
fuerza. Corre en el host (la VM), no en el contenedor de render, que no tiene red.
Usa solo la biblioteca estándar de Python.
"""
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format={fmt}"
MARCA = re.compile(r"\{([a-z0-9_]+)\}")


def leer_env(ruta):
    """Lee KEY=valor de un .env sin dependencias."""
    env = {}
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if linea and not linea.startswith("#") and "=" in linea:
                    k, v = linea.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def parsear(narracion):
    """Quita las marcas y devuelve (texto_limpio, {marca: índice_de_carácter})."""
    texto, marcas, pos = [], {}, 0
    for m in MARCA.finditer(narracion):
        texto.append(narracion[pos:m.start()])
        nombre = m.group(1)
        if nombre in marcas:
            sys.exit(f"Marca repetida: {{{nombre}}}")
        marcas[nombre] = sum(len(t) for t in texto)
        pos = m.end()
    texto.append(narracion[pos:])
    limpio = "".join(texto)
    # Normaliza espacios sin mover los índices: solo se recorta el inicio
    inicio = len(limpio) - len(limpio.lstrip())
    limpio = limpio[inicio:].rstrip()
    marcas = {k: max(0, i - inicio) for k, i in marcas.items()}
    # Cada marca apunta al primer carácter no blanco que la sigue
    for k, i in marcas.items():
        while i < len(limpio) and limpio[i].isspace():
            i += 1
        marcas[k] = i
    return limpio, marcas


def llamar_api(cfg, texto, api_key):
    cuerpo = {"text": texto, "model_id": cfg["model_id"]}
    for campo in ("voice_settings", "language_code", "seed"):
        if cfg.get(campo) is not None:
            cuerpo[campo] = cfg[campo]
    req = urllib.request.Request(
        API.format(voice_id=cfg["voice_id"], fmt=cfg["output_format"]),
        data=json.dumps(cuerpo).encode(),
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs respondió {e.code}: {e.read().decode(errors='replace')[:500]}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    ep = args[0]

    with open(os.path.join(RAIZ, "voz.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    ruta_narr = os.path.join(RAIZ, "episodios", ep, "narracion.txt")
    if not os.path.exists(ruta_narr):
        sys.exit(f"No existe {ruta_narr}")
    with open(ruta_narr, encoding="utf-8") as f:
        narracion = "\n".join(l for l in f.read().splitlines() if not l.lstrip().startswith("#"))
    texto, marcas = parsear(narracion)
    if not marcas:
        sys.exit("narracion.txt no tiene marcas {nombre}")

    salida = os.path.join(RAIZ, "audio", ep)
    os.makedirs(salida, exist_ok=True)
    ruta_mp3 = os.path.join(salida, "voz.mp3")
    ruta_t = os.path.join(salida, "tiempos.json")
    ruta_al = os.path.join(salida, "alignment.json")

    huella = hashlib.sha256(json.dumps([texto, cfg], sort_keys=True).encode()).hexdigest()[:16]
    previo = {}
    if os.path.exists(ruta_t):
        with open(ruta_t, encoding="utf-8") as f:
            previo = json.load(f)
    marcas_previas = {k for k in previo if not k.startswith("_")}

    if not force and previo.get("_hash") == huella and os.path.exists(ruta_mp3):
        print("Sin cambios en el texto ni en voz.json: no se llama a la API (usa --force para regenerar).")
        return
    if (not force and previo.get("_texto_hash") == hashlib.sha256(texto.encode()).hexdigest()[:16]
            and os.path.exists(ruta_mp3) and os.path.exists(ruta_al)):
        # Solo se movieron marcas: se recalculan los tiempos con la alineación guardada
        with open(ruta_al, encoding="utf-8") as f:
            resp = {"alignment": json.load(f)}
        print("El texto es el mismo; solo se recalculan las marcas (sin gastar créditos).")
    else:
        env = {**leer_env(os.path.join(RAIZ, ".env")), **os.environ}
        api_key = env.get("ELEVENLABS_API_KEY")
        if not api_key:
            sys.exit("Falta ELEVENLABS_API_KEY en .env")
        print(f"Generando voz: {len(texto)} caracteres · modelo {cfg['model_id']}…")
        resp = llamar_api(cfg, texto, api_key)
        if os.path.exists(ruta_mp3):
            shutil.copyfile(ruta_mp3, os.path.join(salida, "voz.prev.mp3"))
        with open(ruta_mp3, "wb") as f:
            f.write(base64.b64decode(resp["audio_base64"]))
        with open(ruta_al, "w", encoding="utf-8") as f:
            json.dump(resp.get("alignment") or resp.get("normalized_alignment"), f, ensure_ascii=False)

    al = resp.get("alignment") or resp.get("normalized_alignment")
    inicios, finales = al["character_start_times_seconds"], al["character_end_times_seconds"]
    if "".join(al["characters"]) != texto:
        print("Aviso: la alineación no coincide carácter por carácter con el texto; "
              "revisa los tiempos en la preview.")
    n = len(inicios)
    tiempos = {k: round(inicios[min(i, n - 1)], 2) for k, i in sorted(marcas.items(), key=lambda x: x[1])}
    tiempos["_duracion"] = round(max(finales), 2)
    tiempos["_hash"] = huella
    tiempos["_texto_hash"] = hashlib.sha256(texto.encode()).hexdigest()[:16]
    with open(ruta_t, "w", encoding="utf-8") as f:
        json.dump(tiempos, f, indent=2, ensure_ascii=False)

    print(f"\n{ruta_mp3}  ({tiempos['_duracion']} s)\n")
    for k, i in sorted(marcas.items(), key=lambda x: x[1]):
        frase = texto[i:i + 45].replace("\n", " ")
        print(f"  {tiempos[k]:6.2f} s  {k:<14} {frase}…")
    faltan = marcas_previas - set(marcas)
    if faltan:
        print(f"\nAviso: estas marcas ya no están en narracion.txt: {', '.join(sorted(faltan))}")


if __name__ == "__main__":
    main()
