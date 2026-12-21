"""EP90 · El Sol que renace: solsticio de invierno (video personal)."""
import random

import numpy as np
from manim import (
    BOLD, DEGREES, DOWN, LEFT, ORIGIN, PI, RIGHT, UP, AnnularSector, Arc, Arrow, Circle,
    Create, DashedLine, Dot, Ellipse, FadeIn, FadeOut, GrowFromCenter, LaggedStart, Line,
    ParametricFunction, Polygon, Rectangle, Restore, Rotate, Scene, Text, ValueTracker,
    VGroup, always_redraw, rate_functions,
)

from k8sviz import BG, FONT, MUTED, WHITE, cargar_tiempos, formato_vertical, outro_logo
from k8sviz.tiempos import COLA

formato_vertical()

# Segundo en que empieza cada marca de narracion.txt. ESTIMADOS (~2.5 palabras/s);
# `make voz` genera los reales y cargar_tiempos() los reemplaza.
T_ESTIMADO = {
    "gancho": 0.0,
    "regreso": 3.6,
    "eje": 6.8,
    "contrario": 10.2,
    "bajo": 14.4,
    "cortos": 17.6,
    "descenso": 20.2,
    "fondo": 24.2,
    "quieto": 28.2,
    "solsticio": 31.6,
    "muerte": 34.4,
    "renace": 37.0,
    "invicto": 41.4,
    "vence": 45.6,
    "triunfo": 50.4,
    "cierre": 55.2,
    "segundos": 57.6,
    "salir": 67.6,
    "fin": 71.6,      # fin de la voz + COLA
}
T, VOZ = cargar_tiempos("ep90_sol_renace", T_ESTIMADO)
LIMPIAR = 0.5

SOL = "#FFD24A"
SOL_BORDE = "#FF9E2C"
SOL_APAGADO = "#3A2F2A"
ORO = "#E8C168"
FRIO = "#85B8EC"
TIERRA = "#3F7FC4"
SUELO = "#080B13"
ALBA = "#4A2F26"
ROJO = "#FF5C5C"

TILT = 23.44 * DEGREES
LAT_MX = 19.4 * DEGREES
HORIZONTE = -2.5
NORTE = np.array([np.sin(TILT), np.cos(TILT), 0])  # el eje, siempre hacia el mismo lado


def texto(t, size=44, color=WHITE, ancho=8.0, **kw):
    m = Text(t, font=FONT, font_size=size, color=color, **kw)
    if m.width > ancho:
        m.scale_to_fit_width(ancho)
    return m


def hacer_sol(r):
    """VGroup(halo, disco)."""
    halo = VGroup(*[
        Circle(radius=r * f, stroke_width=0, fill_color=SOL_BORDE, fill_opacity=0.10)
        for f in (2.4, 2.0, 1.65, 1.35)
    ])
    disco = Circle(radius=r, stroke_width=0, fill_color=SOL, fill_opacity=1)
    return VGroup(halo, disco)


def hacer_tierra(centro, r, hacia_sol):
    """Tierra con eje fijo, paralelos ladeados y la mitad opuesta al Sol en sombra. hacia_sol: ángulo."""
    globo = Circle(radius=r, stroke_width=0, fill_color=TIERRA, fill_opacity=1)
    noche = AnnularSector(inner_radius=0, outer_radius=r, angle=PI, start_angle=hacia_sol + PI / 2,
                          stroke_width=0, fill_color=SUELO, fill_opacity=0.72)
    perp = np.array([NORTE[1], -NORTE[0], 0])
    # Ecuador, trópicos y círculos polares: hacen visible la inclinación
    paralelos = VGroup(*[
        Line(NORTE * r * np.sin(la) - perp * r * np.cos(la),
             NORTE * r * np.sin(la) + perp * r * np.cos(la), color=WHITE,
             stroke_width=3 if la == 0 else 2, stroke_opacity=0.65 if la == 0 else 0.35)
        for la in (0, TILT, -TILT, PI / 2 - TILT, TILT - PI / 2)
    ])
    eje = Line(-NORTE * r * 1.4, NORTE * r * 1.4, color=ORO, stroke_width=4)
    punta = Dot(NORTE * r * 1.4, radius=0.07, color=ORO)
    return VGroup(eje, globo, noche, paralelos, punta).shift(centro)


