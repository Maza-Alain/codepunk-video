# EP03 · RBAC I — RBAC no tiene *deny*

Duración objetivo: ~65 s (TikTok solo paga videos de más de 1 min).
Basado en las notas manuales de "Seguridad · ① RBAC".

| Tiempo | Fase en `escena.py` | Pantalla | Narración |
|---|---|---|---|
| 0–4 s | `gancho()` | "RBAC no tiene ~~deny~~" | "En el RBAC de Kubernetes no existe 'denegar'. Solo existe 'permitir'." |
| 4–18 s | `la_regla()` | YAML del Role; se resaltan apiGroups, resources y verbs | "Todo empieza con una regla: qué API group, qué recursos y qué verbos. Las comillas vacías son el grupo core: pods, services, configmaps. 'apps' es para deployments." |
| 18–30 s | `el_binding()` | Role (kind + namespace) y YAML del RoleBinding: roleRef → Role, subjects → ServiceAccount | "Esa regla vive en un Role, que da permisos dentro de un namespace. El RoleBinding se la asigna a alguien, por ejemplo al ServiceAccount de tu pipeline." |
| 30–42 s | `evaluacion()` | GET ✓, DELETE ✗ 403 | "Si ci-bot pide la lista de Pods: permitido. ¿Borrar uno? 403. No porque algo lo prohíba, sino porque nadie lo permitió." |
| 42–54 s | `aditivo()` | pod-reader + pod-deleter = permisos efectivos; DELETE ✓ | "¿Y si le asigno otro Role con delete? Los permisos se suman. RBAC es aditivo: nunca resta." |
| 54–65 s | `cierre()` | `kubectl auth can-i … --as=…` → yes; teaser parte 2; @codepunk | "Compruébalo sin romper nada con auth can-i y --as. En la parte 2: ClusterRole, y el combo que casi nadie entiende." |

## Colores en los YAML
- Ámbar: *qué* (apiGroups, resources) y *a quién* (subjects)
- Verde: *qué acciones* (verbs) y el enlace roleRef → Role
- Azul: alcance (kind: Role + namespace) y el permiso extra (delete)

## Notas
- Al grabar la voz, ajusta los `self.wait()` de cada fase para que coincidan; no aceleres la voz.
- En LinkedIn pega los dos YAML completos en el texto del post.
