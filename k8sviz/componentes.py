"""Componentes reutilizables para escenas de Kubernetes."""
from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP,
    Dot, DashedVMobject, RegularPolygon, RoundedRectangle, Text, VGroup,
)

from .estilo import AMBER, FONT, GREEN, K8S_BLUE, MONO, MUTED, RED, WHITE


class Chip(VGroup):
    """Caja con título y subtítulo: base para cualquier recurso de K8s."""

    def __init__(self, titulo, sub="", color=K8S_BLUE, w=3.4, h=1.3, **kw):
        super().__init__(**kw)
        self.caja = RoundedRectangle(
            corner_radius=0.2, width=w, height=h,
            stroke_color=color, stroke_width=4,
            fill_color=color, fill_opacity=0.12,
        )
        self.titulo = Text(titulo, font=FONT, weight=BOLD, font_size=26, color=WHITE)
        textos = [self.titulo]
        if sub:
            self.sub = Text(sub, font=MONO, font_size=20, color=color)
            textos.append(self.sub)
        VGroup(*textos).arrange(DOWN, buff=0.12).move_to(self.caja)
        self.add(self.caja, *textos)


class Pod(VGroup):
    """Pod como hexágono (guiño al logo de K8s)."""

    def __init__(self, nombre, color=K8S_BLUE, radio=0.7, **kw):
        super().__init__(**kw)
        self.hex = RegularPolygon(6, radius=radio, stroke_color=color, stroke_width=4,
                                  fill_color=color, fill_opacity=0.15)
        self.nombre = Text(nombre, font=MONO, font_size=20, color=WHITE).next_to(self.hex, DOWN, buff=0.15)
        self.add(self.hex, self.nombre)


class Namespace(VGroup):
    """Caja punteada con etiqueta 'namespace: <nombre>'."""

    def __init__(self, nombre, w=8.2, h=5.6, **kw):
        super().__init__(**kw)
        self.caja = DashedVMobject(
            RoundedRectangle(corner_radius=0.3, width=w, height=h, stroke_color=MUTED, stroke_width=3),
            num_dashes=60,
        )
        self.etiqueta = Text(f"namespace: {nombre}", font=MONO, font_size=22, color=MUTED)
        self.etiqueta.next_to(self.caja, UP, buff=0.12).align_to(self.caja, LEFT)
        self.add(self.caja, self.etiqueta)


class Node(Chip):
    """Nodo del cluster (caja grande sin relleno fuerte)."""

    def __init__(self, nombre, w=4, h=3, **kw):
        super().__init__("Node", nombre, color=MUTED, w=w, h=h, **kw)
        self.titulo.next_to(self.caja.get_top(), DOWN, buff=0.2)
        if hasattr(self, "sub"):
            self.sub.next_to(self.titulo, DOWN, buff=0.08)


def paquete(posicion, color=AMBER):
    """Punto que viaja entre componentes (petición, paquete de red)."""
    return Dot(posicion, radius=0.12, color=color)


def peticion(texto, permitido):
    """Fila 'VERBO /recurso  ✓ permitido | ✗ 403 Forbidden'."""
    req = Text(texto, font=MONO, font_size=26, color=WHITE)
    marca = Text(
        "✓ permitido" if permitido else "✗ 403 Forbidden",
        font=FONT, weight=BOLD, font_size=28, color=GREEN if permitido else RED,
    )
    VGroup(req, marca).arrange(RIGHT, buff=0.5)
    return req, marca


def comando(cmd, salida=None, color_salida=RED):
    """Bloque de terminal con el comando real de cierre."""
    c = Text(cmd, font=MONO, font_size=20, color=MUTED, line_spacing=0.8)
    if salida is None:
        return VGroup(c)
    s = Text(salida, font=MONO, weight=BOLD, font_size=24, color=color_salida)
    return VGroup(c, s).arrange(DOWN, buff=0.15, aligned_edge=LEFT)


def titulo(texto, etiqueta=""):
    """Gancho principal + etiqueta de serie."""
    t = Text(texto, font=FONT, weight=BOLD, font_size=64, line_spacing=0.9)
    if not etiqueta:
        return VGroup(t)
    e = Text(etiqueta, font=FONT, font_size=26, color=K8S_BLUE).next_to(t, DOWN, buff=0.3)
    return VGroup(t, e)
