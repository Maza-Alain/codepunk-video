"""EP05 · Subresources: pods/log, pods/exec, pods/portforward, deployments/scale."""

from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, Indicate, Line, Rectangle,
    ReplacementTransform, RoundedRectangle, Scene, Text, VGroup, Write,
)

# Revisión estática: si en la preview algo queda bajo y = -5.5 (zona de la UI de
# Instagram), sube el bloque o reduce el buff correspondiente.

from k8sviz import (
    AMBER, FONT, GREEN, HL_AMBER, HL_BLUE, HL_GREEN, K8S_BLUE, MONO, MUTED, RED, WHITE,
    Chip, Pod, Terminal, YamlCard, cargar_tiempos, formato_vertical, outro_logo, peticion,
)

formato_vertical()

# Segundo (absoluto) en que empieza cada marca de narracion.txt. ESTIMADOS
# (~2.5 palabras/s) para poder hacer preview sin voz; `make voz` genera
# audio/ep05_subresources/tiempos.json y cargar_tiempos() los reemplaza.
T_ESTIMADO = {
    "gancho": 0.00,          # Tu pipeline puede ver los Pods,
    "logs_403": 2.60,        #   pero cuando pide sus logs: ¡403!
    "ruta": 5.60,            # Los logs no son el Pod: son un subresource, una ruta debajo del recurso.
    "rbac_aparte": 11.40,    # Y RBAC lo trata como un recurso aparte:
    "pods_log": 14.80,       #   pods diagonal log.
    "tabla": 16.80,          # Los que más vas a usar:
    "t_log": 19.30,          #   pods/log, con get, para ver logs.
    "t_exec": 22.70,         #   pods/exec, con create, para entrar al contenedor.
    "t_pf": 26.50,           #   pods/portforward, también con create.
    "t_scale": 29.30,        #   Y deployments/scale, con update o patch, para escalar.
    "trampa": 33.90,         # Ojo: exec no es get.
    "trampa_porque": 36.00,  # Abrir una sesión en el Pod es crear algo nuevo.
    "trampa_rol": 40.00,     # Por eso un rol de solo lectura nunca debería incluir pods/exec.
    "regla": 45.40,          # En la regla, el subresource va junto al recurso:
    "r_resources": 49.10,    #   pods y pods/log,
    "r_verbs": 51.20,        #   con get y list.
    "cierre": 53.40,         # Pruébalo con estos comandos de quiubcitiel:
    "cmd_role": 55.80,       #   crea el Role con el subresource
    "cmd_can": 58.20,        #   y compruébalo con auth can-i y la opción subresource.
    "outro": 62.40,          # ¡Síguenos para más contenido educativo como este!
    "codepunk": 65.60,       # CodePunk
    "fin": 67.20,
}
T, VOZ = cargar_tiempos("ep05_subresources", T_ESTIMADO)
LIMPIAR = 0.5

ROLE_YAML = """
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: log-reader
  namespace: dev
rules:
- apiGroups: [""]
  resources: ["pods", "pods/log"]
  verbs: ["get", "list"]
"""

