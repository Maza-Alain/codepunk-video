"""Outro común de todos los Reels: "Síguenos para más" + logo de CodePunk animado.

Uso en una escena (tiempos absolutos en segundos del audio):

    from k8sviz import outro_logo
    outro_logo(self, codepunk=T["codepunk"], fin=T["fin"])

Dura ~5.6 s desde que empieza; "CodePunk" aparece en `codepunk`.
El arroba se puede cambiar por red social con `handle=` o con la variable
de entorno CP_HANDLE.

Para videos personales (sin invitación a seguir ni arroba):

    outro_logo(self, codepunk=..., fin=..., sigue=False, arroba=False)
"""
import os

from manim import (
    DOWN, LEFT, UP, DrawBorderThenFill, FadeIn, LaggedStart, SVGMobject, Text, VGroup,
    rate_functions,
)

from .estilo import AMBER, FONT, MONO, MUTED, WHITE

LOGO_SVG = os.path.join(os.path.dirname(__file__), "assets", "codepunk_logo.svg")
LOGO_TURQUESA = "#3EB7BB"
HANDLE = os.getenv("CP_HANDLE", "@codepunk.digital")


def _hasta(scene, t):
    dt = t - scene.renderer.time
    if dt > 1 / 60:
        scene.wait(dt)


def logo_codepunk():
    """Logo vectorial: devuelve (logo, icono, lineas, letras)."""
    logo = SVGMobject(LOGO_SVG)
    icono = VGroup(*logo[0:2])    # la C de circuito (turquesa)
    lineas = VGroup(*logo[2:7])   # líneas de velocidad (gris)
    letras = VGroup(*logo[7:15])  # "CodePunk" (Poppins Bold, en trazos)
    return logo, icono, lineas, letras


def outro_logo(scene, codepunk, fin=None, handle=None, firma="por Alain Maza",
               sigue=True, arroba=True, ritmo=1.0):
    """Anima el outro. Empieza en el tiempo actual de la escena.

    codepunk: segundo absoluto en que la voz dice "CodePunk".
    fin: segundo absoluto en que termina el video (por defecto codepunk + 2.4).
    sigue / arroba: muestran "Síguenos para más" y el @ de la marca.
    ritmo: multiplica la duración de las animaciones (0.6 = más rápido).
    """
    inicio = scene.renderer.time
    handle = handle or HANDLE
    fin = fin if fin is not None else codepunk + 2.4

    logo, icono, lineas, letras = logo_codepunk()
    logo.scale_to_fit_width(7.2).move_to(UP * 0.4)
    invitacion = Text("Síguenos para más", font=FONT, font_size=44, color=WHITE).move_to(UP * 4.6)
    pie = VGroup(Text(firma, font=FONT, font_size=30, color=MUTED))
    if arroba:
        pie.add(Text(handle, font=MONO, font_size=34, color=AMBER))
    pie.arrange(DOWN, buff=0.25).next_to(logo, DOWN, buff=0.45)

    # 1. "Síguenos para más"
    if sigue:
        scene.play(FadeIn(invitacion, shift=UP * 0.2), run_time=0.6)

    # 2. Líneas de velocidad desde la izquierda + la C se dibuja
    _hasta(scene, min(inicio + 0.9, codepunk - 1.6))
    for linea in lineas:
        linea.save_state()
        linea.shift(LEFT * 2.5).set_opacity(0)
    scene.play(
        LaggedStart(*[linea.animate.restore() for linea in lineas], lag_ratio=0.12,
                    rate_func=rate_functions.ease_out_cubic),
        DrawBorderThenFill(icono, stroke_color=LOGO_TURQUESA),
        run_time=1.4 * ritmo,
    )

    # 3. "CodePunk" letra por letra cuando lo dice la voz
    _hasta(scene, codepunk - 0.15)
    scene.play(LaggedStart(*[FadeIn(c, shift=UP * 0.25) for c in letras], lag_ratio=0.1),
               run_time=0.8 * ritmo)

    # 4. Pulso del ícono + firma y arroba
    scene.play(icono.animate.scale(1.06), rate_func=rate_functions.there_and_back, run_time=0.4 * ritmo)
    scene.play(FadeIn(pie, shift=UP * 0.15), run_time=0.5 * ritmo)
    _hasta(scene, fin)
