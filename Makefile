# Uso:
#   make build                      -> construye la imagen
#   make preview EP=ep03_rbac       -> render rápido (baja calidad)
#   make render  EP=ep03_rbac       -> render final 1080x1920
#   make frame   EP=ep03_rbac       -> solo el último cuadro (PNG)
#   make voz     EP=ep04_rbac2      -> voz ElevenLabs + tiempos (FORCE=1 regenera)
#   make srt     EP=ep04_rbac2      -> subtítulos .srt desde la alineación (sin gastar créditos)
#   make final   EP=ep04_rbac2      -> render final y copia a salida/<EP>.mp4 (+ .srt)

IMAGE ?= codepunk-manim:dev
EP    ?= ep03_rbac
SCENE ?= Escena
FILE  := episodios/$(EP)/escena.py

# Contenedor endurecido: sin red, sin capabilities, sin escalar privilegios,
# mismo uid que tu usuario para que los MP4 te pertenezcan.
RUN := podman run --rm \
	--userns=keep-id \
	--network=none \
	--cap-drop=ALL \
	--security-opt=no-new-privileges \
	-v $(CURDIR):/manim:Z \
	$(IMAGE)

.PHONY: build preview render frame voz srt final clean

build:
	podman build -t $(IMAGE) .

preview:
	$(RUN) manim -ql --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

render:
	$(RUN) manim -qh --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

frame:
	$(RUN) manim -s -qh --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

# Corre en el host (necesita red); el contenedor de render sigue sin red.
voz:
	python3 tools/voz.py $(EP) $(if $(FORCE),--force,)
	python3 tools/subtitulos.py $(EP)

srt:
	python3 tools/subtitulos.py $(EP)

final: render
	mkdir -p salida
	cp media/$(EP)/videos/escena/1920p60/$(SCENE).mp4 salida/$(EP).mp4
	@if [ -f audio/$(EP)/subtitulos.srt ]; then cp audio/$(EP)/subtitulos.srt salida/$(EP).srt; echo "-> salida/$(EP).srt"; fi
	@echo "-> salida/$(EP).mp4"

clean:
	rm -rf media/*/
