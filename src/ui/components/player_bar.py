import os
import tkinter as tk
from tkinter import ttk
from src.config.styles import COLOR_BAR_BG, COLOR_PURPLE, COLOR_PURPLE_LIGHT, ICONS_DIR


class PlayerBar(tk.Frame):
    """Barra inferior con controles de reproducción, navegación de pistas, volumen y favoritos."""

    # =========================================================================
    # CAMBIO: CALLBACKS PARA NAVEGACIÓN DE PISTAS (ANTERIOR / SIGUIENTE)
    # =========================================================================
    # - Qué se cambió: Se agregaron los parámetros opcionales 'on_prev' y
    #   'on_next' en el constructor para conectar los botones btn_prev y btn_next
    #   con la lógica de navegación de AppMusicPlayer sin acoplar la vista.
    def __init__(self, master, on_toggle_play, on_volume, on_toggle_fav=None, on_prev=None, on_next=None):
        """Inicializa la barra inferior de controles.

        Parámetros:
            master (tk.Widget): Widget contenedor principal.
            on_toggle_play (callable): Callback al presionar Play/Pausa.
            on_volume (callable): Callback al mover la escala de volumen.
            on_toggle_fav (callable, opcional): Callback al presionar el botón Me Gusta/Favorito.
            on_prev (callable, opcional): Callback al presionar Pista Anterior.
            on_next (callable, opcional): Callback al presionar Pista Siguiente.
        """
        super().__init__(master, bg=COLOR_BAR_BG, height=75)
        self.pack_propagate(False)


        # =========================================================================
        # CARGA DE ÍCONOS SVG PARA PLAYER BAR
        # =========================================================================
        # Configuración extra general para SVGs:
        # 1. En Tkinter 9.0+ (Python 3.14+), tk.PhotoImage soporta .svg nativamente.
        #    Si se utiliza una versión anterior de Python/Tkinter (Tk 8.6), se debe
        #    instalar 'tksvg' (pip install tksvg) o convertir los archivos a .png.
        # 2. Retención de referencia: Cada PhotoImage debe guardarse en un atributo
        #    de la instancia (self.icon_*) o en el widget (.image) para evitar que
        #    el recolector de basura (Garbage Collector) de Python lo destruya en memoria.
        # 3. Rutas seguras: Se usa ICONS_DIR para resolver la ruta absoluta del archivo.
        self.icon_heart = tk.PhotoImage(file=os.path.join(ICONS_DIR, "favorite.png"))
        self.icon_prev = tk.PhotoImage(file=os.path.join(ICONS_DIR, "skip_previous.png"))
        self.icon_play = tk.PhotoImage(file=os.path.join(ICONS_DIR, "play_arrow.png"))
        self.icon_pause = tk.PhotoImage(file=os.path.join(ICONS_DIR, "pause.png"))
        self.icon_next = tk.PhotoImage(file=os.path.join(ICONS_DIR, "skip_next.png"))
        self.icon_volume = tk.PhotoImage(file=os.path.join(ICONS_DIR, "volume_up.png"))

        # Controles centrales
        controles = tk.Frame(self, bg=COLOR_BAR_BG)
        controles.pack(pady=(6, 2))

        # CAMBIO 1: Botón Me Gusta / Favorito (heart.svg)
        # - Cómo se reemplazó: Se sustituyó el texto '♡' por 'image=self.icon_heart'.
        # - Configuración extra:
        #   * Se removió el parámetro 'font' porque la imagen SVG define sus propias dimensiones vectoriales (20x20).
        #   * Se asignó 'btn_fav.image = self.icon_heart' para prevenir la recolección de basura.
        # =========================================================================
        # CAMBIO: CONEXIÓN DEL BOTÓN FAVORITO CON LA ACCIÓN DE BASE DE DATOS
        # =========================================================================
        # - Qué se cambió: Se asignó el parámetro 'command=on_toggle_fav'.
        #   Al hacer clic sobre el corazón, se ejecuta la función controladora
        #   para actualizar el campo 'favorito' de la canción actual en SQLite.
        self.btn_fav = tk.Button(
            controles,
            image=self.icon_heart,
            bg=COLOR_BAR_BG,
            activebackground=COLOR_BAR_BG,
            bd=0,
            cursor="hand2",
            command=on_toggle_fav
        )
        self.btn_fav.image = self.icon_heart
        self.btn_fav.grid(row=0, column=0, padx=8)


        # CAMBIO 2: Botón Pista Anterior (prev.svg)
        # - Cómo se reemplazó: Se sustituyó el texto '◀' por 'image=self.icon_prev'.
        # - Configuración extra:
        #   * Se eliminó 'font' y 'fg' para usar la representación vectorial del SVG.
        #   * prev.svg tiene relleno blanco (#ffffff).
        #   * Se mantiene la referencia 'btn_prev.image = self.icon_prev'.
        # =========================================================================
        # CAMBIO: CONEXIÓN DEL BOTÓN PISTA ANTERIOR CON EL CALLBACK 'on_prev'
        # =========================================================================
        # - Qué se cambió: Se asignó 'command=on_prev' para que al hacer clic
        #   se ejecute la función que reproduce la pista previa en la lista actual.
        self.btn_prev = tk.Button(
            controles,
            image=self.icon_prev,
            bg=COLOR_BAR_BG,
            activebackground=COLOR_BAR_BG,
            bd=0,
            cursor="hand2",
            command=on_prev
        )
        self.btn_prev.image = self.icon_prev
        self.btn_prev.grid(row=0, column=1, padx=6)

        # CAMBIO 3: Botón Play / Pausa (play.svg y pause.svg)
        # - Cómo se reemplazó: Se sustituyó el texto '▶' por 'image=self.icon_play'.
        # - Configuración extra:
        #   * ¡MUY IMPORTANTE!: Se eliminó el parámetro 'width=3' original. En Tkinter,
        #     con texto 'width=3' equivale a 3 caracteres, pero con 'image' equivale a 3 PÍXELES,
        #     lo que cortaría la imagen.
        #   * Contraste de color: play.svg tiene relleno blanco (#ffffff). Si el fondo
        #     fuera blanco (#FFFFFF), el ícono sería invisible. Por ello, se le asigna
        #     'bg=COLOR_PURPLE', lo que garantiza alto contraste y destaca el botón principal.
        #   * Se añadió padding (padx=6, pady=4) para crear un botón cómodo y estilizado.
        self.btn_play = tk.Button(
            controles,
            image=self.icon_play,
            bg=COLOR_PURPLE,
            activebackground=COLOR_PURPLE_LIGHT,
            bd=0,
            relief="flat",
            padx=6,
            pady=4,
            cursor="hand2",
            command=on_toggle_play
        )
        self.btn_play.image = self.icon_play
        self.btn_play.grid(row=0, column=2, padx=8)

        # CAMBIO 4: Botón Pista Siguiente (next.svg)
        # - Cómo se reemplazó: Se sustituyó el texto '▶' por 'image=self.icon_next'.
        # - Configuración extra:
        #   * Se removió 'font' y se conserva 'btn_next.image = self.icon_next' para el GC.
        # =========================================================================
        # CAMBIO: CONEXIÓN DEL BOTÓN PISTA SIGUIENTE CON EL CALLBACK 'on_next'
        # =========================================================================
        # - Qué se cambió: Se asignó 'command=on_next' para que al hacer clic
        #   se ejecute la función que avanza a la siguiente canción de la lista.
        self.btn_next = tk.Button(
            controles,
            image=self.icon_next,
            bg=COLOR_BAR_BG,
            activebackground=COLOR_BAR_BG,
            bd=0,
            cursor="hand2",
            command=on_next
        )
        self.btn_next.image = self.icon_next
        self.btn_next.grid(row=0, column=3, padx=6)

        # Barra de progreso y volumen
        # =========================================================================
        # CAMBIO: REFERENCIAS A WIDGETS DE TIEMPO Y SLIDER DE PROGRESO
        # =========================================================================
        # - Qué se cambió: Se guardaron en atributos de instancia
        #   (self.lbl_tiempo_actual, self.slider_progreso, self.lbl_duracion)
        #   para poder actualizar los tiempos y la posición del slider en tiempo real.
        track = tk.Frame(self, bg=COLOR_BAR_BG)
        track.pack(fill="x", padx=35, pady=(2, 6))

        self.lbl_tiempo_actual = tk.Label(track, text="0:00", bg=COLOR_BAR_BG, font=("Segoe UI", 8))
        self.lbl_tiempo_actual.pack(side="left", padx=5)

        self.slider_progreso = ttk.Scale(track, from_=0, to=100, orient="horizontal")
        self.slider_progreso.pack(side="left", fill="x", expand=True, padx=8)

        self.lbl_duracion = tk.Label(track, text="0:00", bg=COLOR_BAR_BG, font=("Segoe UI", 8))
        self.lbl_duracion.pack(side="left", padx=5)

        # CAMBIO 5: Ícono de volumen (volume.svg)
        # - Cómo se reemplazó: Se sustituyó el emoji '🔊' por 'image=self.icon_volume' en el Label.
        # - Configuración extra:
        #   * Se guarda 'lbl_volume.image = self.icon_volume' para evitar recolección de basura.
        lbl_volume = tk.Label(track, image=self.icon_volume, bg=COLOR_BAR_BG)
        lbl_volume.image = self.icon_volume
        lbl_volume.pack(side="left", padx=(18, 4))

        ttk.Scale(track, from_=0, to=1, orient="horizontal", value=0.7, length=120, command=on_volume).pack(side="left", padx=5)

    def set_play_icon(self, reproduciendo):
        """Alterna el ícono del botón central entre Play y Pausa.

        Parámetros:
            reproduciendo (bool): True si la pista está sonando (muestra pausa),
                                 False si está detenida/pausada (muestra play).
        """
        # Configuración extra para alternancia de íconos:
        # Se cambia la propiedad 'image' dinámicamente entre self.icon_pause y self.icon_play,
        # y se actualiza la referencia self.btn_play.image para mantenerla viva en memoria.
        nuevo_icono = self.icon_pause if reproduciendo else self.icon_play
        self.btn_play.config(image=nuevo_icono)
        self.btn_play.image = nuevo_icono

    # =========================================================================
    # CAMBIO: ESTADO VISUAL DE FAVORITOS EN LA BARRA DE REPRODUCCIÓN
    # =========================================================================
    # - Qué se agregó: Método para cambiar el fondo del botón de favorito
    #   indicando si la pista que está reproduciéndose actualmente está marcada
    #   como favorita en la base de datos SQLite.
    def set_favorito_activo(self, activo):
        """Actualiza el indicador visual del botón favorito según el estado en la base de datos.

        Parámetros:
            activo (bool): True si la canción es favorita, False si no lo es.
        """
        color_fondo = "#FFCCD5" if activo else COLOR_BAR_BG
        self.btn_fav.config(bg=color_fondo, activebackground=color_fondo)

    # =========================================================================
    # CAMBIO: ACTUALIZACIÓN DE TIEMPOS Y SLIDER DE PROGRESO
    # =========================================================================
    # - Qué se agregó:
    #   1. _formatear_tiempo(): Convierte segundos a texto 'm:ss' con divmod().
    #   2. actualizar_progreso(): Actualiza ambos Labels ('0:00') y el rango/posición
    #      del ttk.Scale conforme avanza la reproducción.
    #   3. reiniciar_progreso(): Restablece los indicadores visuales a 0:00.
    @staticmethod
    def _formatear_tiempo(segundos) -> str:
        """Formatea una cantidad de segundos en texto 'm:ss'."""
        total = max(0, int(segundos))
        minutos, seg = divmod(total, 60)
        return f"{minutos}:{seg:02d}"

    def actualizar_progreso(self, actual_seg, total_seg):
        """Actualiza los contadores de tiempo y la posición del slider de progreso.

        Parámetros:
            actual_seg (int | float): Segundos transcurridos de la pista actual.
            total_seg (int | float): Duración total de la pista en segundos.
        """
        actual = max(0, int(actual_seg))
        total = max(0, int(total_seg))

        self.lbl_tiempo_actual.config(text=self._formatear_tiempo(actual))
        self.lbl_duracion.config(text=self._formatear_tiempo(total))

        if total > 0:
            self.slider_progreso.config(to=total)
            self.slider_progreso.set(min(actual, total))
        else:
            self.slider_progreso.config(to=100)
            self.slider_progreso.set(0)

    def reiniciar_progreso(self):
        """Restablece los textos de tiempo y el slider de progreso a cero."""
        self.actualizar_progreso(0, 0)

        '''
        tk.Button(controles, text="❤️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=0, padx=8)
        tk.Button(controles, text="⏮️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=1, padx=6)

        self.btn_play = tk.Button(
            controles, text="▶️", bg="#222222", fg="#ffffff", bg=1, relief="ridge", font=("Arial", 14, "bold"), width=3, height=1, 
            command=on_toggle_play
        ).grid(row=0, column=2, padx=8)

        tk.button(controles, text="⏭️", bg="#222222", font=("Arial", 12), relief="flat").grid(row=0, column=3, padx=6)
        '''