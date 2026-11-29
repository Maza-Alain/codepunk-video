"""EP03 · RBAC I: la regla, Role + RoleBinding y por qué RBAC es aditivo."""
from manim import (
    BOLD, DOWN, LEFT, PI, RIGHT, UP, Arrow, CurvedArrow, FadeIn, FadeOut, Line,
    ReplacementTransform, RoundedRectangle, Scene, Text, TransformFromCopy, VGroup, Write,
)

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_BLUE, HL_GREEN, K8S_BLUE, MONO,
    MUTED, RED, WHITE, Chip, Terminal, YamlCard, formato_vertical, paquete, peticion,
)

formato_vertical()

ROLE_YAML = """
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
  namespace: dev
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list", "watch"]
"""

BINDING_YAML = """
kind: RoleBinding
metadata:
  name: ci-bot-read
  namespace: dev
subjects:
- kind: ServiceAccount
  name: ci-bot
  namespace: dev
roleRef:
  kind: Role
  name: pod-reader
  apiGroup: rbac.authorization.k8s.io
"""


def seccion(n, texto):
    """Etiqueta de fase arriba de la pantalla."""
    num = Text(f"{n}", font=FONT, weight=BOLD, font_size=30, color=K8S_BLUE)
    t = Text(texto, font=FONT, weight=BOLD, font_size=34, color=WHITE)
    return VGroup(num, t).arrange(RIGHT, buff=0.25).to_edge(UP, buff=0.7).to_edge(LEFT, buff=0.5)


def nota(texto, color=WHITE, size=28):
    return Text(texto, font=FONT, font_size=size, color=color, line_spacing=0.9)


