"""EP03 · Portada (imagen fija 1080x1920) con el estilo de la escena.

Render:  manim -s -qh episodios/ep03_rbac/portada.py Portada --media_dir media/ep03_rbac
Todo lo importante queda dentro del recorte 3:4 que usa la cuadrícula del perfil
(y entre -6 y 6).
"""
from manim import BOLD, DOWN, LEFT, RIGHT, UP, Line, RoundedRectangle, Scene, Text, VGroup

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_GREEN, K8S_BLUE, MONO, MUTED, RED, WHITE,
    YamlCard, formato_vertical,
)
from k8sviz.outro import HANDLE, logo_codepunk

formato_vertical()

YAML = """
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list", "watch"]
"""


def marcar(card, i, color):
    """Resaltado fijo (sin animación) de la línea i."""
    card.marcas.add(card.barra(i, color))
    card.linea(i).set_color(color)


class Portada(Scene):
    def construct(self):
        # Etiqueta de la serie
        tag_txt = Text("SEGURIDAD EN KUBERNETES · EP03", font=FONT, weight=BOLD,
                       font_size=26, color=K8S_BLUE)
        tag = VGroup(
            RoundedRectangle(corner_radius=0.28, width=tag_txt.width + 0.7, height=0.62,
                             stroke_color=K8S_BLUE, stroke_width=3, fill_opacity=0),
            tag_txt,
        ).move_to(UP * 5.0)

        # Gancho
        l1 = Text("RBAC no tiene", font=FONT, weight=BOLD, font_size=76, color=WHITE)
        deny = Text("deny", font=MONO, weight=BOLD, font_size=130, color=RED)
        tachado = Line(deny.get_left() + LEFT * 0.25, deny.get_right() + RIGHT * 0.25,
                       color=RED, stroke_width=14)
        deny_g = VGroup(deny, tachado)
        sub = Text("Solo existe permitir.", font=FONT, weight=BOLD, font_size=48, color=GREEN)
        gancho = VGroup(l1, deny_g, sub).arrange(DOWN, buff=0.45).move_to(UP * 1.9)
        tachado.move_to(deny)

        # Tarjeta YAML con la regla
        card = YamlCard(YAML, font_size=24, ancho=7.8).move_to(DOWN * 2.3)
        marcar(card, 2, HL_AMBER)
        marcar(card, 3, HL_GREEN)
        tema = Text("RBAC I · Role, RoleBinding y permisos aditivos", font=FONT,
                    font_size=26, color=MUTED).next_to(card, DOWN, buff=0.35)

        # Firma
        logo, icono, _, _ = logo_codepunk()
        icono = icono.copy().scale_to_fit_height(0.6)
        firma = VGroup(
            icono,
            Text(HANDLE, font=MONO, font_size=30, color=AMBER),
        ).arrange(RIGHT, buff=0.25).move_to(DOWN * 5.3)

        self.add(tag, gancho, card, tema, firma)
