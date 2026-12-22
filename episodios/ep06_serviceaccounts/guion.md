# EP06 · ServiceAccounts — La credencial que nunca le diste

Basado en las notas manuales de "ServiceAccount tokens en el Pod", "Control del automount" y "Cruce" (RBAC + token), ampliado con el token proyectado (caduca y se rota).

- **Lo que se dice:** `narracion.txt`, texto exacto para ElevenLabs. Es la única fuente de la narración (estado: **borrador**).
- **Lo que se ve:** la tabla de abajo. Cada fila dice qué aparece cuando la voz llega a cada `{marca}`.
- **Cuándo:** `make voz EP=ep06_serviceaccounts` → `audio/ep06_serviceaccounts/tiempos.json`.
- **Duración objetivo:** 61–65 s con el outro (~150 palabras). Si queda corta o larga, se ajusta el texto, no la velocidad.

## Pantalla por marca

| Fase en `escena.py` | Marca | Pantalla |
|---|---|---|
| `gancho()` | `gancho` | Pod `web` y, debajo, una credencial `token` que aparece sola |
| | `nunca` | "…y nunca se la diste." |
| `sa_default()` | `sa_default` | Pod → "corre bajo" → ServiceAccount ¿? |
| | `default` | la SA se vuelve `default` · "si no indicas una" |
| | `monta` | el token viaja de la SA al contenedor |
| | `ruta` | ruta del montaje dentro del contenedor |
| `montaje()` | `archivos` | la ruta completa arriba, como raíz de un árbol |
| | `f_token` | `token` → JWT para autenticarse con el API |
| | `f_ca` | `ca.crt` → CA del cluster: confiar en él |
| | `f_ns` | `namespace` → namespace del Pod |
| `token()` | `proyectado` | ~~Secret fijo~~ → token proyectado |
| | `caduca` | barra de vida que se vacía (caduca) y se vuelve a llenar (se renueva) |
| `automount()` | `automount` | YAML del Pod; `serviceAccountName: fast-sa` en ámbar · "¿no habla con el API?" |
| | `af_false` | `automountServiceAccountToken: false` en azul · token ✗ no se monta |
| | `af_porque` | "si alguien entra: nada que robar" |
| `credencial()` | `rbac` | token (credencial) → kube-apiserver |
| | `rbac_decide` | RBAC decide qué puede hacer |
| `cierre()` | `cierre` | etiqueta "6 Compruébalo" |
| | `cmd` | `kubectl exec web -- ls /var/run/secrets/kubernetes.io/serviceaccount` → `ca.crt namespace token` |
| outro | `outro` · `codepunk` | outro común (`k8sviz.outro_logo`) |

## Colores
- Ámbar: qué / a quién (el token, la ruta, `serviceAccountName`)
- Verde: lo que se permite o está bien (token proyectado, RBAC decide, "nada que robar")
- Azul: alcance y ajustes (`kind: Pod`, `automountServiceAccountToken`)
- Rojo: lo que no hay o no se debe (Secret fijo, token no montado)

## Notas técnicas
- Todo Pod corre bajo una ServiceAccount; si no se indica, usa `default` del namespace.
- Ruta del montaje: `/var/run/secrets/kubernetes.io/serviceaccount/` con `token` (JWT), `ca.crt` (CA del cluster) y `namespace`.
- Desde Kubernetes 1.22 el token es un volumen proyectado (TokenRequest API): tiene caducidad, está ligado al Pod y el kubelet lo renueva. Ya no es un Secret de larga duración.
- `automountServiceAccountToken: false` se puede poner en el Pod o en la ServiceAccount; si están los dos, manda el del Pod.
- `kubectl create token <sa>` emite un token temporal a mano.
- El cierre usa un Pod `web` sin `automountServiceAccountToken: false` (si no, el `ls` falla porque la ruta no existe).
