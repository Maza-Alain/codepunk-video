# EP04 · RBAC II — El binding decide dónde

Duración objetivo: 61–65 s con el outro (~145 palabras).
Basado en las notas manuales de "Seguridad · ① RBAC" (Role/ClusterRole, bindings, RoleBinding + ClusterRole, recursos cluster-scoped). Los subresources pasan al EP05.

**Narración en BORRADOR.** El texto que se manda al TTS vive en `narracion.txt` (con las marcas `{nombre}`); la columna de abajo es solo referencia. Reescribe `narracion.txt` a tu estilo y corre `make voz EP=ep04_rbac2`: genera la voz y `audio/ep04_rbac2/tiempos.json`, que reemplaza los tiempos estimados de `T_ESTIMADO`.

| Tiempo (estimado) | Fase en `escena.py` | Pantalla | Narración (borrador) |
|---|---|---|---|
| 0.0–4.6 s | `gancho()` | "ClusterRole" → "¿todo el cluster?" → "No siempre." | Un ClusterRole no siempre da permisos en todo el cluster. |
| 4.6–18.0 s | `alcance()` | namespace dev con un Role · cluster con un ClusterRole · "sin binding = nada" | Un Role da permisos dentro de un namespace. Un ClusterRole los define para todo el cluster. Pero ninguno hace nada solo: el binding decide a quién y dónde se aplican. |
| 18.0–31.5 s | `combinaciones()` | Cuadrícula 2×2 que se llena: ✓ un namespace, ✓ todo el cluster, ✗ no existe, ? | Role con RoleBinding: un namespace. ClusterRole con ClusterRoleBinding: todo el cluster. ¿Role con ClusterRoleBinding? No existe: un ClusterRoleBinding solo apunta a ClusterRoles. ¿Y la cuarta? |
| 31.5–48.0 s | `combo()` | YAML de un RoleBinding con `roleRef.kind: ClusterRole`; el ClusterRole `view` se aplica solo en dev y luego se reutiliza en staging y prod | Un RoleBinding puede apuntar a un ClusterRole. Sus permisos quedan acotados al namespace del binding. Así defines el rol una vez y lo reutilizas en cada namespace, como los ClusterRoles view y edit que ya trae Kubernetes. |
| 48.0–55.5 s | `cluster_scoped()` | Node y PV dentro del cluster pero fuera de los namespaces → "ClusterRole + ClusterRoleBinding" | Pero nodes y persistent volumes no viven en ningún namespace. Para ellos solo sirve ClusterRole con ClusterRoleBinding. |
| 55.5–58.5 s | `cierre()` | `kubectl create rolebinding dev-view --clusterrole=view --serviceaccount=dev:ci-bot -n dev` → created | Pruébalo con este comando de quiubcitiel. |
| 58.5–64.1 s | outro | Outro común (`k8sviz.outro_logo`) | ¡Síguenos para más contenido educativo como este! CodePunk |

## Colores en el YAML
- Azul: alcance (`kind: RoleBinding` + `namespace: dev`)
- Ámbar: a quién (subjects)
- Verde: el enlace (`roleRef` → `ClusterRole: view`)

## Notas técnicas
- Un ClusterRoleBinding solo puede referenciar un ClusterRole; un RoleBinding puede referenciar un Role o un ClusterRole.
- `view`, `edit` y `admin` son ClusterRoles predefinidos (user-facing roles), pensados para darse por namespace con un RoleBinding.
- Recursos cluster-scoped: nodes, persistentvolumes, namespaces, storageclasses… `kubectl api-resources --namespaced=false` los lista.
- Salida real del cierre: `rolebinding.rbac.authorization.k8s.io/dev-view created`.
- Si la voz queda corta o larga, se ajusta el texto, no la velocidad.
