"""EP03 · RBAC I: la regla, Role + RoleBinding y por qué RBAC es aditivo."""
import os

from manim import (
    BOLD, DOWN, LEFT, PI, RIGHT, UP, Arrow, CurvedArrow, FadeIn, FadeOut, Line,
    ReplacementTransform, RoundedRectangle, Scene, Text, TransformFromCopy, VGroup, Write,
)

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_BLUE, HL_GREEN, K8S_BLUE, MONO,
    MUTED, RED, WHITE, Chip, Terminal, YamlCard, formato_vertical, paquete, peticion,
)

formato_vertical()

# Voz (ElevenLabs, 60.7 s). Fuera de git: audio/ep03_rbac/voz.wav o voz.mp3.
VOZ = next((f for f in ("audio/ep03_rbac/voz.wav", "audio/ep03_rbac/voz.mp3") if os.path.exists(f)), None)

# Segundo (absoluto) en que empieza cada frase de la narración, medido con
# ffmpeg silencedetect sobre la voz. Si cambia el audio, solo se actualiza esto.
T = {
    "gancho": 0.00,         # En el RBAC de Kubernetes no existe "denegar".
    "solo_permitir": 4.36,  # Solo existe "permitir".
    "regla": 6.58,          # Todo empieza con una rule:
    "api_group": 8.47,      # la cual indica qué API group,
    "recursos": 10.86,      # qué recursos y qué verbos afectará.
    "verbos": 12.06,
    "core": 13.68,          # Las comillas vacías son el grupo core: pods, services, configmaps.
    "apps": 18.99,          # Mientras que "apps" es para deployments.
    "binding": 21.62,       # Esa rule vive en un Role, que da permisos dentro de un namespace.
    "rolebinding": 26.18,   # El RoleBinding se la asigna a alguien,
    "sa": 28.98,            # por ejemplo al ServiceAccount de un pipeline.
    "evaluacion": 31.57,    # En este ejemplo, si la service account llamada ci-bot pide la lista de Pods:
    "permitido": 37.33,     # ¡permitido!
    "borrar": 38.39,        # ¿Borrar uno? ¡403!
    "no_prohibido": 41.04,  # No porque algo lo prohíba,
    "nadie": 42.84,         # sino porque nadie lo permitió.
    "aditivo": 44.93,       # ¿Y si le asigno otro Role con delete?
    "se_suman": 47.25,      # ¡Los permisos se suman!
    "nunca_resta": 49.15,   # RBAC es aditivo: nunca resta.
    "cierre": 52.49,        # Compruébalo sin romper nada con este comando de quiubcitiel.
    "outro": 56.69,         # ¡Siguenos para mas contenido educativo como este!
    "codepunk": 59.86,      # CodePunk
    "fin": 61.40,           # la voz termina en 60.7 s; después va la animación del logo
}
LIMPIAR = 0.5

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
    def hasta(self, marca, antes=0.0):
        """Espera hasta el segundo T[marca] - antes del audio (no acumula errores)."""
        dt = T[marca] - antes - self.renderer.time
        if dt > 1 / 60:
            self.wait(dt)

    def limpiar(self, siguiente):
        """Limpia la pantalla y termina justo cuando empieza la frase `siguiente`."""
        self.hasta(siguiente, antes=LIMPIAR)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=LIMPIAR)

    def construct(self):
        if VOZ:
            self.add_sound(VOZ)
        self.gancho()        # 0.0–6.6 s
        self.la_regla()      # 6.6–21.6 s
        self.el_binding()    # 21.6–31.6 s
        self.evaluacion()    # 31.6–44.9 s
        self.aditivo()       # 44.9–52.5 s
        self.cierre()        # 52.5–56.7 s
        self.outro()         # 56.7–61.4 s (+ animación del logo)

    # ---------------------------------------------------------------- 0
    def gancho(self):
        l1 = Text("RBAC no tiene", font=FONT, weight=BOLD, font_size=64)
        deny = Text("deny", font=MONO, weight=BOLD, font_size=80, color=RED)
        sub = nota("Solo existe permitir.", GREEN, 36)
        g = VGroup(l1, deny, sub).arrange(DOWN, buff=0.4).move_to(UP * 0.5)
        tachado = Line(deny.get_left() + LEFT * 0.2, deny.get_right() + RIGHT * 0.2,
                       color=RED, stroke_width=10)
        self.play(Write(l1), FadeIn(deny, scale=1.3))
        self.hasta("solo_permitir", antes=1.3)  # al decir "denegar"
        self.play(FadeIn(tachado), run_time=0.4)
        self.hasta("solo_permitir")
        self.play(FadeIn(sub, shift=UP * 0.2))
        self.limpiar("regla")

    # ---------------------------------------------------------------- 1
    def la_regla(self):
        sec = seccion(1, "La regla")
        role = YamlCard(ROLE_YAML, font_size=22).move_to(UP * 2.6)
        self.play(FadeIn(sec), FadeIn(role, shift=UP * 0.3))

        # apiGroups
        self.hasta("api_group")
        ann_api = nota("¿Qué API group?", AMBER).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([6], HL_AMBER), FadeIn(ann_api, shift=UP * 0.2))

        # resources
        self.hasta("recursos")
        ann2 = nota("¿Sobre qué recurso?  →  pods", AMBER).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([7], HL_AMBER), ReplacementTransform(ann_api, ann2))

        # verbs
        self.hasta("verbos")
        verbos = VGroup(*[
            Text(v, font=MONO, weight=BOLD, font_size=34, color=GREEN) for v in ("get", "list", "watch")
        ]).arrange(RIGHT, buff=0.6)
        ann3 = VGroup(nota("¿Qué acciones?", GREEN), verbos).arrange(DOWN, buff=0.3).next_to(role, DOWN, buff=0.7)
        self.play(role.resaltar([8], HL_GREEN), ReplacementTransform(ann2, ann3))

        # "" = core / "apps" = deployments
        self.hasta("core")
        core = nota('""  →  core: pods, services, configmaps', AMBER)
        apps = nota('"apps"  →  deployments', AMBER)
        VGroup(core, apps).arrange(DOWN, buff=0.25, aligned_edge=LEFT).next_to(role, DOWN, buff=0.7)
        self.play(ReplacementTransform(ann3, core))
        self.hasta("apps")
        self.play(FadeIn(apps, shift=UP * 0.2))

        self.hasta("binding", antes=LIMPIAR)
        self.play(FadeOut(core), FadeOut(apps), FadeOut(sec), run_time=LIMPIAR)
        self.role = role  # se reutiliza en la fase 2

    # ---------------------------------------------------------------- 2
    def el_binding(self):
        role = self.role
        sec = seccion(2, "Quién la usa")
        self.play(FadeIn(sec), role.apagar())
        self.play(role.animate.scale(0.75).move_to(UP * 4.4 + LEFT * 0.35), run_time=0.8)
        # Role = permisos dentro de UN namespace
        self.play(role.resaltar([1, 4], HL_BLUE), run_time=0.8)

        self.hasta("rolebinding")
        rb = YamlCard(BINDING_YAML, font_size=22).scale(0.75).next_to(role, DOWN, buff=0.45)
        self.play(FadeIn(rb, shift=UP * 0.3), run_time=0.8)

        # roleRef -> Role (mismo nombre: pod-reader)
        self.play(rb.resaltar([8, 9, 10], HL_GREEN), role.resaltar([3], HL_GREEN), run_time=0.8)
        x = rb.fondo.get_right()[0] + 0.05
        flecha = CurvedArrow(
            [x, rb.linea(10).get_center()[1], 0],
            [x, role.linea(3).get_center()[1], 0],
            angle=PI / 3, color=GREEN, stroke_width=5,
        )
        self.play(FadeIn(flecha), run_time=0.6)

        # subjects -> ServiceAccount
        self.hasta("sa")
        sa = Chip("ServiceAccount", "ci-bot", AMBER, w=4.2).next_to(rb, DOWN, buff=0.9)
        a = Arrow(rb.fondo.get_bottom(), sa.get_top(), buff=0.08, color=AMBER, stroke_width=5)
        self.play(rb.resaltar([4, 5, 6, 7], HL_AMBER), run_time=0.6)
        self.play(FadeIn(a), FadeIn(sa, shift=UP * 0.2), run_time=0.8)
        self.limpiar("evaluacion")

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

        # "...pide la lista de Pods:"
        p = paquete(sa.get_bottom())
        self.hasta("permitido", antes=2.3)
        self.play(FadeIn(p), run_time=0.5)
        self.play(p.animate.move_to(api.get_top()), run_time=1.2)
        self.play(FadeIn(r1), run_time=0.5)
        self.hasta("permitido")
        self.play(FadeIn(m1, scale=1.3), run_time=0.6)

        # "¿Borrar uno? ¡403!"
        self.play(p.animate.move_to(sa.get_bottom()), run_time=0.3)
        self.hasta("borrar")
        self.play(p.animate.move_to(api.get_top()), run_time=0.9)
        self.play(FadeIn(r2), run_time=0.4)
        self.play(FadeIn(m2, scale=1.3), FadeOut(p), run_time=0.6)

        msg = VGroup(
            nota("No está prohibido.", MUTED, 34),
            nota("Nadie lo permitió.", WHITE, 40),
        ).arrange(DOWN, buff=0.3).move_to(DOWN * 4.6)
        self.hasta("no_prohibido")
        self.play(FadeIn(msg[0], shift=UP * 0.2), run_time=0.8)
        self.hasta("nadie")
        self.play(FadeIn(msg[1], shift=UP * 0.2), run_time=0.8)
        self.limpiar("aditivo")

    # ---------------------------------------------------------------- 4
    def aditivo(self):
        sec = seccion(4, "RBAC es aditivo")
        a = YamlCard('# Role: pod-reader\nverbs: ["get", "list", "watch"]', font_size=22).move_to(UP * 4.6)
        mas = Text("+", font=FONT, weight=BOLD, font_size=56).move_to(UP * 3.1)
        b = YamlCard('# Role: pod-deleter (otro RoleBinding)\nverbs: ["delete"]', font_size=22).move_to(UP * 1.6)
        self.play(FadeIn(sec), FadeIn(a, shift=UP * 0.2), run_time=0.6)
        self.play(a.resaltar([1], HL_GREEN), FadeIn(mas), FadeIn(b, shift=UP * 0.2), run_time=0.6)
        self.play(b.resaltar([1], HL_BLUE), run_time=0.5)  # "...con delete?"

        # "¡Los permisos se suman!"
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
        self.hasta("se_suman")
        self.play(FadeIn(igual), FadeIn(caja), FadeIn(etiqueta), run_time=0.5)
        self.play(TransformFromCopy(a.linea(1), efectivos[:3]),
                  TransformFromCopy(b.linea(1), efectivos[3]), run_time=1.0)

        r, m = peticion("DELETE /pods/web", True)
        VGroup(r, m).move_to(DOWN * 3.8)
        self.play(FadeIn(r), FadeIn(m, scale=1.3), run_time=0.4)

        # "RBAC es aditivo: nunca resta."
        lema = nota("Los permisos se suman. Nunca restan.", WHITE, 32).move_to(DOWN * 5.6)
        self.hasta("nunca_resta")
        self.play(FadeIn(lema, shift=UP * 0.2), run_time=0.7)
        self.limpiar("cierre")

    # ---------------------------------------------------------------- 5
    def cierre(self):
        sec = seccion(5, "Compruébalo")
        term = Terminal(
            "kubectl auth can-i delete pods \\\n    --as=system:serviceaccount:dev:ci-bot",
            "yes",
        ).move_to(UP * 3.2)
        self.play(FadeIn(sec), FadeIn(term.fondo), Write(term.cmd), run_time=1.5)
        self.play(FadeIn(term.salida, scale=1.4), run_time=0.6)
        self.limpiar("outro")

    # ---------------------------------------------------------------- outro
    def outro(self):
        sigue = nota("Síguenos para más", WHITE, 44).move_to(UP * 0.6)
        handle = Text("@codepunk", font=MONO, weight=BOLD, font_size=44, color=AMBER).move_to(DOWN * 0.6)
        self.play(FadeIn(sigue, shift=UP * 0.2), run_time=0.6)
        # Aquí entrará la animación del logo de CodePunk (al decir "CodePunk").
        self.hasta("codepunk")
        self.play(FadeIn(handle, scale=1.2), run_time=0.5)
        self.hasta("fin")
