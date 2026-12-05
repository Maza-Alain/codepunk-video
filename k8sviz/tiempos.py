"""Tiempos de la voz: carga audio/<EP>/tiempos.json (lo genera `make voz`)."""
import json
import os

COLA = 1.6  # segundos que el logo queda en pantalla después de que termina la voz


def cargar_tiempos(ep, estimados):
    """Devuelve (T, VOZ).

    T: marcas reales de tiempos.json encima de las estimadas; 'fin' = duración + COLA.
    VOZ: ruta del audio si existe (voz.mp3 o voz.wav), si no None.
    Sin tiempos.json se usan los estimados, para poder hacer preview antes de la voz.
    """
    base = os.path.join("audio", ep)
    T = dict(estimados)
    ruta = os.path.join(base, "tiempos.json")
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            reales = json.load(f)
        faltan = [k for k in estimados if k != "fin" and k not in reales]
        if faltan:
            print(f"[tiempos] sin marca en narracion.txt (se usa el estimado): {', '.join(faltan)}")
        T.update({k: v for k, v in reales.items() if not k.startswith("_")})
        T["fin"] = round(reales["_duracion"] + COLA, 2)
    voz = next((os.path.join(base, f) for f in ("voz.mp3", "voz.wav")
                if os.path.exists(os.path.join(base, f))), None)
    return T, voz
