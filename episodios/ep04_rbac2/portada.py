"""EP04 · Portada (imagen fija 1080x1920) con el estilo de la escena.

Render:  manim -s -qh episodios/ep04_rbac2/portada.py Portada --media_dir media/ep04_rbac2
Todo lo importante queda dentro del recorte 3:4 de la cuadrícula del perfil
(y entre -6 y 6).
"""
from manim import BOLD, DOWN, RIGHT, UP, RoundedRectangle, Scene, Text, VGroup

from k8sviz import (
    AMBER, FONT, GREEN, HL_BLUE, HL_GREEN, K8S_BLUE, MONO, MUTED, WHITE,
    YamlCard, formato_vertical,
)
from k8sviz.outro import HANDLE, logo_codepunk

formato_vertical()

YAML = """
kind: RoleBinding
metadata:
  namespace: dev
roleRef:
  kind: ClusterRole
  name: view
"""


def marcar(card, i, color):
    """Resaltado fijo (sin animación) de la línea i."""
    card.marcas.add(card.barra(i, color))
    card.linea(i).set_color(color)


class Portada(Scene):
    def construct(self):
        # Etiqueta de la serie
        tag_txt = Text("SEGURIDAD EN KUBERNETES · EP04", font=FONT, weight=BOLD,
                       font_size=26, color=K8S_BLUE)
        tag = VGroup(
            RoundedRectangle(corner_radius=0.28, width=tag_txt.width + 0.7, height=0.62,
                             stroke_color=K8S_BLUE, stroke_width=3, fill_opacity=0),
            tag_txt,
        ).move_to(UP * 5.0)

        # Gancho
        cr = Text("ClusterRole", font=MONO, weight=BOLD, font_size=84, color=K8S_BLUE)
        pregunta = Text("¿todo el cluster?", font=FONT, weight=BOLD, font_size=68, color=WHITE)
        sub = Text("No siempre: el binding decide.", font=FONT, weight=BOLD,
                   font_size=40, color=GREEN)
        gancho = VGroup(cr, pregunta, sub).arrange(DOWN, buff=0.45).move_to(UP * 2.0)
        for m in (cr, pregunta, sub):  # margen lateral mínimo
            if m.width > 7.8:
                m.scale_to_fit_width(7.8)

        # Tarjeta YAML: RoleBinding que apunta a un ClusterRole
        card = YamlCard(YAML, font_size=24, ancho=7.8).move_to(DOWN * 2.3)
        marcar(card, 0, HL_BLUE)
        marcar(card, 2, HL_BLUE)
        for i in (3, 4, 5):
            marcar(card, i, HL_GREEN)
        tema = Text("RBAC II · Role vs ClusterRole y sus bindings", font=FONT,
                    font_size=26, color=MUTED).next_to(card, DOWN, buff=0.35)

        # Firma
        _, icono, _, _ = logo_codepunk()
        icono = icono.copy().scale_to_fit_height(0.6)
        firma = VGroup(
            icono,
            Text(HANDLE, font=MONO, font_size=30, color=AMBER),
        ).arrange(RIGHT, buff=0.25).move_to(DOWN * 5.3)

        self.add(tag, gancho, card, tema, firma)
