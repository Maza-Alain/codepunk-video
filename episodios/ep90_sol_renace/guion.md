# EP90 · El Sol que renace (solsticio de invierno)

Video personal, fuera de la serie de Kubernetes. Los números 90+ quedan para especiales.

- **Lo que se dice:** `narracion.txt`.
- **Duración:** ~70 s de voz estimados + ~3 s de outro en silencio.
- **Outro:** solo logo y "por Alain Maza" (`sigue=False, arroba=False`).

| Fase en `escena.py` | Marca | Pantalla |
|---|---|---|
| `gancho()` | `gancho` | Noche estrellada y horizonte · "La noche más larga" |
| | `regreso` | Una línea de luz se abre en el horizonte |
| `eje()` | `eje` | La Tierra recorre su órbita de junio a diciembre con el eje fijo |
| | `contrario` | Acercamiento a diciembre: el norte apunta lejos del Sol; paralelos ladeados · 23.4° · punto de México |
| | `bajo` | Vista desde el suelo en México: el Sol baja de 86° (junio) a 47° (diciembre) · "Sol más bajo" |
| | `cortos` | "días más cortos" |
| `descenso()` | `descenso` | El arco diario del Sol baja desde el de junio |
| | `fondo` | Se rotula "diciembre"; el Sol va frenando |
| | `quieto` | El Sol queda inmóvil |
| | `solsticio` | "SOLSTICIO · Sol quieto" |
| `muerte()` | `muerte` | El Sol se apaga |
| `renace()` | `renace` | Se enciende y su arco vuelve a subir |
| | `invicto` | El Sol al centro con rayos · "SOL INVICTO" |
| | `vence` | El cielo se aclara y las estrellas se van |
| | `triunfo` | "El triunfo de la luz"; los rayos giran |
| `cierre()` | `cierre` | De nuevo la noche y la línea de luz |
| | `segundos` | El Sol asoma muy despacio |
| | `salir` | "La luz siempre vuelve a salir" |

## Notas
- El arco baja con la forma de un coseno, como la declinación solar: por eso frena solo al llegar a diciembre.
- Alturas del Sol a mediodía usadas para los arcos (CDMX, 19.4° N): ~86° en junio y ~47° en diciembre.
- La fiesta romana del nacimiento del Sol Invicto era el 25 de diciembre.
