"""EP06 · ServiceAccounts: la SA por defecto, el token montado, el token proyectado,
automountServiceAccountToken y token + RBAC."""

from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP, Arrow, FadeIn, FadeOut, Indicate, Line, Rectangle,
    ReplacementTransform, RoundedRectangle, Scene, Text, VGroup, Write,
)

# Revisión estática: si en la preview algo queda bajo y = -5.5 (zona de la UI de
# Instagram), sube el bloque o reduce el buff correspondiente.

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_BLUE, K8S_BLUE, MONO, MUTED, RED, WHITE,
    Chip, Pod, Terminal, YamlCard, cargar_tiempos, formato_vertical, outro_logo,
)

formato_vertical()

# Segundo (absoluto) en que empieza cada marca de narracion.txt. ESTIMADOS
# (~2.5 palabras/s) para poder hacer preview sin voz; `make voz` genera
# audio/ep06_serviceaccounts/tiempos.json y cargar_tiempos() los reemplaza.
T_ESTIMADO = {
    "gancho": 0.00,        # Tu Pod tiene una credencial para hablar con el API,
    "nunca": 3.60,         #   aunque nunca se la diste.
    "sa_default": 6.20,    # Todo Pod corre bajo una ServiceAccount.
    "default": 8.80,       # Si no indicas una, usa la llamada default.
    "monta": 12.00,        # Y Kubernetes monta su token dentro del contenedor,
    "ruta": 15.20,         #   en esta ruta.
    "archivos": 17.20,     # Ahí hay tres archivos:
    "f_token": 19.00,      #   el token, para autenticarse con el API;
    "f_ca": 21.80,         #   el certificado del cluster, para confiar en él;
    "f_ns": 25.00,         #   y el namespace del Pod.
    "proyectado": 27.60,   # Ese token no es un Secret fijo:
    "caduca": 30.40,       #   caduca y Kubernetes lo renueva solo.
    "automount": 33.40,    # Si tu Pod no habla con el API, no necesita esa credencial.
    "af_false": 38.20,     # Con automountServiceAccountToken en false, el token no se monta.
    "af_porque": 42.60,    # Así, si alguien entra al contenedor, no encuentra nada que robar.
    "rbac": 47.60,         # El token es la credencial;
    "rbac_decide": 49.60,  #   RBAC decide qué puede hacer con ella.
    "cierre": 53.00,       # Compruébalo con este comando de quiubcitiel:
    "cmd": 55.60,          #   lista los archivos que montó el Pod.
    "outro": 58.80,        # ¡Síguenos para más contenido educativo como este!
    "codepunk": 62.00,     # CodePunk
    "fin": 63.60,
}
T, VOZ = cargar_tiempos("ep06_serviceaccounts", T_ESTIMADO)
LIMPIAR = 0.5

RUTA = "/var/run/secrets/kubernetes.io/serviceaccount/"

POD_YAML = """
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  serviceAccountName: fast-sa
  automountServiceAccountToken: false
  containers:
  - name: web
    image: nginx
"""

# archivo, para qué sirve
ARCHIVOS = [
    ("token", "JWT para autenticarse con el API"),
    ("ca.crt", "CA del cluster: para confiar en él"),
    ("namespace", "el namespace del Pod"),
]


def seccion(n, texto):
    """Etiqueta de fase arriba de la pantalla."""
    num = Text(f"{n}", font=FONT, weight=BOLD, font_size=30, color=K8S_BLUE)
    t = Text(texto, font=FONT, weight=BOLD, font_size=34, color=WHITE)
    return VGroup(num, t).arrange(RIGHT, buff=0.25).to_edge(UP, buff=0.7).to_edge(LEFT, buff=0.5)


def nota(texto, color=WHITE, size=28):
    return Text(texto, font=FONT, font_size=size, color=color, line_spacing=0.9)


def encajar(m, ancho):
    """Si el texto se sale del ancho disponible, lo reduce (nunca lo agranda)."""
    if m.width > ancho:
        m.scale_to_fit_width(ancho)
    return m


