# EP03 · RBAC I — RBAC no tiene *deny*

Basado en las notas manuales de "Seguridad · ① RBAC". **Publicado** (finales de noviembre de 2026).

- **Lo que se dice:** la narración de abajo, el texto exacto que se mandó a ElevenLabs. Este episodio es anterior a `narracion.txt` y `make voz`, así que el texto vive aquí.
- **Lo que se ve:** la tabla "Pantalla por marca". Cada fila dice qué aparece cuando la voz llega a cada marca.
- **Cuándo:** los tiempos se midieron a mano sobre la voz con `ffmpeg silencedetect` y están fijos en el diccionario `T` de `escena.py`. La voz dura 60.7 s y el video 62.3 s con el outro.

## Pantalla por marca

| Fase en `escena.py` | Marca | Pantalla |
|---|---|---|
| `gancho()` | `gancho` | "RBAC no tiene **deny**"; *deny* se tacha al decir "denegar" (`solo_permitir` − 1.3 s) |
| | `solo_permitir` | "Solo existe permitir." |
| `la_regla()` | `regla` | etiqueta "1 La regla" + YAML del Role `pod-reader` |
| | `api_group` | resalta `apiGroups` (ámbar) |
| | `recursos` | resalta `resources` (ámbar) |
| | `verbos` | resalta `verbs` (verde): get · list · watch |
| | `core` | `""` → core: pods, services, configmaps |
| | `apps` | `"apps"` → deployments |
| `el_binding()` | `binding` | el Role se encoge arriba; resalta `kind: Role` + `namespace: dev` (azul) |
| | `rolebinding` | YAML del RoleBinding; `roleRef` → Role con flecha (verde) |
| | `sa` | resalta `subjects` (ámbar) → chip ServiceAccount `ci-bot` |
| `evaluacion()` | `evaluacion` | ServiceAccount → Role · kube-apiserver (authz: RBAC); el paquete viaja al API (`permitido` − 2.3 s) |
| | `permitido` | `GET /pods` ✓ permitido |
| | `borrar` | `DELETE /pods/web` ✗ 403 Forbidden |
| | `no_prohibido` | "No está prohibido." |
| | `nadie` | "Nadie lo permitió." |
| `aditivo()` | `aditivo` | pod-reader (verbs verdes) + pod-deleter (`delete` azul) |
| | `se_suman` | = permisos efectivos de ci-bot: get · list · watch · delete |
| | `nunca_resta` | `DELETE /pods/web` ✓ + "Los permisos se suman. Nunca restan." |
| `cierre()` | `cierre` | `kubectl auth can-i delete pods --as=system:serviceaccount:dev:ci-bot` → yes |
| outro | `outro` · `codepunk` | outro común (`k8sviz.outro_logo`): Síguenos para más + logo + por Alain Maza + @codepunk.digital |

## Narración (texto enviado a ElevenLabs)

> En el RBAC de Kubernetes no existe "denegar". Solo existe "permitir".
>
> Todo empieza con una rule: la cual indica qué API group, qué recursos y qué verbos afectará. Las comillas vacías son el grupo core: pods, services, configmaps. Mientras que "apps" es para deployments.
>
> Esa rule vive en un Role, que da permisos dentro de un namespace. El RoleBinding se la asigna a alguien, por ejemplo al ServiceAccount de un pipeline.
>
> En este ejemplo, Si la service account llamada ci-bot pide la lista de Pods: ¡permitido! ¿Borrar uno? ¡403!. No porque algo lo prohíba, sino porque nadie lo permitió.
>
> ¿Y si le asigno otro Role con delete? ¡Los permisos se suman! RBAC es aditivo: nunca resta.
>
> Compruébalo sin romper nada con este comando de quiubcitiel.
>
> ¡Siguenos para mas contenido educativo como este! CodePunk

## Colores en los YAML
- Ámbar: *qué* (apiGroups, resources) y *a quién* (subjects)
- Verde: *qué acciones* (verbs) y el enlace roleRef → Role
- Azul: alcance (kind: Role + namespace) y el permiso extra (delete)

## Notas
- Voz generada con ElevenLabs: publica solo audio generado con un plan de pago (licencia comercial).
- En LinkedIn pega los dos YAML completos en el texto del post.
