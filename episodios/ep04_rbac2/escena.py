"""EP04 · RBAC II: Role vs ClusterRole, combinaciones de bindings,
RoleBinding + ClusterRole y recursos cluster-scoped."""

from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP, Arrow, DashedVMobject, FadeIn, FadeOut, Indicate, Line,
    Rectangle, RoundedRectangle, Scene, Text, VGroup, Write,
)

# Revisión estática: si en la preview algo queda bajo y = -5.5 (zona de la UI de
# Instagram), sube el bloque o reduce el buff correspondiente.

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_BLUE, HL_GREEN, K8S_BLUE, MONO, MUTED, RED, WHITE,
    Chip, Terminal, YamlCard, cargar_tiempos, formato_vertical, outro_logo,
)

formato_vertical()

# Segundo (absoluto) en que empieza cada marca de narracion.txt. Estos son
# ESTIMADOS (~2.5 palabras/s) para poder hacer preview sin voz; `make voz`
# genera audio/ep04_rbac2/tiempos.json y cargar_tiempos() los reemplaza.
T_ESTIMADO = {
    "gancho": 0.00,           # Un ClusterRole no siempre da permisos en
    "todo_cluster": 3.00,     #   todo el cluster.
    "alcance": 4.60,          # Un Role da permisos dentro de un namespace.
    "clusterrole": 7.80,      # Un ClusterRole los define para todo el cluster.
    "sin_binding": 11.40,     # Pero ninguno hace nada solo:
    "decide": 13.60,          # el binding decide a quién y dónde se aplican.
    "c_rb": 18.00,            # Role con RoleBinding: un namespace.
    "c_crb": 20.80,           # ClusterRole con ClusterRoleBinding:
    "c_crb_todo": 22.40,      #   todo el cluster.
    "c_invalido": 24.20,      # ¿Role con ClusterRoleBinding?
    "c_no_existe": 25.60,     #   No existe:
    "c_solo_cr": 26.60,       # un ClusterRoleBinding solo apunta a ClusterRoles.
    "c_cuarta": 29.80,        # ¿Y la cuarta?
    "combo": 31.50,           # Un RoleBinding puede apuntar a un ClusterRole.
    "acotado": 34.60,         # Sus permisos quedan acotados al namespace del binding.
    "reutilizas": 39.80,      # (Así defines el rol una vez y) lo reutilizas en cada namespace,
    "view_edit": 43.00,       # como los ClusterRoles view y edit que ya trae Kubernetes.
    "scoped": 48.00,          # Pero nodes y persistent volumes no viven en ningún namespace.
    "solo_crb": 51.60,        # Para ellos solo sirve ClusterRole con ClusterRoleBinding.
    "cierre": 55.50,          # Pruébalo con estos comandos de quiubcitiel:
    "cmd_cr": 57.60,          #   crea el ClusterRole,
    "cmd_rb": 58.80,          #   dáselo en un solo namespace con un RoleBinding,
    "cmd_crb": 61.20,         #   o en todo el cluster con un ClusterRoleBinding.
    "outro": 63.60,           # ¡Síguenos para más contenido educativo como este!
    "codepunk": 66.80,        # CodePunk
    "fin": 68.40,
}
T, VOZ = cargar_tiempos("ep04_rbac2", T_ESTIMADO)
LIMPIAR = 0.5

BINDING_YAML = """
kind: RoleBinding
metadata:
  name: ci-bot-view
  namespace: dev
subjects:
- kind: ServiceAccount
  name: ci-bot
  namespace: dev
roleRef:
  kind: ClusterRole
  name: view
  apiGroup: rbac.authorization.k8s.io
"""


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


def caja_ns(nombre, w=2.6, h=1.9, color=MUTED):
    """Namespace compacto: caja punteada con el nombre dentro, arriba."""
    caja = DashedVMobject(
        RoundedRectangle(corner_radius=0.2, width=w, height=h, stroke_color=color, stroke_width=3),
        num_dashes=36,
    )
    etiqueta = Text(nombre, font=MONO, font_size=24, color=color)
    etiqueta.next_to(caja.get_top(), DOWN, buff=0.2)
    g = VGroup(caja, etiqueta)
    g.caja, g.etiqueta = caja, etiqueta
    return g


