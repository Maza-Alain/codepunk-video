# EP03 · RBAC I — RBAC no tiene *deny*

Duración: la voz (ElevenLabs) dura ~56 s sin el outro; con el outro el video dura 62.3 s (TikTok solo paga videos de más de 1 min).
Basado en las notas manuales de "Seguridad · ① RBAC".
La narración es el texto exacto que se manda al TTS (por eso "quiubcitiel" va escrito como se pronuncia). Los tiempos salen de la voz de ElevenLabs (60.7 s), medidos con `ffmpeg silencedetect`; las marcas por frase están en el diccionario `T` de `escena.py`.

| Tiempo | Fase en `escena.py` | Pantalla | Narración |
|---|---|---|---|
| 0.0–6.6 s | `gancho()` | "RBAC no tiene ~~deny~~" | En el RBAC de Kubernetes no existe "denegar". Solo existe "permitir". |
| 6.6–21.6 s | `la_regla()` | YAML del Role; se resaltan apiGroups, resources y verbs | Todo empieza con una rule: la cual indica qué API group, qué recursos y qué verbos afectará. Las comillas vacías son el grupo core: pods, services, configmaps. Mientras que "apps" es para deployments. |
| 21.6–31.6 s | `el_binding()` | Role (kind + namespace) y YAML del RoleBinding: roleRef → Role, subjects → ServiceAccount | Esa rule vive en un Role, que da permisos dentro de un namespace. El RoleBinding se la asigna a alguien, por ejemplo al ServiceAccount de un pipeline. |
| 31.6–44.9 s | `evaluacion()` | GET ✓, DELETE ✗ 403 | En este ejemplo, Si la service account llamada ci-bot pide la lista de Pods: ¡permitido! ¿Borrar uno? ¡403!. No porque algo lo prohíba, sino porque nadie lo permitió. |
| 44.9–52.5 s | `aditivo()` | pod-reader + pod-deleter = permisos efectivos; DELETE ✓ | ¿Y si le asigno otro Role con delete? ¡Los permisos se suman! RBAC es aditivo: nunca resta. |
| 52.5–56.7 s | `cierre()` | `kubectl auth can-i delete pods --as=system:serviceaccount:dev:ci-bot` → yes | Compruébalo sin romper nada con este comando de quiubcitiel. |
| 56.7–62.3 s | outro | Outro común (`k8sviz.outro_logo`): Síguenos para más + logo animado + por Alain Maza + @codepunk | ¡Siguenos para mas contenido educativo como este! CodePunk |

## Colores en los YAML
- Ámbar: *qué* (apiGroups, resources) y *a quién* (subjects)
- Verde: *qué acciones* (verbs) y el enlace roleRef → Role
- Azul: alcance (kind: Role + namespace) y el permiso extra (delete)

## Notas
- Ajusta los `self.wait()` de cada fase a la duración real del audio de ElevenLabs; no aceleres la voz.
- El teaser de la parte 2 ya no va en la narración; se quita de `cierre()` al ajustar la escena.
- Voz generada con ElevenLabs: publicar solo audio generado con plan de pago (licencia comercial).
- En LinkedIn pega los dos YAML completos en el texto del post.
