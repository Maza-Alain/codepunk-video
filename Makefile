# Uso:
#   make build                      -> construye la imagen
#   make preview EP=ep03_rbac       -> render rápido (baja calidad)
#   make render  EP=ep03_rbac       -> render final 1080x1920
#   make frame   EP=ep03_rbac       -> solo el último cuadro (PNG)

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

.PHONY: build preview render frame clean

build:
	podman build -t $(IMAGE) .

preview:
	$(RUN) manim -ql --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

render:
	$(RUN) manim -qh --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

frame:
	$(RUN) manim -s -qh --disable_caching $(FILE) $(SCENE) --media_dir media/$(EP)

clean:
	rm -rf media/*/