# subresource, verbo, kubectl
TABLA = [
    ("pods/log", "get", "logs"),
    ("pods/exec", "create", "exec"),
    ("pods/portforward", "create", "port-forward"),
    ("deployments/scale", "update\npatch", "scale"),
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
        self.gancho()        # 0.0–5.6 s
        self.subresource()   # 5.6–16.8 s
        self.tabla()         # 16.8–33.9 s (la tabla se queda para la trampa)
        self.trampa()        # 33.9–45.4 s
        self.regla()         # 45.4–53.4 s
        self.cierre()        # 53.4–62.4 s
        self.outro()         # 62.4–fin (logo común de CodePunk)

    # ---------------------------------------------------------------- 0
    def gancho(self):
        sa = Chip("ServiceAccount", "ci-bot", AMBER, w=4.4).move_to(UP * 3.6)
        r1, m1 = peticion("kubectl get pods", True)
        r2, m2 = peticion("kubectl logs web", False)
        filas = VGroup(VGroup(r1, m1), VGroup(r2, m2)).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        encajar(filas, 8.2).move_to(UP * 0.6)

        self.play(FadeIn(sa, shift=UP * 0.2), FadeIn(r1), run_time=0.8)
        self.play(FadeIn(m1, scale=1.3), run_time=0.5)

        # "...pero cuando pide sus logs: ¡403!"
        self.hasta("logs_403")
        self.play(FadeIn(r2), run_time=0.4)
        self.hasta("logs_403", antes=-1.6)  # al decir "¡403!"
        self.play(FadeIn(m2, scale=1.4), run_time=0.5)
        self.limpiar("ruta")

    # ---------------------------------------------------------------- 1
    def subresource(self):
        sec = seccion(1, "Subresource")
        pod = Pod("web", radio=0.9).move_to(UP * 4.0)
        ruta = Text("/api/v1/namespaces/dev/pods/web", font=MONO, font_size=26, color=WHITE)
        sub = Text("/log", font=MONO, weight=BOLD, font_size=26, color=AMBER)
        linea = VGroup(ruta, sub).arrange(RIGHT, buff=0.02)
        encajar(linea, 8.4).move_to(UP * 1.4)
        etiqueta = nota("subresource: una ruta debajo del recurso", AMBER, 28)
        encajar(etiqueta, 8.2).next_to(linea, DOWN, buff=0.4)

        self.play(FadeIn(sec), FadeIn(pod, shift=UP * 0.2), run_time=0.8)
        self.play(Write(ruta), run_time=1.0)
        self.play(FadeIn(sub, shift=LEFT * 0.3), run_time=0.6)
        self.play(FadeIn(etiqueta, shift=UP * 0.2), run_time=0.5)

        # "Y RBAC lo trata como un recurso aparte"
        self.hasta("rbac_aparte")
        pods = Chip("pods", "el Pod", K8S_BLUE, w=3.4, h=1.3)
        logs = Chip("pods/log", "sus logs", AMBER, w=3.4, h=1.3)
        distinto = Text("≠", font=FONT, weight=BOLD, font_size=64, color=WHITE)
        par = VGroup(pods, distinto, logs).arrange(RIGHT, buff=0.35).move_to(DOWN * 2.2)
        encajar(par, 8.4)
        self.play(FadeIn(pods, shift=UP * 0.2), FadeIn(logs, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(distinto, scale=1.3), run_time=0.4)

        # "pods diagonal log"
        self.hasta("pods_log")
        self.play(Indicate(logs, color=AMBER, scale_factor=1.12), run_time=0.8)
        self.limpiar("tabla")

    # ---------------------------------------------------------------- 2
    def tabla(self):
        self.sec = seccion(2, "Los del CKAD")
        anchos = (3.5, 2.0, 2.9)   # subresource · verbo · kubectl  (total 8.4)
        h_cab, h_fila = 0.9, 1.15
        x0 = -sum(anchos) / 2
        y_top = 6.0

        def centro_x(col):
            return x0 + sum(anchos[:col]) + anchos[col] / 2

        def y_fila(i):  # i = -1 cabecera
            if i < 0:
                return y_top - h_cab / 2
            return y_top - h_cab - h_fila * (i + 0.5)

        cab = VGroup()
        for col, texto in enumerate(("subresource", "verbo", "kubectl")):
            t = Text(texto, font=FONT, weight=BOLD, font_size=26, color=MUTED)
            cab.add(encajar(t, anchos[col] - 0.2).move_to([centro_x(col), y_fila(-1), 0]))
        regla_cab = Line([x0, y_top - h_cab, 0], [x0 + sum(anchos), y_top - h_cab, 0],
                         color=MUTED, stroke_width=2)
        self.play(FadeIn(self.sec), FadeIn(cab), FadeIn(regla_cab), run_time=0.8)

        self.filas = []
        marcas = ("t_log", "t_exec", "t_pf", "t_scale")
        for i, ((sub, verbo, cmd), marca) in enumerate(zip(TABLA, marcas)):
            celdas = VGroup(
                Text(sub, font=MONO, weight=BOLD, font_size=24, color=AMBER),
                Text(verbo, font=MONO, weight=BOLD, font_size=24, color=GREEN, line_spacing=0.8),
                Text(cmd, font=MONO, font_size=24, color=WHITE),
            )
            for col, c in enumerate(celdas):
                encajar(c, anchos[col] - 0.25).move_to([centro_x(col), y_fila(i), 0])
            fondo = Rectangle(width=sum(anchos), height=h_fila - 0.08, stroke_width=0,
                              fill_color=WHITE, fill_opacity=0.04).move_to([0, y_fila(i), 0])
            fila = VGroup(fondo, celdas)
            fila.celdas = celdas
            self.filas.append(fila)
            self.hasta(marca)
            self.play(FadeIn(fila, shift=UP * 0.2), run_time=0.6)
        self.tabla_g = VGroup(cab, regla_cab, *self.filas)

    # ---------------------------------------------------------------- 3
    def trampa(self):
        sec = seccion(3, "La trampa")
        exec_fila = self.filas[1]
        marco = RoundedRectangle(corner_radius=0.12, width=exec_fila[0].width + 0.1,
                                 height=exec_fila[0].height + 0.1, stroke_color=RED,
                                 stroke_width=5).move_to(exec_fila[0])
        self.hasta("trampa")
        otras = [f for j, f in enumerate(self.filas) if j != 1]
        self.play(ReplacementTransform(self.sec, sec), FadeIn(marco),
                  *[f.celdas.animate.set_opacity(0.35) for f in otras], run_time=0.6)
        self.play(Indicate(exec_fila.celdas[1], color=RED, scale_factor=1.25), run_time=0.8)

        base_y = self.tabla_g.get_bottom()[1] - 0.8
        lema = VGroup(
            Text("exec", font=MONO, weight=BOLD, font_size=44, color=WHITE),
            Text("≠", font=FONT, weight=BOLD, font_size=48, color=RED),
            Text("get", font=MONO, weight=BOLD, font_size=44, color=MUTED),
        ).arrange(RIGHT, buff=0.35)
        lema.move_to([0, base_y, 0])
        self.play(FadeIn(lema, scale=1.2), run_time=0.5)

        # "Abrir una sesión en el Pod es crear algo nuevo."
        self.hasta("trampa_porque")
        porque = VGroup(
            nota("abrir una sesión", WHITE, 32),
            Text("=", font=FONT, weight=BOLD, font_size=40, color=WHITE),
            Text("create", font=MONO, weight=BOLD, font_size=34, color=GREEN),
        ).arrange(RIGHT, buff=0.3)
        encajar(porque, 8.2).next_to(lema, DOWN, buff=0.5)
        self.play(FadeIn(porque, shift=UP * 0.2), run_time=0.6)

        # "Por eso un rol de solo lectura nunca debería incluir pods/exec."
        self.hasta("trampa_rol")
        caja = RoundedRectangle(corner_radius=0.2, width=8.2, height=1.5, stroke_color=RED,
                                stroke_width=4, fill_color=RED, fill_opacity=0.10)
        dentro = VGroup(
            nota("rol de solo lectura", WHITE, 30),
            Text("+ pods/exec ✗", font=MONO, weight=BOLD, font_size=30, color=RED),
        ).arrange(RIGHT, buff=0.4)
        encajar(dentro, 7.8)
        bloque = VGroup(caja, dentro.move_to(caja)).next_to(porque, DOWN, buff=0.5)
        self.play(FadeIn(bloque, shift=UP * 0.2), run_time=0.8)
        self.limpiar("regla")

    # ---------------------------------------------------------------- 4
    def regla(self):
        sec = seccion(4, "La regla")
        role = YamlCard(ROLE_YAML, font_size=22).move_to(UP * 3.0)
        self.play(FadeIn(sec), FadeIn(role, shift=UP * 0.3), run_time=0.8)
        self.play(role.resaltar([1, 4], HL_BLUE), run_time=0.6)  # kind: Role + namespace

        # "pods y pods/log"
        self.hasta("r_resources")
        ann_r = VGroup(
            Text('"pods/log"', font=MONO, weight=BOLD, font_size=30, color=AMBER),
            nota("va en resources, como otro recurso", WHITE, 28),
        ).arrange(DOWN, buff=0.2)
        encajar(ann_r, 8.2).next_to(role, DOWN, buff=0.6)
        self.play(role.resaltar([7], HL_AMBER), FadeIn(ann_r, shift=UP * 0.2), run_time=0.8)

        # "con get y list"
        self.hasta("r_verbs")
        ann_v = VGroup(
            Text("get", font=MONO, weight=BOLD, font_size=30, color=GREEN),
            nota("→  kubectl logs", WHITE, 28),
        ).arrange(RIGHT, buff=0.3)
        encajar(ann_v, 8.2).next_to(ann_r, DOWN, buff=0.5)
        self.play(role.resaltar([8], HL_GREEN), FadeIn(ann_v, shift=UP * 0.2), run_time=0.8)
        self.limpiar("cierre")

    # ---------------------------------------------------------------- 5
    def cierre(self):
        sec = seccion(5, "Pruébalo")
        self.play(FadeIn(sec), run_time=0.5)

        crear = Terminal(
            "kubectl create role log-reader \\\n"
            "    --verb=get,list \\\n"
            "    --resource=pods,pods/log -n dev",
            "role.rbac.authorization.k8s.io/\nlog-reader created",
            salida_size=20, t2c={"pods/log": AMBER},
        )
        enlace = nota("(+ RoleBinding a ci-bot, como en el EP03)", MUTED, 24)
        probar = Terminal(
            "kubectl auth can-i get pods \\\n"
            "    --subresource=log -n dev \\\n"
            "    --as=system:serviceaccount:dev:ci-bot",
            "yes",
            t2c={"--subresource=log": AMBER},
        )
        bloque = VGroup(crear, enlace, probar).arrange(DOWN, buff=0.35)
        for m in bloque:
            encajar(m, 8.4)
        bloque.next_to(sec, DOWN, buff=0.5).set_x(0)

        self.hasta("cmd_role")
        self.play(FadeIn(crear.fondo), Write(crear.cmd), run_time=1.0)
        self.play(FadeIn(crear.salida, shift=UP * 0.15), FadeIn(enlace), run_time=0.5)

        self.hasta("cmd_can")
        self.play(FadeIn(probar.fondo), Write(probar.cmd), run_time=1.0)
        self.play(FadeIn(probar.salida, scale=1.4), run_time=0.5)
        self.limpiar("outro")

    # ---------------------------------------------------------------- outro
    def outro(self):
        outro_logo(self, codepunk=T["codepunk"], fin=T["fin"])