class Escena(Scene):
    def limpiar(self):
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)

    def construct(self):
        self.gancho()        # 0–4 s
        self.la_regla()      # 4–18 s
        self.el_binding()    # 18–30 s
        self.evaluacion()    # 30–42 s
        self.aditivo()       # 42–54 s
        self.cierre()        # 54–65 s

    # ---------------------------------------------------------------- 0
    def gancho(self):
        l1 = Text("RBAC no tiene", font=FONT, weight=BOLD, font_size=64)
        deny = Text("deny", font=MONO, weight=BOLD, font_size=80, color=RED)
        sub = nota("Solo existe permitir.", GREEN, 36)
        g = VGroup(l1, deny, sub).arrange(DOWN, buff=0.4).move_to(UP * 0.5)
        tachado = Line(deny.get_left() + LEFT * 0.2, deny.get_right() + RIGHT * 0.2,
                       color=RED, stroke_width=10)
        self.play(Write(l1), FadeIn(deny, scale=1.3))
        self.play(FadeIn(tachado), run_time=0.4)
        self.play(FadeIn(sub, shift=UP * 0.2))
        self.wait(1.5)
        self.limpiar()

    # ---------------------------------------------------------------- 1
    def la_regla(self):
        sec = seccion(1, "La regla")
        role = YamlCard(ROLE_YAML, font_size=22).move_to(UP * 2.6)
        self.play(FadeIn(sec), FadeIn(role, shift=UP * 0.3))
        self.wait(1)

        # apiGroups
        ann1 = VGroup(
            nota('""  →  core: pods, services, configmaps', AMBER),
            nota('"apps"  →  deployments', AMBER),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([6], HL_AMBER), FadeIn(ann1, shift=UP * 0.2))
        self.wait(3)

        # resources
        ann2 = nota("¿Sobre qué recurso?  →  pods", AMBER).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([7], HL_AMBER), ReplacementTransform(ann1, ann2))
        self.wait(2)

        # verbs
        verbos = VGroup(*[
            Text(v, font=MONO, weight=BOLD, font_size=34, color=GREEN) for v in ("get", "list", "watch")
        ]).arrange(RIGHT, buff=0.6)
        ann3 = VGroup(nota("¿Qué acciones?", GREEN), verbos).arrange(DOWN, buff=0.3).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([8], HL_GREEN), ReplacementTransform(ann2, ann3))
        self.wait(3)
        self.play(FadeOut(ann3), FadeOut(sec))
        self.role = role  # se reutiliza en la fase 2

    # ---------------------------------------------------------------- 2
    def el_binding(self):
        role = self.role
        sec = seccion(2, "Quién la usa")
        self.play(FadeIn(sec), role.apagar())
        self.play(role.animate.scale(0.75).move_to(UP * 4.4 + LEFT * 0.35))
        # Role = permisos dentro de UN namespace
        self.play(role.resaltar([1, 4], HL_BLUE))
        self.wait(1.5)

        rb = YamlCard(BINDING_YAML, font_size=22).scale(0.75).next_to(role, DOWN, buff=0.45)
        self.play(FadeIn(rb, shift=UP * 0.3))

        # roleRef -> Role (mismo nombre: pod-reader)
        self.play(rb.resaltar([8, 9, 10], HL_GREEN), role.resaltar([3], HL_GREEN))
        x = rb.fondo.get_right()[0] + 0.05
        flecha = CurvedArrow(
            [x, rb.linea(10).get_center()[1], 0],
            [x, role.linea(3).get_center()[1], 0],
            angle=PI / 3, color=GREEN, stroke_width=5,
        )
        self.play(FadeIn(flecha))
        self.wait(1.5)

        # subjects -> ServiceAccount
        sa = Chip("ServiceAccount", "ci-bot", AMBER, w=4.2).next_to(rb, DOWN, buff=0.9)
        a = Arrow(rb.fondo.get_bottom(), sa.get_top(), buff=0.08, color=AMBER, stroke_width=5)
        self.play(rb.resaltar([4, 5, 6, 7], HL_AMBER))
        self.play(FadeIn(a), FadeIn(sa, shift=UP * 0.2))
        self.wait(2.5)
        self.limpiar()

    # ---------------------------------------------------------------- 3
    def evaluacion(self):
        sec = seccion(3, "El API server decide")
        sa = Chip("ServiceAccount", "ci-bot", AMBER, w=3.6).move_to(UP * 4.4 + LEFT * 2.2)
        role = Chip("Role", "get · list · watch", GREEN, w=3.6).move_to(UP * 4.4 + RIGHT * 2.2)
        enlace = Arrow(sa.get_right(), role.get_left(), buff=0.1, color=WHITE, stroke_width=4)
        api = Chip("kube-apiserver", "authz: RBAC", K8S_BLUE, w=5, h=1.2).move_to(UP * 1.4)
        self.play(FadeIn(sec), FadeIn(sa), FadeIn(enlace), FadeIn(role))
        self.play(FadeIn(api, shift=UP * 0.2))

        r1, m1 = peticion("GET    /pods", True)
        VGroup(r1, m1).move_to(DOWN * 0.6)
        r2, m2 = peticion("DELETE /pods/web", False)
        VGroup(r2, m2).move_to(DOWN * 1.6)

        p = paquete(sa.get_bottom())
        self.play(FadeIn(p))
        self.play(p.animate.move_to(api.get_top()), run_time=0.9)
        self.play(FadeIn(r1), FadeIn(m1, scale=1.3))
        self.play(p.animate.move_to(sa.get_bottom()), run_time=0.3)
        self.play(p.animate.move_to(api.get_top()), run_time=0.9)
        self.play(FadeIn(r2), FadeIn(m2, scale=1.3), FadeOut(p))

        msg = VGroup(
            nota("No está prohibido.", MUTED, 34),
            nota("Nadie lo permitió.", WHITE, 40),
        ).arrange(DOWN, buff=0.3).move_to(DOWN * 4.6)
        self.play(FadeIn(msg[0], shift=UP * 0.2))
        self.play(FadeIn(msg[1], shift=UP * 0.2))
        self.wait(2.5)
        self.limpiar()

    # ---------------------------------------------------------------- 4
    def aditivo(self):
        sec = seccion(4, "RBAC es aditivo")
        a = YamlCard('# Role: pod-reader\nverbs: ["get", "list", "watch"]', font_size=22).move_to(UP * 4.6)
        mas = Text("+", font=FONT, weight=BOLD, font_size=56).move_to(UP * 3.1)
        b = YamlCard('# Role: pod-deleter (otro RoleBinding)\nverbs: ["delete"]', font_size=22).move_to(UP * 1.6)
        self.play(FadeIn(sec), FadeIn(a, shift=UP * 0.2))
        self.play(a.resaltar([1], HL_GREEN))
        self.play(FadeIn(mas), FadeIn(b, shift=UP * 0.2))
        self.play(b.resaltar([1], HL_BLUE))

        igual = Text("=", font=FONT, weight=BOLD, font_size=56).move_to(DOWN * 0.1)
        efectivos = VGroup(
            *[Text(v, font=MONO, weight=BOLD, font_size=32, color=GREEN) for v in ("get", "list", "watch")],
            Text("delete", font=MONO, weight=BOLD, font_size=32, color=K8S_BLUE),
        ).arrange(RIGHT, buff=0.45)
        caja = RoundedRectangle(corner_radius=0.2, width=8.2, height=1.5, stroke_color=GREEN,
                                stroke_width=4, fill_color=GREEN, fill_opacity=0.12)
        etiqueta = nota("permisos efectivos de ci-bot", MUTED, 24)
        bloque = VGroup(caja, efectivos.move_to(caja)).move_to(DOWN * 1.8)
        etiqueta.next_to(bloque, UP, buff=0.12)
        self.play(FadeIn(igual), FadeIn(caja), FadeIn(etiqueta))
        self.play(TransformFromCopy(a.linea(1), efectivos[:3]),
                  TransformFromCopy(b.linea(1), efectivos[3]), run_time=1.2)

        r, m = peticion("DELETE /pods/web", True)
        VGroup(r, m).move_to(DOWN * 3.8)
        self.play(FadeIn(r), FadeIn(m, scale=1.3))
        lema = nota("Los permisos se suman. Nunca restan.", WHITE, 32).move_to(DOWN * 5.6)
        self.play(FadeIn(lema, shift=UP * 0.2))
        self.wait(2.5)
        self.limpiar()

    # ---------------------------------------------------------------- 5
    def cierre(self):
        sec = seccion(5, "Compruébalo")
        term = Terminal(
            "kubectl auth can-i delete pods \\\n    --as=system:serviceaccount:dev:ci-bot",
            "yes",
        ).move_to(UP * 3.2)
        self.play(FadeIn(sec), FadeIn(term.fondo), Write(term.cmd), run_time=1.5)
        self.play(FadeIn(term.salida, scale=1.4))
        self.wait(2)

        teaser = VGroup(
            nota("Parte 2", K8S_BLUE, 30),
            Text("ClusterRole y el combo\nRoleBinding + ClusterRole", font=FONT, weight=BOLD,
                 font_size=40, line_spacing=0.9),
        ).arrange(DOWN, buff=0.3).move_to(DOWN * 1.6)
        handle = Text("@codepunk", font=MONO, weight=BOLD, font_size=36, color=AMBER).move_to(DOWN * 5.8)
        self.play(FadeIn(teaser, shift=UP * 0.2))
        self.play(FadeIn(handle))
        self.wait(3)
