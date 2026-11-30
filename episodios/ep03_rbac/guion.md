# EP03 · RBAC I — RBAC no tiene *deny*

Duración: la voz (ElevenLabs) dura ~56 s sin el outro; con el outro y el logo debe pasar de 61 s (TikTok solo paga videos de más de 1 min).
Basado en las notas manuales de "Seguridad · ① RBAC".
La narración es el texto exacto que se manda al TTS (por eso "quiubcitiel" va escrito como se pronuncia). Los tiempos se ajustan con la duración real de cada fase del audio.

| Tiempo | Fase en `escena.py` | Pantalla | Narración |
|---|---|---|---|
| por ajustar | `gancho()` | "RBAC no tiene ~~deny~~" | En el RBAC de Kubernetes no existe "denegar". Solo existe "permitir". |
| por ajustar | `la_regla()` | YAML del Role; se resaltan apiGroups, resources y verbs | Todo empieza con una rule: la cual indica qué API group, qué recursos y qué verbos afectará. Las comillas vacías son el grupo core: pods, services, configmaps. Mientras que "apps" es para deployments. |
| por ajustar | `el_binding()` | Role (kind + namespace) y YAML del RoleBinding: roleRef → Role, subjects → ServiceAccount | Esa rule vive en un Role, que da permisos dentro de un namespace. El RoleBinding se la asigna a alguien, por ejemplo al ServiceAccount de un pipeline. |
| por ajustar | `evaluacion()` | GET ✓, DELETE ✗ 403 | En este ejemplo, Si la service account llamada ci-bot pide la lista de Pods: ¡permitido! ¿Borrar uno? ¡403!. No porque algo lo prohíba, sino porque nadie lo permitió. |
| por ajustar | `aditivo()` | pod-reader + pod-deleter = permisos efectivos; DELETE ✓ | ¿Y si le asigno otro Role con delete? ¡Los permisos se suman! RBAC es aditivo: nunca resta. |
| por ajustar | `cierre()` | `kubectl auth can-i delete pods --as=system:serviceaccount:dev:ci-bot` → yes | Compruébalo sin romper nada con este comando de quiubcitiel. |
| por ajustar | outro | Animación breve del logo CodePunk | ¡Siguenos para mas contenido educativo como este! CodePunk |

## Colores en los YAML
- Ámbar: *qué* (apiGroups, resources) y *a quién* (subjects)
- Verde: *qué acciones* (verbs) y el enlace roleRef → Role
- Azul: alcance (kind: Role + namespace) y el permiso extra (delete)

## Notas
- Ajusta los `self.wait()` de cada fase a la duración real del audio de ElevenLabs; no aceleres la voz.
- El teaser de la parte 2 ya no va en la narración; se quita de `cierre()` al ajustar la escena.
- Voz generada con ElevenLabs: publicar solo audio generado con plan de pago (licencia comercial).
- En LinkedIn pega los dos YAML completos en el texto del post.
