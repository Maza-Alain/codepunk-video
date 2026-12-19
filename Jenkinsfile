// Pipeline de un Reel: voz (si hace falta) → render → subtítulos → artefactos.
// Corre en el agente `codepunk-host` (usuario codepunk, Podman rootless).
//
// Lo que no está en git (voces, tiempos, alineación) vive fuera del workspace,
// en DATA, para que sobreviva entre builds y a la limpieza del workspace.
// El contenedor de render solo ve el workspace, así que antes de renderizar
// se copia audio/<EP> al workspace y, si se generó voz nueva, se guarda de vuelta.

pipeline {
    agent { label 'podman' }

    parameters {
        string(name: 'EP', defaultValue: 'ep04_rbac2', description: 'Carpeta del episodio en episodios/ (ej. ep05_subresources)')
        choice(name: 'MODO', choices: ['preview', 'final'], description: 'preview = rápido (15 fps) · final = 1080x1920 a 60 fps')
        booleanParam(name: 'REGENERAR_VOZ', defaultValue: false, description: 'Pedir una toma nueva a ElevenLabs aunque el texto no haya cambiado (gasta créditos)')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 40, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '10'))
    }

    environment {
        DATA = '/home/codepunk/codepunk-data'
        // Los parámetros se pasan explícitos al shell: en el primer build (y al
        // agregar parámetros nuevos) Jenkins no los exporta como variables.
        EP   = "${params.EP ?: 'ep04_rbac2'}"
        MODO = "${params.MODO ?: 'preview'}"
    }

    stages {
        stage('Preparar') {
            steps {
                script {
                    if (!(env.EP ==~ /ep\d{2}_[a-z0-9_]+/)) {
                        error "EP inválido: '${env.EP}' (formato epXX_tema)"
                    }
                    if (!fileExists("episodios/${env.EP}/escena.py")) {
                        error "No existe episodios/${env.EP}/escena.py"
                    }
                    currentBuild.displayName = "#${env.BUILD_NUMBER} ${env.EP} · ${env.MODO}"
                }
                sh '''
                    mkdir -p "$DATA/audio/$EP" "audio/$EP"
                    cp -a "$DATA/audio/$EP/." "audio/$EP/" 2>/dev/null || true
                    rm -rf "media/$EP" salida
                    make build
                '''
            }
        }

        stage('Voz') {
            when { expression { fileExists("episodios/${env.EP}/narracion.txt") } }
            environment {
                REGENERAR_VOZ_FLAG = "${params.REGENERAR_VOZ ? 'FORCE=1' : ''}"
            }
            steps {
                withCredentials([string(credentialsId: 'elevenlabs-api-key', variable: 'ELEVENLABS_API_KEY')]) {
                    sh 'make voz EP="$EP" ${REGENERAR_VOZ_FLAG}'
                }
                // Guarda la voz, tiempos, alineación y .srt fuera del workspace
                sh 'cp -a "audio/$EP/." "$DATA/audio/$EP/"'
            }
        }

        stage('Render') {
            steps {
                script {
                    if (env.MODO == 'final') {
                        sh 'make final EP="$EP"'
                    } else {
                        sh '''
                            make preview EP="$EP"
                            mkdir -p salida
                            mp4=$(find "media/$EP/videos" -name 'Escena.mp4' -not -path '*partial*' | head -1)
                            cp "$mp4" "salida/${EP}_preview.mp4"
                            if [ -f "audio/$EP/subtitulos.srt" ]; then cp "audio/$EP/subtitulos.srt" "salida/$EP.srt"; fi
                        '''
                    }
                }
                sh '''
                    for f in salida/*.mp4; do
                        d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
                        echo "Duración de $f: ${d} s"
                    done
                '''
            }
        }
        stage('Drive') {
            // Usa el remoto `gdrive` del rclone del usuario codepunk (~/.config/rclone/rclone.conf),
            // con alcance drive.file: solo ve lo que el propio rclone creó.
            steps {
                sh '''
                    if ! rclone listremotes 2>/dev/null | grep -qx 'gdrive:'; then
                        echo "rclone sin remoto gdrive: se omite la subida (ver infra/jenkins/README.md)"
                        exit 0
                    fi
                    rclone copy salida/ "gdrive:codepunk/$EP/" --stats-one-line --stats=0
                    echo "Subido a Drive: codepunk/$EP/"
                    rclone lsl "gdrive:codepunk/$EP/"
                '''
            }
        }
    }

    post {
        success {
            archiveArtifacts artifacts: 'salida/*', fingerprint: true
        }
        cleanup {
            // Los renders pesan: no se quedan en el workspace
            sh 'rm -rf media/*/ || true'
        }
    }
}