def contenedor(w=7.6, h=2.4, color=MUTED):
    """Caja del contenedor con su etiqueta arriba a la izquierda."""
    caja = RoundedRectangle(corner_radius=0.2, width=w, height=h, stroke_color=color,
                            stroke_width=3, fill_color=color, fill_opacity=0.06)
    etiqueta = Text("contenedor", font=MONO, font_size=22, color=color)
    etiqueta.next_to(caja, UP, buff=0.1).align_to(caja, LEFT)
    g = VGroup(caja, etiqueta)
    g.caja = caja
    return g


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
        self.gancho()       # 0.0–6.2 s
        self.sa_default()   # 6.2–17.2 s
        self.montaje()      # 17.2–27.6 s
        self.token()        # 27.6–33.4 s
        self.automount()    # 33.4–47.6 s
        self.credencial()   # 47.6–53.0 s
        self.cierre()       # 53.0–58.8 s
        self.outro()        # 58.8–fin (logo común de CodePunk)

    # ---------------------------------------------------------------- 0
    def gancho(self):
        pod = Pod("web", radio=1.0).move_to(UP * 3.0)
        cred = Chip("token", "credencial del API", AMBER, w=4.6, h=1.3).move_to(UP * 0.2)
        flecha = Arrow(pod.get_bottom(), cred.get_top(), buff=0.15, color=AMBER, stroke_width=5)
        nunca = nota("…y nunca se la diste.", WHITE, 40)
        encajar(nunca, 8.2).move_to(DOWN * 2.4)

        self.play(FadeIn(pod, scale=1.2), run_time=0.7)
        self.play(FadeIn(flecha), FadeIn(cred, shift=UP * 0.2), run_time=0.7)

        self.hasta("nunca")
        self.play(FadeIn(nunca, shift=UP * 0.2), Indicate(cred, color=AMBER, scale_factor=1.08),
                  run_time=0.6)
        self.limpiar("sa_default")

    # ---------------------------------------------------------------- 1
    def sa_default(self):
        sec = seccion(1, "La SA por defecto")
        pod = Pod("web", radio=0.8).move_to(UP * 4.6 + LEFT * 2.4)
        sa = Chip("ServiceAccount", "¿?", AMBER, w=4.0, h=1.2).move_to(UP * 4.6 + RIGHT * 2.0)
        corre = Arrow(pod.hex.get_right(), sa.get_left(), buff=0.12, color=WHITE, stroke_width=4)
        bajo = Text("corre bajo", font=FONT, font_size=22, color=MUTED).next_to(corre, UP, buff=0.08)
        self.play(FadeIn(sec), FadeIn(pod), run_time=0.6)
        self.play(FadeIn(corre), FadeIn(bajo), FadeIn(sa, shift=LEFT * 0.2), run_time=0.8)

        # "Si no indicas una, usa la llamada default."
        self.hasta("default")
        sa_def = Chip("ServiceAccount", "default", AMBER, w=4.0, h=1.2).move_to(sa)
        si_no = nota("si no indicas una", MUTED, 26).next_to(sa_def, DOWN, buff=0.25)
        self.play(ReplacementTransform(sa, sa_def), run_time=0.6)
        self.play(FadeIn(si_no, shift=UP * 0.15), run_time=0.5)

        # "Y Kubernetes monta su token dentro del contenedor"
        self.hasta("monta")
        cont = contenedor(w=8.0, h=3.2).move_to(DOWN * 1.2)
        tok = Chip("token", "", AMBER, w=2.6, h=0.9).move_to(sa_def)
        self.play(FadeIn(cont), run_time=0.6)
        self.add(tok)
        self.play(tok.animate.move_to(cont.caja.get_center() + UP * 0.6), run_time=1.0)

        # "en esta ruta."
        self.hasta("ruta")
        ruta = Text(RUTA, font=MONO, font_size=24, color=AMBER)
        encajar(ruta, 7.6).next_to(tok, DOWN, buff=0.4)
        self.play(Write(ruta), run_time=0.8)
        self.limpiar("archivos")

    # ---------------------------------------------------------------- 2
    def montaje(self):
        sec = seccion(2, "El montaje")
        raiz = Text(RUTA, font=MONO, weight=BOLD, font_size=24, color=AMBER)
        encajar(raiz, 8.4).move_to(UP * 5.4)
        self.play(FadeIn(sec), FadeIn(raiz, shift=UP * 0.2), run_time=0.8)

        filas = VGroup()
        ramas = ("├──", "├──", "└──")
        for i, ((archivo, para), rama) in enumerate(zip(ARCHIVOS, ramas)):
            izq = VGroup(
                Text(rama, font=MONO, font_size=30, color=MUTED),
                Text(archivo, font=MONO, weight=BOLD, font_size=34, color=AMBER if i == 0 else WHITE),
            ).arrange(RIGHT, buff=0.2)
            der = nota(para, MUTED if i else WHITE, 26)
            fila = VGroup(izq, der).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
            filas.add(fila)
        filas.arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        for f in filas:
            encajar(f, 8.0)
        filas.next_to(raiz, DOWN, buff=0.8).align_to(raiz, LEFT)

        for marca, fila in zip(("f_token", "f_ca", "f_ns"), filas):
            self.hasta(marca)
            self.play(FadeIn(fila, shift=UP * 0.2), run_time=0.6)
        self.limpiar("proyectado")

    # ---------------------------------------------------------------- 3
    def token(self):
        sec = seccion(3, "El token")
        fijo = Text("Secret fijo", font=MONO, font_size=34, color=MUTED).move_to(UP * 4.4)
        tache = Line(fijo.get_left() + LEFT * 0.1, fijo.get_right() + RIGHT * 0.1,
                     color=RED, stroke_width=6)
        proy = Text("token proyectado", font=MONO, weight=BOLD, font_size=40, color=GREEN)
        encajar(proy, 8.2).move_to(UP * 3.0)
        self.play(FadeIn(sec), FadeIn(fijo), run_time=0.6)
        self.play(FadeIn(tache), run_time=0.4)
        self.play(FadeIn(proy, shift=UP * 0.2), run_time=0.5)

        # "caduca y Kubernetes lo renueva solo."
        self.hasta("caduca")
        ancho = 7.6
        marco = RoundedRectangle(corner_radius=0.15, width=ancho + 0.2, height=0.8,
                                 stroke_color=MUTED, stroke_width=3).move_to(UP * 0.8)
        barra = Rectangle(width=ancho, height=0.6, stroke_width=0, fill_color=GREEN,
                          fill_opacity=0.9).move_to(marco)
        vida = nota("vida del token", MUTED, 24).next_to(marco, UP, buff=0.15).align_to(marco, LEFT)
        self.play(FadeIn(marco), FadeIn(barra), FadeIn(vida), run_time=0.4)
        self.play(barra.animate.stretch_to_fit_width(0.05, about_edge=LEFT).set_fill(RED),
                  run_time=0.9)
        caduca = nota("caduca", RED, 32)
        renueva = nota("→ se renueva solo", GREEN, 32)
        VGroup(caduca, renueva).arrange(RIGHT, buff=0.3).next_to(marco, DOWN, buff=0.5)
        self.play(barra.animate.stretch_to_fit_width(ancho, about_edge=LEFT).set_fill(GREEN),
                  FadeIn(caduca), FadeIn(renueva, shift=LEFT * 0.2), run_time=0.8)
        self.limpiar("automount")

    # ---------------------------------------------------------------- 4
    def automount(self):
        sec = seccion(4, "Automount")
        card = YamlCard(POD_YAML, font_size=22)
        card.next_to(sec, DOWN, buff=0.4).set_x(0)
        self.play(FadeIn(sec), FadeIn(card, shift=UP * 0.3), run_time=0.8)
        self.play(card.resaltar([5], HL_AMBER), run_time=0.6)  # serviceAccountName
        pregunta = nota("¿Tu Pod no habla con el API?", WHITE, 30)
        encajar(pregunta, 8.2).next_to(card, DOWN, buff=0.5)
        self.play(FadeIn(pregunta, shift=UP * 0.2), run_time=0.5)

        # "Con automountServiceAccountToken en false, el token no se monta."
        self.hasta("af_false")
        cont = contenedor(w=7.6, h=1.4)
        cont.next_to(pregunta, DOWN, buff=0.6)
        sin = Text("sin token ✗", font=MONO, weight=BOLD, font_size=30, color=RED).move_to(cont.caja)
        self.play(card.resaltar([6], HL_BLUE), run_time=0.6)
        self.play(FadeIn(cont), FadeIn(sin, scale=1.2), run_time=0.6)

        # "Así, si alguien entra al contenedor, no encuentra nada que robar."
        self.hasta("af_porque")
        robar = nota("Si alguien entra: nada que robar.", GREEN, 30)
        encajar(robar, 8.2).next_to(cont, DOWN, buff=0.4)
        self.play(FadeIn(robar, shift=UP * 0.2), run_time=0.6)
        self.limpiar("rbac")

    # ---------------------------------------------------------------- 5
    def credencial(self):
        sec = seccion(5, "Credencial y permisos")
        tok = Chip("token", "la credencial", AMBER, w=4.4, h=1.3).move_to(UP * 4.4)
        api = Chip("kube-apiserver", "¿quién eres?", K8S_BLUE, w=5.0, h=1.3).move_to(UP * 1.6)
        f1 = Arrow(tok.get_bottom(), api.get_top(), buff=0.1, color=AMBER, stroke_width=5)
        self.play(FadeIn(sec), FadeIn(tok, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(f1), FadeIn(api, shift=UP * 0.2), run_time=0.7)

        # "RBAC decide qué puede hacer con ella."
        self.hasta("rbac_decide")
        rbac = Chip("RBAC", "qué puede hacer", GREEN, w=4.4, h=1.3).move_to(DOWN * 1.2)
        f2 = Arrow(api.get_bottom(), rbac.get_top(), buff=0.1, color=GREEN, stroke_width=5)
        self.play(FadeIn(f2), FadeIn(rbac, shift=UP * 0.2), run_time=0.7)
        lema = nota("Token = quién eres · RBAC = qué puedes", WHITE, 28)
        encajar(lema, 8.2).next_to(rbac, DOWN, buff=0.6)
        self.play(FadeIn(lema, shift=UP * 0.2), run_time=0.5)
        self.limpiar("cierre")

    # ---------------------------------------------------------------- 6
    def cierre(self):
        sec = seccion(6, "Compruébalo")
        self.play(FadeIn(sec), run_time=0.5)
        term = Terminal(
            "kubectl exec web -- \\\n"
            "  ls " + RUTA.rstrip("/"),
            "ca.crt\nnamespace\ntoken",
            font_size=18, salida_size=24, t2c={RUTA.rstrip("/"): AMBER},
        )
        encajar(term, 8.4).next_to(sec, DOWN, buff=0.5).set_x(0)

        self.hasta("cmd")
        self.play(FadeIn(term.fondo), Write(term.cmd), run_time=1.0)
        self.play(FadeIn(term.salida, shift=UP * 0.15), run_time=0.5)
        self.limpiar("outro")

    # ---------------------------------------------------------------- outro
    def outro(self):
        outro_logo(self, codepunk=T["codepunk"], fin=T["fin"])
