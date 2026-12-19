# Jenkins en codepunk-build

```
codepunk-build (Hetzner CX33, solo accesible por Tailscale)
├─ jenkins (controller)  contenedor Podman rootless, Quadlet, 127.0.0.1:8080
│                        guarda credenciales; 0 ejecutores propios
│                        https://codepunk-build.<tailnet>.ts.net  (tailscale serve)
└─ codepunk-host (agente) usuario codepunk del host, 1 ejecutor
                          corre make voz / preview / final con Podman rootless
```

## 1. Controller
```bash
mkdir -p ~/.config/containers/systemd
cp infra/jenkins/jenkins.container ~/.config/containers/systemd/
systemctl --user daemon-reload
systemctl --user start jenkins          # la 1a vez descarga la imagen
systemctl --user status jenkins
podman exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

## 2. Publicarlo solo en tu tailnet (HTTPS)
```bash
sudo tailscale serve --bg 8080
tailscale serve status        # muestra la URL https://codepunk-build.<tailnet>.ts.net
```
Habilita HTTPS en el panel de Tailscale si te lo pide (DNS → HTTPS Certificates).

## 3. Asistente inicial (desde el navegador)
- Pega la contraseña inicial.
- *Select plugins to install*: Git, Pipeline, Credentials Binding, Timestamper, Workspace Cleanup.
- Crea tu usuario admin.
- Jenkins URL: la de `tailscale serve`.
- *Manage Jenkins → Nodes → Built-In Node*: **Number of executors = 0**.

## 4. Agente
En Jenkins: *Manage Jenkins → Nodes → New Node*
- Name `codepunk-host`, Permanent Agent
- Executors **1**, Remote root `/home/codepunk/jenkins-agent`, Labels `podman`
- Launch method: *Launch agent by connecting it to the controller*, con **Use WebSocket**

Copia el *secret* que muestra la página del nodo y en el servidor:
```bash
sudo apt install -y openjdk-21-jre-headless
mkdir -p ~/.config/jenkins-agent ~/.config/systemd/user
echo 'PEGA_EL_SECRET' > ~/.config/jenkins-agent/secret && chmod 600 ~/.config/jenkins-agent/secret
cp infra/jenkins/jenkins-agent.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now jenkins-agent   # jenkins arranca solo por el [Install] del Quadlet
journalctl --user -u jenkins-agent -n 20     # debe decir "Connected"
```

## Notas
- `loginctl enable-linger codepunk` (ya lo hace el cloud config) mantiene ambos servicios vivos sin sesión abierta y los arranca al reiniciar.
- Jenkins no publica ningún puerto a internet: escucha en 127.0.0.1 y el firewall de Hetzner no abre nada.
- `AutoUpdate=registry` permite actualizar con `podman auto-update` (manual o con su timer).

## 5. Job `reel`
1. Datos fuera de git, compartidos entre builds y tu clon manual:
   ```bash
   mkdir -p ~/codepunk-data
   mv ~/reels/codepunk-video/audio ~/codepunk-data/audio
   ln -s ~/codepunk-data/audio ~/reels/codepunk-video/audio
   ```
2. Credencial: *Manage Jenkins → Credentials → System → Global → Add Credentials*
   - Kind **Secret text**, ID **`elevenlabs-api-key`**, Secret = tu API key de ElevenLabs.
   - Luego puedes borrar la key del `.env` del servidor.
3. *Nueva tarea* → `reel` → **Pipeline** →
   Definition *Pipeline script from SCM* · SCM Git ·
   URL `https://github.com/Maza-Alain/codepunk-video.git` · Branch `*/main` · Script Path `Jenkinsfile`.
4. Guarda, corre **Construir ahora** una vez (Jenkins lee los parámetros) y después **Build with Parameters**.

El MP4 y el `.srt` quedan como artefactos del build (descargables desde el cel). En la siguiente fase se suben también a Drive.

## 6. Salida a Google Drive (rclone)
Alcance **`drive.file`**: rclone solo ve y modifica lo que él mismo crea; no tiene acceso al resto del Drive.

En el servidor:
```bash
sudo apt install -y rclone
rclone config
```
Respuestas:
- `n` (new remote) → name **`gdrive`** → storage **`drive`**
- client_id y client_secret: vacíos (Enter)
- scope: **`drive.file`** (la opción "Access to files created by rclone only")
- service_account_file: vacío · Edit advanced config: `n`
- **Use web browser to automatically authenticate?** → `n` (el servidor no tiene navegador).
  rclone imprime un comando `rclone authorize "drive" "eyJ..."`: córrelo **en tu laptop**
  (instala rclone con `winget install Rclone.Rclone`), inicia sesión en el navegador y pega
  en el servidor el token que te devuelve.
- Shared Drive: `n` → `y` para guardar → `q`

Prueba:
```bash
chmod 600 ~/.config/rclone/rclone.conf
rclone mkdir gdrive:codepunk
rclone lsd gdrive:            # debe listar "codepunk"
```
El pipeline sube `salida/*` a `codepunk/<EP>/`. Si el remoto `gdrive` no existe, la etapa se omite sin fallar.
