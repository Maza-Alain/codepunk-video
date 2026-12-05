# EP04 · RBAC II — El binding decide dónde

Basado en las notas manuales de "Seguridad · ① RBAC" (Role/ClusterRole, bindings, RoleBinding + ClusterRole, recursos cluster-scoped). Los subresources pasan al EP05.

- **Lo que se dice:** `narracion.txt`, texto exacto para ElevenLabs. Es la única fuente de la narración (estado: **borrador**).
- **Lo que se ve:** la tabla de abajo. Cada fila dice qué aparece cuando la voz llega a cada `{marca}`.
- **Cuándo:** `make voz EP=ep04_rbac2` → `audio/ep04_rbac2/tiempos.json`.
- **Duración objetivo:** 61–65 s con el outro (~145 palabras). Si queda corta o larga, se ajusta el texto, no la velocidad.

## Pantalla por marca

| Fase en `escena.py` | Marca | Pantalla |
|---|---|---|
| `gancho()` | `gancho` | "ClusterRole" → "¿todo el cluster?" |
| | `todo_cluster` | "No siempre." |
| `alcance()` | `alcance` | namespace `dev` con un Role |
| | `clusterrole` | el cluster completo con un ClusterRole |
| | `sin_binding` | ambos sin binding = nada |
| | `decide` | el binding decide a quién y dónde |
| `combinaciones()` | `c_rb` | cuadrícula 2×2: Role + RoleBinding → ✓ un namespace |
| | `c_crb` · `c_crb_todo` | ClusterRole + ClusterRoleBinding → ✓ todo el cluster |
| | `c_invalido` · `c_no_existe` | Role + ClusterRoleBinding → ✗ no existe |
| | `c_solo_cr` | un ClusterRoleBinding solo apunta a ClusterRoles |
| | `c_cuarta` | "?" en la cuarta celda |
| `combo()` | `combo` | YAML de un RoleBinding con `roleRef.kind: ClusterRole` |
| | `acotado` | el ClusterRole `view` aplica solo en `dev` |
| | `reutilizas` | flechas a `staging` y `prod`: el mismo rol en cada namespace |
| | `view_edit` | ClusterRoles predefinidos `view` y `edit` |
| `cluster_scoped()` | `scoped` | Node y PV dentro del cluster pero fuera de los namespaces |
| | `solo_crb` | "ClusterRole + ClusterRoleBinding" |
| `cierre()` | `cierre` | etiqueta "5 Pruébalo" |
| | `cmd_cr` | `kubectl create clusterrole pod-reader --verb=get,list,watch --resource=pods` → created |
| | `cmd_rb` | `kubectl create rolebinding ci-bot-dev --clusterrole=pod-reader --serviceaccount=dev:ci-bot -n dev` → created · `-n dev` en verde + "→ solo dev" |
| | `cmd_crb` | `kubectl create clusterrolebinding ci-bot-all --clusterrole=pod-reader --serviceaccount=dev:ci-bot` → created · "→ todo el cluster" (azul) |
| outro | `outro` · `codepunk` | outro común (`k8sviz.outro_logo`) |

Las marcas pueden ir a media frase (por ejemplo, `{c_no_existe}` justo antes de "No existe"). Si quieres que algo aparezca en otra palabra, mueve la marca en `narracion.txt` y vuelve a correr `make voz`: recalcula los tiempos sin gastar créditos.

## Colores en el YAML
- Azul: alcance (`kind: RoleBinding` + `namespace: dev`)
- Ámbar: a quién (subjects)
- Verde: el enlace (`roleRef` → `ClusterRole: view`)

## Notas técnicas
- Un ClusterRoleBinding solo puede referenciar un ClusterRole; un RoleBinding puede referenciar un Role o un ClusterRole.
- `view`, `edit` y `admin` son ClusterRoles predefinidos (user-facing roles), pensados para darse por namespace con un RoleBinding.
- Recursos cluster-scoped: nodes, persistentvolumes, namespaces, storageclasses… `kubectl api-resources --namespaced=false` los lista.
- Cierre: el mismo ClusterRole con dos bindings demuestra la idea del episodio (el binding decide dónde). Son los tres comandos imperativos base de RBAC para el CKAD.
- Salidas reales: `clusterrole.rbac.authorization.k8s.io/pod-reader created`, `rolebinding.rbac.authorization.k8s.io/ci-bot-dev created`, `clusterrolebinding.rbac.authorization.k8s.io/ci-bot-all created`.
- Para LinkedIn: con `--dry-run=client -o yaml` cada comando imprime el YAML en vez de crearlo.
