# EP03 · RBAC I — ¿Quién puede borrar Pods?

Duración objetivo: 61–65 s (TikTok solo paga videos de más de 1 min).
~140 palabras de narración.

| Tiempo | Pantalla | Narración |
|---|---|---|
| 0–3 s | Título "¿Quién puede borrar Pods?" | "Tu pipeline de CI puede leer Pods… pero ¿puede borrarlos?" |
| 3–15 s | Aparece namespace `dev` y el ServiceAccount `ci-bot` | "En Kubernetes, todo lo que habla con el API tiene una identidad. Un Pod usa un ServiceAccount; aquí, `ci-bot`." |
| 15–30 s | RoleBinding → Role `pod-reader` con get/list/watch | "Los permisos viven en un Role: qué verbos sobre qué recursos. El RoleBinding conecta la identidad con ese Role, solo dentro de este namespace." |
| 30–45 s | Petición GET ✓, petición DELETE ✗ 403 | "Cuando `ci-bot` pide la lista de Pods, el API server revisa RBAC: `list` está permitido. Pero `delete` no aparece en el Role… 403 Forbidden." |
| 45–60 s | Comando `kubectl auth can-i` → `no` | "¿Quieres comprobarlo sin romper nada? `kubectl auth can-i` con `--as` te dice exactamente qué puede hacer cualquier identidad." |
| 60–65 s | Logo / handle codepunk | "En el siguiente: Role contra ClusterRole. Sígueme para la parte 2." |

## Notas
- Si la narración no cabe, alarga los `self.wait()` de la escena, no aceleres la voz.
- Para la versión en LinkedIn agrega el YAML del Role y del RoleBinding en el texto del post.
