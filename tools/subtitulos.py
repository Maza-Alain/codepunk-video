#!/usr/bin/env python3
"""Genera audio/<EP>/subtitulos.srt a partir de la alineación de ElevenLabs.

Uso:  python3 tools/subtitulos.py ep04_rbac2      (o: make srt EP=ep04_rbac2)

- Lee audio/<EP>/alignment.json (lo guarda `make voz`): no llama a la API ni gasta créditos.
- fonetica.json traduce lo que se escribe para la voz a cómo se lee en pantalla
  (ej. "quiubcitiel" -> "kubectl"). Aplica a todos los episodios.
- Cortes pensados para video vertical: frases cortas (máx. ~32 caracteres por
  línea, 2 líneas), cortando en puntuación o pausas, y sin pasar de ~3.5 s.
Usa solo la biblioteca estándar de Python.
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_LINEA = 32        # caracteres por línea
MAX_LINEAS = 2
MAX_DUR = 3.5         # segundos por subtítulo
PAUSA = 0.35          # silencio que fuerza un corte
MIN_DUR = 0.8         # duración mínima en pantalla


def cargar_fonetica():
    ruta = os.path.join(RAIZ, "fonetica.json")
    if not os.path.exists(ruta):
        return {}
    with open(ruta, encoding="utf-8") as f:
        return {k.lower(): v for k, v in json.load(f).items()}


def palabras(al):
    """Agrupa la alineación por carácter en palabras con inicio y fin."""
    chars, ini, fin = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, actual = [], None
    for c, a, b in zip(chars, ini, fin):
        if c.isspace():
            if actual:
                out.append(actual)
                actual = None
            continue
        if actual is None:
            actual = {"txt": c, "ini": a, "fin": b}
        else:
            actual["txt"] += c
            actual["fin"] = b
    if actual:
        out.append(actual)
    return out


def aplicar_fonetica(txt, fon):
    """Reemplaza la palabra respetando la puntuación pegada (ej. 'quiubcitiel:')."""
    m = re.match(r"^([¿¡\"'(]*)(.*?)([.,:;!?\"')]*)$", txt)
    pre, nucleo, post = m.groups()
    return pre + fon.get(nucleo.lower(), nucleo) + post


def envolver(texto):
    """Parte el texto en líneas de máx. MAX_LINEA caracteres."""
    lineas, linea = [], ""
    for p in texto.split():
        if linea and len(linea) + 1 + len(p) > MAX_LINEA:
            lineas.append(linea)
            linea = p
        else:
            linea = f"{linea} {p}".strip()
    if linea:
        lineas.append(linea)
    return lineas


def cues(ws, fon):
    grupos, actual = [], []
    for i, w in enumerate(ws):
        actual.append(w)
        texto = " ".join(aplicar_fonetica(x["txt"], fon) for x in actual)
        sig = ws[i + 1] if i + 1 < len(ws) else None
        cierre_frase = w["txt"][-1] in ".?!:"
        pausa = sig is not None and sig["ini"] - w["fin"] >= PAUSA
        largo = sig is not None and len(envolver(texto + " " + aplicar_fonetica(sig["txt"], fon))) > MAX_LINEAS
        dur = sig is not None and sig["fin"] - actual[0]["ini"] > MAX_DUR
        coma = w["txt"][-1] in ",;" and len(texto) > MAX_LINEA
        if (largo or dur) and not (cierre_frase or pausa):
            # No dejar 1-2 palabras huérfanas: si la frase termina muy cerca y
            # cabe en las líneas, se estira el subtítulo hasta el final de la frase.
            cola = []
            for x in ws[i + 1:i + 3]:
                cola.append(x)
                if x["txt"][-1] in ".?!:,;":
                    break
            if cola and cola[-1]["txt"][-1] in ".?!:,;":
                completo = texto + " " + " ".join(aplicar_fonetica(x["txt"], fon) for x in cola)
                if (len(envolver(completo)) <= MAX_LINEAS
                        and cola[-1]["fin"] - actual[0]["ini"] <= MAX_DUR + 1.2):
                    largo = dur = False
        if sig is None or cierre_frase or pausa or largo or dur or coma:
            grupos.append((actual[0]["ini"], w["fin"], texto))
            actual = []
    # Duración mínima sin encimarse con el siguiente
    out = []
    for i, (a, b, t) in enumerate(grupos):
        tope = grupos[i + 1][0] if i + 1 < len(grupos) else b + MIN_DUR
        out.append((a, min(max(b, a + MIN_DUR), tope), t))
    return out


def ts(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ep = sys.argv[1]
    base = os.path.join(RAIZ, "audio", ep)
    ruta_al = os.path.join(base, "alignment.json")
    if not os.path.exists(ruta_al):
        sys.exit(f"No existe {ruta_al}: corre primero `make voz EP={ep}`")
    with open(ruta_al, encoding="utf-8") as f:
        al = json.load(f)
    fon = cargar_fonetica()
    subs = cues(palabras(al), fon)
    ruta = os.path.join(base, "subtitulos.srt")
    with open(ruta, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(subs, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(envolver(t)) + "\n\n")
    print(f"{ruta}  ({len(subs)} subtítulos)")


if __name__ == "__main__":
    main()
