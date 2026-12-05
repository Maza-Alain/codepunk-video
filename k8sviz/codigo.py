"""Tarjetas de código: YAML con texto negro y resaltado por línea, y terminal."""
from manim import (
    BOLD, DOWN, LEFT, RIGHT, AnimationGroup, FadeIn, Rectangle, RoundedRectangle,
    Text, VGroup,
)

from .estilo import CARD_BG, GREEN, INK, INK_MUTED, MONO, MUTED


class YamlCard(VGroup):
    """Bloque YAML sobre tarjeta clara.

    - Texto negro por defecto (comentarios '#' en gris).
    - card.linea(i): glifos de la línea i (para animarlos o recolorearlos).
    - card.resaltar([i, j], color): animación que marca esas líneas en color.
    """

    def __init__(self, codigo, font_size=20, ancho=8.2, padding=0.35, **kw):
        super().__init__(**kw)
        self.lineas_txt = codigo.strip("\n").split("\n")
        self.texto = Text("\n".join(self.lineas_txt), font=MONO, font_size=font_size,
                          color=INK, line_spacing=0.9)

        # Índices de glifos por línea (Text crea un glifo por carácter no-espacio)
        self._rangos, i = [], 0
        for linea in self.lineas_txt:
            n = sum(1 for ch in linea if not ch.isspace())
            self._rangos.append((i, i + n))
            i += n
        for idx, linea in enumerate(self.lineas_txt):
            if linea.strip().startswith("#"):
                self.linea(idx).set_color(INK_MUTED)

        alto = self.texto.height + 2 * padding
        self.fondo = RoundedRectangle(corner_radius=0.2, width=ancho, height=alto,
                                      fill_color=CARD_BG, fill_opacity=1, stroke_width=0)
        self.texto.move_to(self.fondo).align_to(self.fondo, LEFT).shift(padding * RIGHT)
        self.marcas = VGroup()
        self.add(self.fondo, self.marcas, self.texto)

    def linea(self, i):
        a, b = self._rangos[i]
        return VGroup(*self.texto.submobjects[a:b])

    def barra(self, i, color):
        """Rectángulo de resaltado detrás de la línea i."""
        g = self.linea(i)
        alto = self.texto.height / max(len(self.lineas_txt), 1) * 1.05
        r = Rectangle(width=self.fondo.width - 0.2, height=alto, stroke_width=0,
                      fill_color=color, fill_opacity=0.16)
        r.move_to(self.fondo).set_y(g.get_center()[1])
        return r

    def resaltar(self, indices, color):
        barras = VGroup(*[self.barra(i, color) for i in indices])
        self.marcas.add(barras)
        anims = [FadeIn(barras)]
        for i in indices:
            anims.append(self.linea(i).animate.set_color(color))
        return AnimationGroup(*anims)

    def apagar(self):
        """Quita todos los resaltados (texto vuelve a negro)."""
        anims = [m.animate.set_fill(opacity=0) for m in self.marcas]
        for idx, linea in enumerate(self.lineas_txt):
            c = INK_MUTED if linea.strip().startswith("#") else INK
            anims.append(self.linea(idx).animate.set_color(c))
        return AnimationGroup(*anims)


class Terminal(VGroup):
    """Terminal oscura con prompt, comando y salida."""

    def __init__(self, cmd, salida="", color_salida=GREEN, ancho=8.2, font_size=20,
                 salida_size=None, t2c=None, **kw):
        super().__init__(**kw)
        # t2c: colorea fragmentos del comando, ej. {"-n dev": GREEN}
        self.cmd = Text("$ " + cmd, font=MONO, font_size=font_size, color="#E6EAF2",
                        line_spacing=0.9, t2c=t2c or {})
        partes = [self.cmd]
        if salida:
            self.salida = Text(salida, font=MONO, weight=BOLD, font_size=salida_size or font_size + 4,
                               color=color_salida, line_spacing=0.9)
            partes.append(self.salida)
        cuerpo = VGroup(*partes).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        self.fondo = RoundedRectangle(corner_radius=0.2, width=ancho, height=cuerpo.height + 0.7,
                                      fill_color="#05070C", fill_opacity=1,
                                      stroke_color=MUTED, stroke_width=2)
        cuerpo.move_to(self.fondo).align_to(self.fondo, LEFT).shift(0.35 * RIGHT)
        self.add(self.fondo, cuerpo)

