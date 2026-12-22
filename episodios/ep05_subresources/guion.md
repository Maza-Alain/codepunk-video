# EP05 · Subresources — Ves el Pod, pero no sus logs

Basado en las notas manuales de "Seguridad · ① RBAC" (subresources: `pods/log`, `deployments/scale`, `deployments/status`), ampliado con `pods/exec` y `pods/portforward`, que son de los más usados.

- **Lo que se dice:** `narracion.txt`, texto exacto para ElevenLabs. Es la única fuente de la narración (estado: **borrador**).
- **Lo que se ve:** la tabla de abajo. Cada fila dice qué aparece cuando la voz llega a cada `{marca}`.
- **Cuándo:** `make voz EP=ep05_subresources` → `audio/ep05_subresources/tiempos.json`.
- **Duración objetivo:** 61–65 s con el outro (~150 palabras). Si queda corta o larga, se ajusta el texto, no la velocidad.

## Pantalla por marca

| Fase en `escena.py` | Marca | Pantalla |
|---|---|---|
| `gancho()` | `gancho` | ServiceAccount ci-bot · `kubectl get pods` → ✓ permitido |
| | `logs_403` | `kubectl logs web` → ✗ 403 Forbidden |
| `subresource()` | `ruta` | Pod `web` y su ruta en el API; se agrega `/log` en ámbar → "subresource" |
| | `rbac_aparte` | `pods` ≠ `pods/log`: dos recursos distintos para RBAC |
| | `pods_log` | se resalta `pods/log` |
| `tabla()` | `tabla` | etiqueta "2 Los más usados"; tabla vacía: subresource · verbo · kubectl |
| | `t_log` | `pods/log` · get · logs |
| | `t_exec` | `pods/exec` · create · exec |
| | `t_pf` | `pods/portforward` · create · port-forward |
| | `t_scale` | `deployments/scale` · update/patch · scale |
| `trampa()` | `trampa` | etiqueta "3 La trampa"; se marca la fila de exec · "exec ≠ get" |
| | `trampa_porque` | "abrir una sesión = crear" |
| | `trampa_rol` | "Rol de solo lectura" con `pods/exec` ✗ |
| `regla()` | `regla` | YAML del Role `log-reader` (kind + namespace en azul) |
| | `r_resources` | `resources: ["pods", "pods/log"]` en ámbar |
| | `r_verbs` | `verbs: ["get", "list"]` en verde |
| `cierre()` | `cierre` | etiqueta "5 Pruébalo" |
| | `cmd_role` | `kubectl create role log-reader --verb=get,list --resource=pods,pods/log -n dev` → created |
| | `cmd_can` | `kubectl auth can-i get pods --subresource=log -n dev --as=system:serviceaccount:dev:ci-bot` → yes |
| outro | `outro` · `codepunk` | outro común (`k8sviz.outro_logo`) |

## Colores
- Ámbar: el subresource (qué)
- Verde: los verbos (acciones)
- Azul: alcance (kind: Role + namespace)
- Rojo: lo que se niega o no se debe dar (403, `pods/exec` en un rol de solo lectura)

## Notas técnicas
- En RBAC un subresource se escribe `recurso/subrecurso` dentro de `resources`. Tener `pods` no incluye `pods/log`.
- Verbos: `kubectl logs` → get `pods/log`; `kubectl exec` y `kubectl attach` → create `pods/exec` / `pods/attach`; `kubectl port-forward` → create `pods/portforward`; `kubectl scale` → update/patch `deployments/scale`. `*/status` lo usan sobre todo los controllers.
- `kubectl create role` acepta subresources: `--resource=pods,pods/log`.
- Verificar: `kubectl auth can-i get pods --subresource=log ...` (o `can-i get pods/log`).
- El `yes` del cierre supone que `log-reader` ya está ligado a ci-bot con un RoleBinding; en pantalla va la nota "(+ un RoleBinding del Role a ci-bot)".
- Subtítulos: "pods diagonal log" saldrá tal cual en el .srt (la fonética reemplaza palabras sueltas). Si ElevenLabs lee bien `pods/log`, escríbelo así en la narración y se ve bien en ambos.
- Para LinkedIn: con `--dry-run=client -o yaml` el primer comando imprime el YAML del Role.