def hacer_persona():
    """Figura de pie con los pies en el origen (0.62 de alto)."""
    def trazo(a, b):
        return Line([*a, 0], [*b, 0], color=WHITE, stroke_width=4)
    return VGroup(
        trazo((-0.09, 0), (0, 0.2)), trazo((0.09, 0), (0, 0.2)), trazo((0, 0.2), (0, 0.42)),
        trazo((-0.12, 0.32), (0.12, 0.32)),
        Circle(radius=0.09, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to(UP * 0.52),
    )


def altura(p):
    """Posición del arco: p=0 junio, p=1 diciembre, p=2 junio. Devuelve 1..0..1."""
    return (1 + np.cos(PI * p)) / 2


def medidas(p):
    k = altura(p)
    return 3.0 + 0.9 * k, (47 + 39 * k) / 90 * 6.6   # semiancho, alto


def cima(p):
    return np.array([0, HORIZONTE + medidas(p)[1], 0])


def arco(p, color=SOL, grosor=5, opacidad=1.0):
    a, h = medidas(p)
    return ParametricFunction(
        lambda t: np.array([-a * np.cos(t), HORIZONTE + h * np.sin(t), 0]),
        t_range=[0, PI, 0.05], color=color, stroke_width=grosor, stroke_opacity=opacidad,
    )


def hacer_estrellas(n=70):
    rnd = random.Random(21)
    return VGroup(*[
        Dot([rnd.uniform(-4.4, 4.4), rnd.uniform(HORIZONTE + 0.3, 7.8), 0],
            radius=rnd.uniform(0.01, 0.035), color=WHITE, fill_opacity=rnd.uniform(0.25, 0.8))
        for _ in range(n)
    ])


def hacer_suelo():
    """Tapa lo que está bajo el horizonte (z alto: el Sol sale por detrás)."""
    alto = HORIZONTE + 8.2
    return Rectangle(width=9.4, height=alto, stroke_width=0, fill_color=SUELO,
                     fill_opacity=1).move_to([0, HORIZONTE - alto / 2, 0]).set_z_index(5)


def hacer_linea(ancho=9.2, color=MUTED, grosor=2):
    return Line([-ancho / 2, HORIZONTE, 0], [ancho / 2, HORIZONTE, 0], color=color,
                stroke_width=grosor).set_z_index(6)


class Escena(Scene):
    def hasta(self, marca, antes=0.0):
        dt = T[marca] - antes - self.renderer.time
        if dt > 1 / 60:
            self.wait(dt)

    def lapso(self, marca, maximo, minimo=0.4, antes=0.0):
        """Duración para terminar justo en `marca`, entre minimo y maximo."""
        return max(minimo, min(maximo, T[marca] - antes - self.renderer.time))

    def borrar(self, run_time=LIMPIAR):
        ms = [m for m in self.mobjects if not isinstance(m, ValueTracker)]
        for m in ms:
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in ms], run_time=run_time)
        self.clear()

    def limpiar(self, siguiente):
        self.hasta(siguiente, antes=LIMPIAR)
        self.borrar()

    def construct(self):
        if VOZ:
            self.add_sound(VOZ)
        self.gancho()
        self.eje()
        self.descenso()
        self.muerte()
        self.renace()
        self.cierre()
        self.outro()

    # ---------------------------------------------------------------- noche
    def gancho(self):
        self.add(hacer_estrellas(), hacer_suelo(), hacer_linea())
        t1 = texto("La noche más larga", 52, weight=BOLD).move_to(UP * 4.2)
        self.play(FadeIn(t1, shift=UP * 0.2), run_time=1.0)

        self.hasta("regreso")
        t2 = texto("y el regreso de la luz", 42, SOL).next_to(t1, DOWN, buff=0.35)
        luz = hacer_linea(8.4, SOL, 6)
        brillo = VGroup(*[
            Ellipse(width=8.4 * f, height=1.6 * f, stroke_width=0, fill_color=SOL_BORDE,
                    fill_opacity=0.10).move_to([0, HORIZONTE, 0]) for f in (1.0, 0.75, 0.5)
        ])
        self.play(GrowFromCenter(luz), FadeIn(brillo), FadeIn(t2, shift=UP * 0.2),
                  run_time=self.lapso("eje", 1.6, antes=LIMPIAR))
        self.limpiar("eje")

    # ---------------------------------------------------------------- órbita
    def eje(self):
        centro = UP * 2.0
        rx, ry = 3.1, 1.5
        orbita = Ellipse(width=2 * rx, height=2 * ry, color=MUTED, stroke_width=2,
                         stroke_opacity=0.6).move_to(centro)
        sol = hacer_sol(0.42).move_to(centro)
        ang = ValueTracker(PI)   # junio a la izquierda; pasa por delante hasta diciembre

        def tierra():
            a = ang.get_value()
            d = np.array([rx * np.cos(a), ry * np.sin(a), 0])
            return hacer_tierra(centro + d, 0.5, np.arctan2(-d[1], -d[0]))

        globo = always_redraw(tierra)
        jun = texto("junio", 28, MUTED).move_to(centro + LEFT * rx + DOWN * 1.2)
        dic = texto("diciembre", 28, FRIO).move_to(centro + RIGHT * (rx - 0.2) + DOWN * 1.2)
        self.play(FadeIn(orbita), FadeIn(sol), FadeIn(globo), FadeIn(jun), run_time=0.6)
        self.play(ang.animate.set_value(2 * PI), rate_func=rate_functions.ease_in_out_sine,
                  run_time=self.lapso("contrario", 3.2, 0.8, antes=0.8))
        self.play(FadeIn(dic), run_time=0.3)
        self.limpiar("contrario")

        # Acercamiento: en diciembre el norte queda inclinado al lado contrario del Sol
        c, r = np.array([1.9, 2.4, 0]), 2.0
        sol2 = hacer_sol(0.6).move_to([-3.7, c[1], 0])
        grande = hacer_tierra(c, r, PI)
        n = texto("N", 34, ORO, weight=BOLD).move_to(c + NORTE * (r * 1.4 + 0.4))
        rayos = VGroup(*[
            Arrow([-2.1, c[1] + dy, 0], [c[0] - np.sqrt(r ** 2 - dy ** 2) - 0.05, c[1] + dy, 0],
                  buff=0, color=SOL, stroke_width=4, max_tip_length_to_length_ratio=0.12)
            for dy in (-1.0, 0, 1.0)
        ])
        causa = VGroup(
            DashedLine(c, c + UP * (r * 1.4 + 0.3), color=WHITE, stroke_width=2),
            Arc(radius=r * 1.2, start_angle=PI / 2, angle=-TILT, color=WHITE,
                stroke_width=3, arc_center=c),
            texto("23.4°", 34).move_to(c + UP * (r * 1.4 + 0.65) + LEFT * 0.3),
        )
        a_mx = PI - TILT - LAT_MX                       # dirección del cenit de México
        mx = c + r * np.array([np.cos(a_mx), np.sin(a_mx), 0])
        mexico = VGroup(Dot(mx, radius=0.12, color=ROJO),
                        texto("México", 34, weight=BOLD).move_to([-0.5, mx[1] + 0.5, 0]))
        self.play(FadeIn(sol2), FadeIn(grande, scale=0.8), FadeIn(n), run_time=0.7)
        self.play(LaggedStart(*[Create(a) for a in rayos], lag_ratio=0.15), FadeIn(causa),
                  run_time=0.9)
        self.play(FadeIn(mexico[0], scale=2), FadeIn(mexico[1]), run_time=0.5)
        self.limpiar("bajo")
        self.desde_el_suelo()

    def desde_el_suelo(self):
        """El efecto, visto por alguien parado en México: junio 86° contra diciembre 47°."""
        pie = np.array([1.8, HORIZONTE, 0])
        dist = 5.6
        jun_a, dic_a = PI / 2 + TILT - LAT_MX, PI / 2 + TILT + LAT_MX   # desde la derecha

        def punto(a, d=dist):
            return pie + d * np.array([np.cos(a), np.sin(a), 0])

        persona = hacer_persona().scale(2.6, about_point=ORIGIN).set_stroke(width=8).shift(pie)
        persona[-1].set_stroke(width=0)
        fantasma = Circle(radius=0.5, color=ORO, stroke_width=3, fill_color=ORO,
                          fill_opacity=0.25).move_to(punto(jun_a))
        guia = DashedLine(punto(jun_a, 2.0), punto(jun_a, dist - 0.6), color=ORO,
                          stroke_width=2, stroke_opacity=0.6)
        jun = VGroup(texto("junio", 32, ORO), texto("86°", 36, ORO, weight=BOLD)
                     ).arrange(DOWN, buff=0.15).move_to(punto(jun_a) + RIGHT * 1.75)
        sol = hacer_sol(0.5).move_to(punto(jun_a))
        self.play(FadeIn(hacer_suelo()), FadeIn(hacer_linea()), FadeIn(persona), FadeIn(guia),
                  FadeIn(fantasma), FadeIn(jun), FadeIn(sol), run_time=0.5)

        # El Sol de mediodía baja de su lugar de junio al de diciembre
        t1 = texto("Sol más bajo", 44, SOL, weight=BOLD).move_to(DOWN * 3.5).set_z_index(7)
        self.play(Rotate(sol, dic_a - jun_a, about_point=pie), FadeIn(t1, shift=UP * 0.2),
                  run_time=self.lapso("cortos", 1.6, 0.7, antes=0.5))
        alt = PI - dic_a
        medio = PI - alt / 2
        rayo = Line(punto(dic_a, dist - 0.6), pie, color=SOL, stroke_width=4)
        arco_alt = Arc(radius=1.5, start_angle=PI, angle=-alt, color=WHITE, stroke_width=4,
                       arc_center=pie)
        dic = texto("diciembre", 32, SOL).move_to(punto(dic_a) + UP * 1.55)
        grados = texto("47°", 42, weight=BOLD).move_to(punto(medio, 2.2))
        self.play(Create(rayo), Create(arco_alt), FadeIn(dic), FadeIn(grados), run_time=0.5)

        self.hasta("cortos")
        t2 = texto("días más cortos", 40, FRIO).move_to(DOWN * 4.35).set_z_index(7)
        self.play(FadeIn(t2, shift=UP * 0.2), run_time=0.5)
        self.limpiar("descenso")

    # ---------------------------------------------------------------- el Sol baja
    def descenso(self):
        self.cielo = Rectangle(width=9.4, height=16.4, stroke_width=0, fill_color=BG,
                               fill_opacity=1).set_z_index(-10)
        self.estrellas = hacer_estrellas()
        self.suelo, self.linea = hacer_suelo(), hacer_linea()
        self.p = ValueTracker(0)
        p = self.p

        # Huellas mensuales: se juntan al acercarse a diciembre (el Sol frena)
        self.huellas = VGroup()
        for i in range(6):
            h = arco(i / 6, ORO, 2, 0)
            h.add_updater(lambda m, i=i: m.set_stroke(
                opacity=0.35 if p.get_value() >= i / 6 else 0))
            self.huellas.add(h)
        self.vivo = arco(0)
        self.sigue_arco = lambda m: m.become(arco(p.get_value()))
        self.vivo.add_updater(self.sigue_arco)
        self.sol = hacer_sol(0.45).move_to(cima(0))
        self.sigue_sol = lambda m: m.move_to(cima(p.get_value()))
        self.sol.add_updater(self.sigue_sol)
        jun = texto("junio", 32, ORO).move_to(cima(0) + UP * 1.3)
        dic = texto("diciembre", 32, FRIO).move_to([0, HORIZONTE + 1.9, 0])
        self.rotulos = VGroup(jun, dic)

        self.add(self.cielo)
        self.play(*[FadeIn(m) for m in (self.estrellas, self.suelo, self.linea, self.huellas,
                                        self.vivo, self.sol, jun)], run_time=0.6)
        # Un solo recorrido lineal en p: el coseno de altura() lo frena al final
        inicio = self.renderer.time
        total = max(2.0, T["quieto"] + 0.4 - inicio)
        corte = min(0.9, max(0.3, (T["fondo"] + 0.8 - inicio) / total))
        lineal = rate_functions.linear
        self.play(p.animate.set_value(corte), rate_func=lineal, run_time=total * corte)
        self.play(p.animate.set_value(1), FadeIn(dic), rate_func=lineal,
                  run_time=total * (1 - corte))

        self.hasta("solsticio")
        self.titulo = VGroup(texto("SOLSTICIO", 54, SOL, weight=BOLD),
                             texto("Sol quieto", 40)).arrange(DOWN, buff=0.25).move_to(UP * 6.2)
        self.play(FadeIn(self.titulo[0], shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(self.titulo[1], shift=UP * 0.2), run_time=0.5)

    # ---------------------------------------------------------------- se apaga
    def muerte(self):
        self.hasta("muerte")
        for m in (self.sol, self.vivo, *self.huellas):
            m.clear_updaters()
        halo, disco = self.sol
        halo.save_state()
        self.play(
            halo.animate.set_opacity(0), disco.animate.set_fill(SOL_APAGADO),
            self.vivo.animate.set_stroke(opacity=0.12),
            self.huellas.animate.set_stroke(opacity=0.08),
            FadeOut(self.titulo), FadeOut(self.rotulos),
            run_time=self.lapso("renace", 1.8, 0.6),
        )

    # ---------------------------------------------------------------- renace
    def renace(self):
        self.hasta("renace")
        halo, disco = self.sol
        self.play(Restore(halo), disco.animate.set_fill(SOL),
                  self.vivo.animate.set_stroke(opacity=1),
                  self.huellas.animate.set_stroke(opacity=0.35), run_time=0.8)
        self.vivo.add_updater(self.sigue_arco)
        self.sol.add_updater(self.sigue_sol)
        self.play(self.p.animate.set_value(1.5), rate_func=rate_functions.linear,
                  run_time=self.lapso("invicto", 4.0, 0.8))

        # "el Sol Invicto"
        self.hasta("invicto")
        self.vivo.clear_updaters()
        self.sol.clear_updaters()
        c = UP * 1.6
        self.play(self.sol.animate.scale(1.9).move_to(c), FadeOut(self.vivo),
                  FadeOut(self.huellas), run_time=0.8)
        rayos = VGroup()
        for i in range(16):
            a = i * PI / 8
            u = np.array([np.cos(a), np.sin(a), 0])
            v = np.array([-u[1], u[0], 0])
            punta = 2.9 if i % 2 == 0 else 2.2
            rayos.add(Polygon(u * 1.15 + v * 0.17, u * punta, u * 1.15 - v * 0.17, stroke_width=0,
                              fill_color=SOL if i % 2 == 0 else ORO, fill_opacity=0.95))
        rayos.shift(c)
        nombre = texto("SOL INVICTO", 60, SOL, weight=BOLD).move_to(UP * 5.7)
        self.play(LaggedStart(*[FadeIn(r, scale=0.4) for r in rayos], lag_ratio=0.06),
                  FadeIn(nombre, shift=UP * 0.2), run_time=self.lapso("vence", 1.6, 0.8))

        # "vuelve a vencer a la oscuridad"
        self.hasta("vence")
        self.play(self.cielo.animate.set_fill(ALBA), FadeOut(self.estrellas),
                  Rotate(rayos, PI / 8, about_point=c),
                  run_time=self.lapso("triunfo", 4.0, 0.8))

        self.hasta("triunfo")
        lema = texto("El triunfo de la luz", 50, WHITE, weight=BOLD).move_to(nombre)
        self.play(FadeOut(nombre, shift=UP * 0.2), FadeIn(lema, shift=UP * 0.2), run_time=0.6)
        self.play(Rotate(rayos, PI / 8, about_point=c),
                  run_time=self.lapso("cierre", 5.0, 0.6, antes=LIMPIAR))
        self.limpiar("cierre")

    # ---------------------------------------------------------------- amanecer
    def cierre(self):
        cielo = Rectangle(width=9.4, height=16.4, stroke_width=0, fill_color=BG,
                          fill_opacity=1).set_z_index(-10)
        luz = hacer_linea(8.4, SOL, 4)
        self.play(FadeIn(cielo), FadeIn(hacer_estrellas()), FadeIn(hacer_suelo()),
                  GrowFromCenter(luz), run_time=0.8)

        # "apenas unos segundos más de luz cada día"
        self.hasta("segundos")
        sol = hacer_sol(1.1).move_to([0, HORIZONTE - 2.7, 0])   # oculto tras el suelo
        self.add(sol)
        self.play(sol.animate.move_to([0, HORIZONTE + 0.1, 0]), cielo.animate.set_fill(ALBA),
                  rate_func=rate_functions.ease_in_out_sine,
                  run_time=self.lapso("salir", 12.0, 1.0))

        self.hasta("salir")
        frase = texto("La luz siempre vuelve a salir", 50, WHITE, weight=BOLD).move_to(UP * 3.2)
        self.play(FadeIn(frase, shift=UP * 0.2), run_time=0.9)
        self.hasta("fin", antes=COLA - 0.4)   # respira 0.4 s después de la voz
        self.borrar(0.4)

    # ---------------------------------------------------------------- outro
    def outro(self):
        """Solo el logo y la firma, en silencio (3 s)."""
        t = self.renderer.time
        outro_logo(self, codepunk=t + 0.95, fin=t + 3.0, sigue=False, arroba=False,
                   ritmo=0.6)