def caja_cluster(w=8.4, h=6.0):
    caja = RoundedRectangle(corner_radius=0.3, width=w, height=h, stroke_color=K8S_BLUE,
                            stroke_width=3, fill_color=K8S_BLUE, fill_opacity=0.05)
    etiqueta = Text("cluster", font=MONO, font_size=24, color=K8S_BLUE)
    etiqueta.next_to(caja, UP, buff=0.12).align_to(caja, LEFT)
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
        self.gancho()          # 0.0–4.6 s
        self.alcance()         # 4.6–18.0 s
        self.combinaciones()   # 18.0–31.5 s
        self.combo()           # 31.5–48.0 s
        self.cluster_scoped()  # 48.0–55.5 s
        self.cierre()          # 55.5–58.5 s
        self.outro()           # 58.5–64.1 s (logo común de CodePunk)

    # ---------------------------------------------------------------- 0
    def gancho(self):
        cr = Text("ClusterRole", font=MONO, weight=BOLD, font_size=72, color=K8S_BLUE)
        pregunta = Text("¿todo el cluster?", font=FONT, weight=BOLD, font_size=56)
        no = nota("No siempre.", RED, 48)
        VGroup(cr, pregunta, no).arrange(DOWN, buff=0.5).move_to(UP * 0.8)
        encajar(cr, 8.2)
        self.play(FadeIn(cr, scale=1.2), run_time=0.7)
        self.play(Write(pregunta), run_time=1.0)
        self.hasta("todo_cluster")
        self.play(FadeIn(no, scale=1.3), run_time=0.5)
        self.limpiar("alcance")

    # ---------------------------------------------------------------- 1
    def alcance(self):
        sec = seccion(1, "Alcance")
        self.play(FadeIn(sec), run_time=0.4)

        # Role: dentro de UN namespace
        ns = caja_ns("namespace: dev", w=6.2, h=2.6, color=AMBER).move_to(UP * 4.0)
        role = Chip("Role", "un namespace", AMBER, w=3.6, h=1.2).move_to(ns.caja).shift(DOWN * 0.25)
        self.play(FadeIn(ns), FadeIn(role, shift=UP * 0.2), run_time=0.8)

        # ClusterRole: todo el cluster
        self.hasta("clusterrole")
        cl = caja_cluster(w=8.2, h=3.6).move_to(DOWN * 0.6)
        crole = Chip("ClusterRole", "todo el cluster", K8S_BLUE, w=4.4, h=1.2).move_to(cl.caja)
        self.play(FadeIn(cl), FadeIn(crole, shift=UP * 0.2), run_time=0.8)

        # "Pero ninguno hace nada solo"
        self.hasta("sin_binding")
        sin = nota("Sin binding = nada", MUTED, 36).move_to(DOWN * 3.6)
        self.play(role.animate.set_opacity(0.3), crole.animate.set_opacity(0.3),
                  FadeIn(sin, shift=UP * 0.2), run_time=0.6)

        # "el binding decide a quién y dónde"
        self.hasta("decide")
        decide = VGroup(
            Text("Binding", font=MONO, weight=BOLD, font_size=40, color=GREEN),
            nota("decide a quién y dónde", WHITE, 36),
        ).arrange(DOWN, buff=0.2).move_to(DOWN * 3.9)
        self.play(FadeOut(sin), FadeIn(decide, shift=UP * 0.2), run_time=0.6)
        self.limpiar("c_rb")

    # ---------------------------------------------------------------- 2
    def combinaciones(self):
        sec = seccion(2, "Combinaciones")

        # Cuadrícula: filas = Role / ClusterRole, columnas = RoleBinding / ClusterRoleBinding
        w_lab, w_cel, h_head, h_cel = 2.3, 3.0, 1.3, 2.0
        x0 = -(w_lab + 2 * w_cel) / 2
        y_top = 4.6

        def centro(fila, col):  # fila/col: 0..1 (celdas de datos)
            x = x0 + w_lab + w_cel * (col + 0.5)
            y = y_top - h_head - h_cel * (fila + 0.5)
            return [x, y, 0]

        celdas = VGroup()
        for f in range(2):
            for c in range(2):
                r = Rectangle(width=w_cel, height=h_cel, stroke_color=MUTED, stroke_width=2)
                celdas.add(r.move_to(centro(f, c)))
        cab = VGroup(
            Text("Role\nBinding", font=MONO, font_size=24, color=WHITE, line_spacing=0.8),
            Text("ClusterRole\nBinding", font=MONO, font_size=24, color=WHITE, line_spacing=0.8),
        )
        for c, t in enumerate(cab):
            encajar(t, w_cel - 0.2).move_to([centro(0, c)[0], y_top - h_head / 2, 0])
        filas = VGroup(
            Text("Role", font=MONO, weight=BOLD, font_size=26, color=AMBER),
            Text("Cluster\nRole", font=MONO, weight=BOLD, font_size=26, color=K8S_BLUE, line_spacing=0.8),
        )
        for f, t in enumerate(filas):
            encajar(t, w_lab - 0.2).move_to([x0 + w_lab / 2, centro(f, 0)[1], 0])

        def contenido(f, c, marca, texto, color):
            m = Text(marca, font=FONT, weight=BOLD, font_size=48, color=color)
            t = Text(texto, font=FONT, font_size=26, color=color, line_spacing=0.85)
            g = VGroup(m, t).arrange(DOWN, buff=0.15)
            return encajar(g, w_cel - 0.3).move_to(centro(f, c))

        self.play(FadeIn(sec), FadeIn(celdas), FadeIn(cab), FadeIn(filas), run_time=0.8)

        # Role + RoleBinding
        rb = contenido(0, 0, "✓", "un namespace", GREEN)
        self.play(FadeIn(rb, scale=1.2), run_time=0.5)

        # ClusterRole + ClusterRoleBinding
        self.hasta("c_crb")
        crb = contenido(1, 1, "✓", "todo el\ncluster", GREEN)
        self.hasta("c_crb_todo")
        self.play(FadeIn(crb, scale=1.2), run_time=0.5)

        # Role + ClusterRoleBinding: no existe
        self.hasta("c_no_existe")
        inval = contenido(0, 1, "✗", "no existe", RED)
        self.play(FadeIn(inval, scale=1.2), run_time=0.5)

        self.hasta("c_solo_cr")
        regla = VGroup(
            Text("ClusterRoleBinding", font=MONO, font_size=26, color=WHITE),
            Text("→ solo ClusterRole", font=MONO, weight=BOLD, font_size=26, color=K8S_BLUE),
        ).arrange(DOWN, buff=0.15)
        regla.next_to(celdas, DOWN, buff=0.6)
        self.play(FadeIn(regla, shift=UP * 0.2), run_time=0.6)

        # ¿Y la cuarta?
        self.hasta("c_cuarta")
        cuarta = Text("?", font=FONT, weight=BOLD, font_size=72, color=AMBER).move_to(centro(1, 0))
        self.play(FadeIn(cuarta, scale=1.5), run_time=0.4)
        self.play(Indicate(cuarta, color=AMBER, scale_factor=1.3), run_time=0.8)
        self.limpiar("combo")

    # ---------------------------------------------------------------- 3
    def combo(self):
        sec = seccion(3, "El combo")
        card = YamlCard(BINDING_YAML, font_size=22).scale(0.75)
        card.next_to(sec, DOWN, buff=0.4).set_x(0)
        self.play(FadeIn(sec), FadeIn(card, shift=UP * 0.3), run_time=0.8)
        # roleRef -> ClusterRole: el enlace "raro"
        self.play(card.resaltar([8, 9, 10], HL_GREEN), run_time=0.8)
        self.play(card.resaltar([4, 5, 6, 7], HL_AMBER), run_time=0.6)

        # Diagrama: ClusterRole view arriba, tres namespaces abajo
        crole = Chip("ClusterRole", "view", GREEN, w=4.0, h=1.1).next_to(card, DOWN, buff=0.5)
        nss = VGroup(*[caja_ns(n) for n in ("dev", "staging", "prod")]).arrange(RIGHT, buff=0.2)
        nss.next_to(crole, DOWN, buff=0.9)

        # "Sus permisos quedan acotados al namespace del binding"
        self.hasta("acotado")
        self.play(card.resaltar([0, 3], HL_BLUE), FadeIn(crole), FadeIn(nss), run_time=0.8)
        dev = nss[0]
        f_dev = Arrow(crole.get_bottom(), dev.caja.get_top(), buff=0.1, color=GREEN, stroke_width=5)
        ok_dev = Text("✓ view", font=MONO, weight=BOLD, font_size=24, color=GREEN)
        ok_dev.move_to(dev.caja).shift(DOWN * 0.3)
        self.play(FadeIn(f_dev), dev.caja.animate.set_stroke(GREEN),
                  dev.etiqueta.animate.set_color(GREEN), FadeIn(ok_dev, scale=1.2), run_time=0.8)
        solo = nota("solo dentro de dev", GREEN, 30).next_to(nss, DOWN, buff=0.35)
        self.play(FadeIn(solo, shift=UP * 0.2), run_time=0.5)

        # "...y lo reutilizas en cada namespace"
        self.hasta("reutilizas")
        anims = []
        for ns in nss[1:]:
            f = Arrow(crole.get_bottom(), ns.caja.get_top(), buff=0.1, color=GREEN, stroke_width=5)
            ok = Text("✓ view", font=MONO, weight=BOLD, font_size=24, color=GREEN)
            ok.move_to(ns.caja).shift(DOWN * 0.3)
            anims += [FadeIn(f), ns.caja.animate.set_stroke(GREEN),
                      ns.etiqueta.animate.set_color(GREEN), FadeIn(ok, scale=1.2)]
        una_vez = nota("1 ClusterRole · 1 RoleBinding por namespace", WHITE, 28)
        encajar(una_vez, 8.2).move_to(solo)
        self.play(*anims, FadeOut(solo), run_time=0.9)
        self.play(FadeIn(una_vez, shift=UP * 0.2), run_time=0.5)

        # "como los ClusterRoles view y edit que ya trae Kubernetes"
        self.hasta("view_edit")
        incluidos = VGroup(
            Text("view", font=MONO, weight=BOLD, font_size=32, color=GREEN),
            Text("edit", font=MONO, weight=BOLD, font_size=32, color=GREEN),
            nota("ya vienen con Kubernetes", MUTED, 28),
        ).arrange(RIGHT, buff=0.4)
        encajar(incluidos, 8.2).next_to(una_vez, DOWN, buff=0.35)
        self.play(FadeIn(incluidos, shift=UP * 0.2), run_time=0.6)
        self.limpiar("scoped")

    # ---------------------------------------------------------------- 4
    def cluster_scoped(self):
        sec = seccion(4, "Fuera de los namespaces")
        cl = caja_cluster(w=8.4, h=6.4).move_to(UP * 2.4)
        nss = VGroup(caja_ns("dev", w=3.6, h=2.2), caja_ns("prod", w=3.6, h=2.2)).arrange(RIGHT, buff=0.4)
        nss.move_to(cl.caja).shift(UP * 1.4)
        pods = VGroup()
        for ns in nss:
            p = Text("pods · services", font=MONO, font_size=22, color=MUTED)
            pods.add(encajar(p, 3.2).move_to(ns.caja).shift(DOWN * 0.3))
        self.play(FadeIn(sec), FadeIn(cl), FadeIn(nss), FadeIn(pods), run_time=0.8)

        # "Pero nodes y persistent volumes no viven en ningún namespace"
        node = Chip("Node", "worker-1", AMBER, w=3.6, h=1.3)
        pv = Chip("PersistentVolume", "pv-data", AMBER, w=3.6, h=1.3)
        encajar(pv.titulo, 3.3)
        fuera = VGroup(node, pv).arrange(RIGHT, buff=0.4).move_to(cl.caja).shift(DOWN * 1.6)
        self.play(FadeIn(fuera, shift=UP * 0.3), run_time=0.7)
        self.play(Indicate(fuera, color=AMBER, scale_factor=1.05), run_time=0.8)

        # "Para ellos solo sirve ClusterRole con ClusterRoleBinding"
        self.hasta("solo_crb")
        rb_no = Text("RoleBinding", font=MONO, font_size=28, color=MUTED)
        tache = Line(rb_no.get_left() + LEFT * 0.1, rb_no.get_right() + RIGHT * 0.1,
                     color=RED, stroke_width=6)
        si = VGroup(
            Text("ClusterRole", font=MONO, weight=BOLD, font_size=30, color=K8S_BLUE),
            Text("+ ClusterRoleBinding", font=MONO, weight=BOLD, font_size=30, color=GREEN),
        ).arrange(DOWN, buff=0.15)
        VGroup(VGroup(rb_no, tache), si).arrange(DOWN, buff=0.35).next_to(cl, DOWN, buff=0.5)
        encajar(si, 8.2)
        self.play(FadeIn(rb_no), FadeIn(tache), run_time=0.5)
        self.play(FadeIn(si, shift=UP * 0.2), run_time=0.6)
        self.limpiar("cierre")

    # ---------------------------------------------------------------- 5
    def cierre(self):
        """Mismo ClusterRole, dos bindings: el binding decide dónde."""
        sec = seccion(5, "Pruébalo")
        self.play(FadeIn(sec), run_time=0.5)

        cr = Terminal(
            "kubectl create clusterrole pod-reader \\\n"
            "    --verb=get,list,watch --resource=pods",
            "clusterrole.rbac.authorization.k8s.io/\npod-reader created",
            salida_size=20,
        )
        rb = Terminal(
            "kubectl create rolebinding ci-bot-dev \\\n"
            "    --clusterrole=pod-reader \\\n"
            "    --serviceaccount=dev:ci-bot -n dev",
            "rolebinding.rbac.authorization.k8s.io/\nci-bot-dev created",
            salida_size=20, t2c={"-n dev": GREEN},
        )
        crb = Terminal(
            "kubectl create clusterrolebinding ci-bot-all \\\n"
            "    --clusterrole=pod-reader \\\n"
            "    --serviceaccount=dev:ci-bot",
            "clusterrolebinding.rbac.authorization.k8s.io/\nci-bot-all created",
            salida_size=20,
        )
        terms = VGroup(cr, rb, crb).arrange(DOWN, buff=0.35)
        for t in terms:
            encajar(t, 8.4)
        terms.next_to(sec, DOWN, buff=0.5).set_x(0)

        # Etiqueta a la derecha de la última línea de salida: dónde aplica
        def etiqueta(term, texto, color):
            e = nota(texto, color, 24)
            e.align_to(term.fondo, RIGHT).shift(LEFT * 0.35)
            e.set_y(term.salida[-1].get_y())  # último glifo = última línea de salida
            return e

        e_rb = etiqueta(rb, "→ solo dev", GREEN)
        e_crb = etiqueta(crb, "→ todo el cluster", K8S_BLUE)

        for marca, term, extra in (("cmd_cr", cr, None), ("cmd_rb", rb, e_rb), ("cmd_crb", crb, e_crb)):
            self.hasta(marca)
            self.play(FadeIn(term.fondo), Write(term.cmd), run_time=1.0)
            anims = [FadeIn(term.salida, shift=UP * 0.15)]
            if extra is not None:
                anims.append(FadeIn(extra, scale=1.2))
            self.play(*anims, run_time=0.5)

        self.limpiar("outro")

    # ---------------------------------------------------------------- outro
    def outro(self):
        outro_logo(self, codepunk=T["codepunk"], fin=T["fin"])
