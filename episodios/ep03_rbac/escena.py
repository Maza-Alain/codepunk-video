"""EP03 · RBAC I: Role + RoleBinding dentro de un namespace."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, Cross, FadeIn, FadeOut, GrowArrow,
    Indicate, LaggedStart, Scene, Text, VGroup, Write,
)

from k8sviz import (
    AMBER, GREEN, K8S_BLUE, MONO, MUTED, RED, WHITE,
    Chip, Namespace, comando, formato_vertical, paquete, peticion, titulo,
)

formato_vertical()


class Escena(Scene):
    def construct(self):
        # 1. Gancho
        t = titulo("¿Quién puede\nborrar Pods?", "RBAC en Kubernetes · 1/2").to_edge(UP, buff=0.8)
        self.play(Write(t[0]), FadeIn(t[1], shift=DOWN * 0.2))

        # 2. Namespace con ServiceAccount -> RoleBinding -> Role
        ns = Namespace("dev").move_to(UP * 1.0)
        c = ns.caja.get_center()
        sa = Chip("ServiceAccount", "ci-bot", AMBER, w=3.3).move_to(c + UP * 1.8 + LEFT * 2.25)
        rb = Chip("RoleBinding", "ci-bot-read", K8S_BLUE, w=3.3).move_to(c + UP * 1.8 + RIGHT * 2.25)
        role = Chip("Role", "pod-reader", GREEN, w=7.2, h=1.2).move_to(c + DOWN * 0.5)
        verbos = VGroup(*[Text(v, font=MONO, font_size=24, color=GREEN) for v in ("get", "list", "watch")])
        verbos.arrange(RIGHT, buff=0.5).next_to(role, DOWN, buff=0.3)
        recurso = Text("recurso: pods", font=MONO, font_size=22, color=MUTED).next_to(verbos, DOWN, buff=0.2)

        a1 = Arrow(sa.get_right(), rb.get_left(), buff=0.1, color=WHITE, stroke_width=5)
        a2 = Arrow(rb.get_bottom(), role.get_top() + RIGHT * 2, buff=0.1, color=WHITE, stroke_width=5)
        l1 = Text("subject", font=MONO, font_size=16, color=MUTED).next_to(a1, UP, buff=0.05)
        l2 = Text("roleRef", font=MONO, font_size=18, color=MUTED).next_to(a2, RIGHT, buff=0.1)

        self.play(Create(ns.caja), FadeIn(ns.etiqueta))
        self.play(FadeIn(sa, shift=UP * 0.2))
        self.play(GrowArrow(a1), FadeIn(l1), FadeIn(rb, shift=UP * 0.2))
        self.play(GrowArrow(a2), FadeIn(l2), FadeIn(role, shift=UP * 0.2))
        self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.2) for v in verbos], lag_ratio=0.3), FadeIn(recurso))

        # 3. El API server evalúa dos peticiones
        api = Chip("kube-apiserver", "authz: RBAC", K8S_BLUE, w=5, h=1.2).move_to(DOWN * 3.1)
        self.play(FadeIn(api, shift=UP * 0.2))

        r1, m1 = peticion("GET  /pods", True)
        VGroup(r1, m1).move_to(DOWN * 4.5)
        r2, m2 = peticion("DELETE /pods/web", False)
        VGroup(r2, m2).move_to(DOWN * 5.3)

        p = paquete(sa.get_bottom())
        self.play(FadeIn(p))
        self.play(p.animate.move_to(api.get_top()), run_time=1)
        self.play(FadeIn(r1), FadeIn(m1, scale=1.3), Indicate(verbos[0], color=GREEN))
        self.play(p.animate.move_to(sa.get_bottom()), run_time=0.4)
        self.play(p.animate.move_to(api.get_top()), run_time=1)
        x = Cross(role, stroke_color=RED, stroke_width=6, scale_factor=0.6)
        self.play(FadeIn(r2), FadeIn(m2, scale=1.3), Create(x))
        self.play(FadeOut(x), FadeOut(p))

        # 4. Cierre con el comando real
        cmd = comando(
            "kubectl auth can-i delete pods \\\n  --as=system:serviceaccount:dev:ci-bot",
            "no",
        ).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(cmd, shift=UP * 0.2))
        self.wait(1.5)
