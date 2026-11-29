# Imagen de render de codepunk.
# Fija MANIM_TAG a una versión concreta cuando la pruebes (ej. v0.19.0) para builds reproducibles.
ARG MANIM_TAG=stable
FROM docker.io/manimcommunity/manim:${MANIM_TAG}

USER root
# Tipografías de la marca (Inter + JetBrains Mono)
RUN apt-get update \
 && apt-get install -y --no-install-recommends fonts-inter fonts-jetbrains-mono \
 && fc-cache -f \
 && rm -rf /var/lib/apt/lists/*

# Dependencias Python extra (fase 3: manim-voiceover, etc.)
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# De vuelta al usuario sin privilegios de la imagen base (uid 1000)
USER 1000
ENV PYTHONPATH=/manim
WORKDIR /manim
