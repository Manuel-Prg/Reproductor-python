import os
import wave

try:
    import pygame
    pygame.mixer.init()
    AUDIO = True
except Exception:
    AUDIO = False

# =========================================================================
# CAMBIO: SOPORTE OPCIONAL DE MUTAGEN PARA LEER DURACIÓN REAL DE AUDIOS
# =========================================================================
# - Qué se agregó: Importación protegida de 'mutagen.File' para obtener la
#   duración en segundos de archivos .mp3, .ogg, .flac y .wav sin cargar el
#   audio completo en memoria. Si mutagen aún no está instalado, la app sigue
#   funcionando y usa 'wave' como respaldo para archivos .wav.
try:
    from mutagen import File as MutagenFile
    MUTAGEN_DISPONIBLE = True
    print("[Metadatos] mutagen disponible para lectura de duración.")
except Exception as error_mutagen:
    MutagenFile = None
    MUTAGEN_DISPONIBLE = False
    print(f"[Metadatos] mutagen NO disponible ({error_mutagen}). Solo respaldo .wav activo.")


def formatear_duracion(segundos) -> str:
    """Convierte una cantidad de segundos a formato legible 'm:ss'.

    Utiliza divmod(segundos, 60) para obtener minutos y segundos restantes.

    Parámetros:
        segundos (int | float): Duración total en segundos.

    Retorna:
        str: Cadena formateada como 'm:ss' (por ejemplo, '3:05').
    """
    total_segundos = max(0, int(segundos))
    minutos, seg = divmod(total_segundos, 60)
    return f"{minutos}:{seg:02d}"


# =========================================================================
# CAMBIO: DOCUMENTACIÓN DETALLADA DE FUNCIONES DE AUDIO
# =========================================================================
# - Qué se cambió:
#   Se añadieron docstrings y comentarios explicativos a la clase AudioPlayer
#   y a cada uno de sus métodos (reproducir, pausar, reanudar, ajustar_volumen),
#   detallando qué hace cada función, sus parámetros y el manejo del subsistema de audio.

class AudioPlayer:
    """Controlador del motor de audio basado en Pygame Mixer."""

    def reproducir(self, ruta):
        """Carga y reproduce un archivo de audio desde la ruta especificada.

        Verifica primero si el subsistema de audio fue inicializado correctamente
        y si el archivo físico existe en el almacenamiento antes de intentar cargarlo.

        Parámetros:
            ruta (str): Ruta absoluta o relativa al archivo (.mp3, .wav, .ogg).
        """
        if AUDIO and ruta and os.path.exists(ruta):
            pygame.mixer.music.load(ruta)
            pygame.mixer.music.play()

    def pausar(self):
        """Pausa la reproducción de la canción actual si el audio está activo."""
        if AUDIO:
            pygame.mixer.music.pause()

    def reanudar(self):
        """Reanuda la reproducción desde el punto exacto donde fue pausada."""
        if AUDIO:
            pygame.mixer.music.unpause()

    def ajustar_volumen(self, val):
        """Modifica el volumen general de reproducción de la música.

        Parámetros:
            val (float | str): Nivel de volumen comprendido entre 0.0 (silencio) y 1.0 (máximo).
        """
        if AUDIO:
            pygame.mixer.music.set_volume(float(val))

    # =========================================================================
    # CAMBIO: CONSULTA DE ESTADO, POSICIÓN Y DURACIÓN DEL MOTOR DE AUDIO
    # =========================================================================
    # - Qué se agregó:
    #   1. esta_reproduciendo(): Envuelve pygame.mixer.music.get_busy().
    #   2. obtener_posicion_ms(): Envuelve pygame.mixer.music.get_pos().
    #   3. obtener_duracion_segundos(): Lee la duración total con mutagen
    #      (o el módulo estándar 'wave' para archivos .wav).
    def esta_reproduciendo(self) -> bool:
        """Indica si el motor de audio tiene una pista activa actualmente.

        Envuelve pygame.mixer.music.get_busy(). Devuelve True mientras la pista
        siga sonando (o en pausa) y False cuando se detiene o termina.

        Retorna:
            bool: True si hay reproducción activa, False en caso contrario.
        """
        if not AUDIO:
            return False
        return bool(pygame.mixer.music.get_busy())

    def obtener_posicion_ms(self) -> int:
        """Obtiene el tiempo transcurrido de la pista actual en milisegundos.

        Envuelve pygame.mixer.music.get_pos().

        Retorna:
            int: Milisegundos reproducidos desde el inicio de la pista, o -1 si
                 no hay audio cargado o el subsistema de audio no está activo.
        """
        if not AUDIO:
            return -1
        return int(pygame.mixer.music.get_pos())

    def obtener_duracion_segundos(self, ruta) -> float:
        """Obtiene la duración total de un archivo de audio en segundos.

        Usa 'mutagen' para leer metadatos de .mp3, .ogg, .flac y .wav sin
        cargar el archivo completo en memoria. Incluye respaldo nativo con
        'wave' para archivos .wav si mutagen no está instalado.

        Parámetros:
            ruta (str): Ruta al archivo de audio en disco.

        Retorna:
            float: Duración en segundos, o 0.0 si no se pudo determinar.
        """
        if not ruta or not os.path.exists(ruta):
            print(f"[Metadatos] Archivo no encontrado: {ruta}")
            return 0.0

        nombre_archivo = os.path.basename(ruta)

        if MUTAGEN_DISPONIBLE and MutagenFile is not None:
            try:
                audio = MutagenFile(ruta)
                if audio is not None and getattr(audio, "info", None) is not None:
                    duracion = float(getattr(audio.info, "length", 0.0) or 0.0)
                    print(
                        f"[Metadatos] mutagen ({type(audio).__name__}) -> "
                        f"'{nombre_archivo}': {duracion:.2f}s ({formatear_duracion(duracion)})"
                    )
                    return duracion
                print(f"[Metadatos] mutagen no reconoció metadatos para '{nombre_archivo}' (audio={audio}).")
            except Exception as error:
                print(f"[Metadatos] Error leyendo '{nombre_archivo}' con mutagen: {error}")
        else:
            print(f"[Metadatos] mutagen no instalado; omitiendo lectura de '{nombre_archivo}'.")

        # Respaldo estándar para archivos .wav si mutagen no está disponible
        if ruta.lower().endswith(".wav"):
            try:
                with wave.open(ruta, "rb") as archivo_wav:
                    tasa = archivo_wav.getframerate()
                    if tasa > 0:
                        duracion = archivo_wav.getnframes() / float(tasa)
                        print(
                            f"[Metadatos] wave -> '{nombre_archivo}': "
                            f"{duracion:.2f}s ({formatear_duracion(duracion)})"
                        )
                        return duracion
            except Exception as error:
                print(f"[Metadatos] Error leyendo WAV '{nombre_archivo}': {error}")

        print(f"[Metadatos] No se pudo obtener duración para '{nombre_archivo}', usando 0:00.")
        return 0.0

