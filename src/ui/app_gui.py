"""Módulo de Interfaz Gráfica de Usuario (GUI) del Reproductor de Música.

Construido con Tkinter, integrando componentes modulares (Navbar, PlayerBar, CardCancion),
el motor de audio Pygame y la capa de persistencia en Base de Datos SQLite.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from src.config.styles import COLOR_BG, COLOR_PURPLE, COLOR_PURPLE_LIGHT, COLOR_GRID_BG
from src.core.audio_player import AudioPlayer, formatear_duracion
from src.ui.components.navbar import Navbar
from src.ui.components.card_cancion import CardCancion
from src.ui.components.player_bar import PlayerBar
from src.ui.config_dialog import configDialog

# =========================================================================
# CAMBIO: IMPORTACIÓN DE LA CAPA DE BASE DE DATOS
# =========================================================================
# - Qué se cambió: Se importan las funciones DAO y de conexión a SQLite
#   para inicializar las tablas al inicio, persistir canciones al escanear,
#   filtrar por búsqueda en tiempo real, alternar favoritos y registrar historial.
from src.database import (
    inicializar_base_de_datos,
    obtener_todas_las_canciones,
    sincronizar_canciones_carpeta,
    buscar_canciones,
    alternar_favorito,
    obtener_favoritos,
    registrar_historial,
    actualizar_duracion_cancion
)


class AppMusicPlayer(tk.Tk):
    """Ventana principal y orquestador del reproductor de música."""

    def __init__(self):
        """Inicializa la ventana principal, la base de datos y monta la interfaz gráfica."""
        super().__init__()
        self.title("Reproductor de Música")
        self.geometry("1020x680")
        self.minsize(900, 600)
        self.configure(bg=COLOR_BG)

        # =========================================================================
        # CAMBIO: INICIALIZACIÓN DE LA BASE DE DATOS
        # =========================================================================
        # - Qué se cambió: Se asegura la creación de tablas (canciones, playlists, etc.)
        #   antes de construir los widgets o intentar consultar datos previos.
        inicializar_base_de_datos()

        # Estado y audio
        self.audio = AudioPlayer()
        self.reproduciendo = False
        self.cancion_actual = None
        self.duracion_actual_seg = 0
        self.viendo_favoritos = False

        # =========================================================================
        # CAMBIO: ESTADO DE PAGINACIÓN PARA BIBLIOTECAS GRANDES
        # =========================================================================
        # - Qué se agregó: Control de página actual y límite de tarjetas por página
        #   (24 cards = 6 filas de 4 columnas) para que Tkinter renderice al instante
        #   incluso con cientos o miles de canciones en la base de datos.
        self.pagina_actual = 0
        self.canciones_por_pagina = 24

        # =========================================================================
        # CAMBIO: RECUPERACIÓN DE CANCIONES GUARDADAS DESDE SQLITE
        # =========================================================================
        # - Qué se cambió: En lugar de iniciar siempre con una lista vacía [],
        #   se consultan las canciones registradas en sesiones anteriores en la BD.
        self.canciones = obtener_todas_las_canciones()

        # 1. Barra superior (con callback de búsqueda en tiempo real)
        # =========================================================================
        # CAMBIO: VINCULACIÓN DE BÚSQUEDA Y CONFIGURACIÓN A LA NAVBAR
        # =========================================================================
        # - Qué se cambió: Se pasa 'on_search=self.buscar_canciones_ui' para
        #   filtrar canciones en la BD y 'on_config=self.abrir_configuracion'
        #   para abrir la ventana modal de configuración al pulsar el engrane.
        self.navbar = Navbar(
            self,
            on_search=self.buscar_canciones_ui,
            on_config=self.abrir_configuracion
        )
        self.navbar.pack(fill="x", side="top")

        # 2. Barra de acciones
        frame_sub = tk.Frame(self, bg=COLOR_BG, height=40)
        frame_sub.pack(fill="x", padx=25, pady=(15, 0))

        tk.Button(
            frame_sub, text="📁  Seleccionar Carpeta",
            bg=COLOR_PURPLE, fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=5, cursor="hand2",
            command=self.seleccionar_carpeta
        ).pack(side="left")

        # =========================================================================
        # CAMBIO: ACCIÓN AL BOTÓN DE LISTAS / FAVORITOS
        # =========================================================================
        # - Qué se cambió: Se asignó command=self.toggle_vista_favoritos para
        #   permitir al usuario alternar entre todas las canciones y sus favoritas de la BD.
        self.btn_filtro_playlist = tk.Button(
            frame_sub, text="✪  Favoritos  ▼",
            bg=COLOR_PURPLE_LIGHT, fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"), bd=0, padx=14, pady=5, cursor="hand2",
            command=self.toggle_vista_favoritos
        )
        self.btn_filtro_playlist.pack(side="right")

        # 3. Barra inferior de controles
        # =========================================================================
        # CAMBIO: CONEXIÓN DE FAVORITO Y NAVEGACIÓN (ANTERIOR / SIGUIENTE)
        # =========================================================================
        # - Qué se cambió: Además de play, volumen y favorito, ahora se pasan
        #   'on_prev=self.anterior_cancion' y 'on_next=self.siguiente_cancion'
        #   para habilitar el cambio de pista desde la barra inferior.
        self.player_bar = PlayerBar(
            self,
            on_toggle_play=self.toggle_play,
            on_volume=self.audio.ajustar_volumen,
            on_toggle_fav=self.toggle_favorito_actual,
            on_prev=self.anterior_cancion,
            on_next=self.siguiente_cancion
        )
        self.player_bar.pack(fill="x", side="bottom")

        # 4. Contenedor central con scroll vertical y paginación
        # =========================================================================
        # CAMBIO: CONTENEDOR DESPLAZABLE (CANVAS + SCROLLBAR) Y PAGINACIÓN
        # =========================================================================
        # - Qué se cambió: Se reemplazó el tk.Frame estático por un tk.Canvas con
        #   ttk.Scrollbar vertical que envuelve a 'self.frame_grid', además de una
        #   barra de paginación inferior.
        # - Por qué: Al cargar cientos de canciones (ej. 500+), un Frame fijo con
        #   rowconfigure(weight=1) aplastaba las filas hasta ocultarlas. Con Canvas
        #   + Scrollbar + paginación, cada CardCancion conserva su altura real (175px)
        #   y la interfaz responde rápido.
        self.frame_contenedor = tk.Frame(self, bg=COLOR_GRID_BG)
        self.frame_contenedor.pack(fill="both", expand=True, padx=25, pady=(10, 15))

        # Barra de paginación (se muestra cuando hay más de una página)
        self.frame_paginacion = tk.Frame(self.frame_contenedor, bg=COLOR_GRID_BG, pady=6)
        self.frame_paginacion.pack(fill="x", side="bottom")

        self.canvas_grid = tk.Canvas(
            self.frame_contenedor, bg=COLOR_GRID_BG, highlightthickness=0, bd=0
        )
        self.scrollbar_grid = ttk.Scrollbar(
            self.frame_contenedor, orient="vertical", command=self.canvas_grid.yview
        )
        self.canvas_grid.configure(yscrollcommand=self.scrollbar_grid.set)

        self.scrollbar_grid.pack(side="right", fill="y")
        self.canvas_grid.pack(side="left", fill="both", expand=True)

        self.frame_grid = tk.Frame(self.canvas_grid, bg=COLOR_GRID_BG, padx=16, pady=16)
        self._canvas_window = self.canvas_grid.create_window(
            (0, 0), window=self.frame_grid, anchor="nw"
        )

        # Ajustar área desplazable y ancho interno al redimensionar la ventana
        self.frame_grid.bind(
            "<Configure>",
            lambda _e: self.canvas_grid.configure(scrollregion=self.canvas_grid.bbox("all"))
        )
        self.canvas_grid.bind(
            "<Configure>",
            lambda e: self.canvas_grid.itemconfigure(self._canvas_window, width=e.width)
        )
        self.canvas_grid.bind_all("<MouseWheel>", self._on_mousewheel)

        # Mostrar estado inicial cargado desde la base de datos
        self.actualizar_vista_canciones()

        # =========================================================================
        # CAMBIO: INICIO DEL MONITOREO PERIÓDICO DEL AUDIO CON self.after()
        # =========================================================================
        # - Qué se agregó: Se programa una única vez el ciclo no bloqueante
        #   'verificar_estado_audio' cada 500 ms para actualizar el progreso
        #   y detectar cuando una canción termina de forma natural.
        self.after(500, self.verificar_estado_audio)

    def seleccionar_carpeta(self):
        """Abre un diálogo para seleccionar una carpeta, escanea el audio y lo guarda en la BD.

        Recorre la carpeta elegida y sus subcarpetas buscando archivos con extensiones
        compatibles (.mp3, .wav, .ogg, .flac). Persiste cada archivo en la tabla
        'canciones' mediante 'sincronizar_canciones_carpeta' y recarga la cuadrícula.
        """
        ruta = filedialog.askdirectory(title="Seleccionar carpeta con música")
        if not ruta:
            return

        # =========================================================================
        # CAMBIO: ESCANEO RECURSIVO CON os.walk() Y AVISO SI NO HAY AUDIOS
        # =========================================================================
        # - Qué se cambió:
        #   1. Se reemplazó 'os.listdir(ruta)' por 'os.walk(ruta)' para detectar
        #      canciones tanto en la carpeta elegida como dentro de sus subcarpetas.
        #   2. Se agregó '.flac' a los formatos soportados por pygame.mixer.
        #   3. Si no se encuentran archivos compatibles, se muestra un aviso con
        #      'messagebox.showinfo' en lugar de no dar retroalimentación.
        formatos = (".mp3", ".wav", ".ogg", ".flac")
        nuevas_canciones = []

        try:
            for carpeta_actual, _subcarpetas, archivos in os.walk(ruta):
                for archivo in archivos:
                    if archivo.lower().endswith(formatos):
                        nombre = os.path.splitext(archivo)[0]
                        ruta_completa = os.path.join(carpeta_actual, archivo)
                        duracion_seg = self.audio.obtener_duracion_segundos(ruta_completa)
                        nuevas_canciones.append({
                            "titulo": nombre,
                            "artista": "Archivo Local",
                            "album": "Desconocido",
                            "duracion": formatear_duracion(duracion_seg),
                            "ruta": ruta_completa
                        })

            # =========================================================================
            # CAMBIO: PERSISTENCIA EN SQLITE TRAS EL ESCANEO
            # =========================================================================
            # - Qué se cambió: En lugar de reemplazar únicamente una lista en memoria,
            #   se sincronizan masivamente en SQLite evitando duplicados de ruta, y luego
            #   se consultan de la base de datos para mantener IDs y metadatos íntegros.
            if nuevas_canciones:
                con_duracion = sum(1 for c in nuevas_canciones if c["duracion"] != "0:00")
                print(
                    f"[Escaneo] {len(nuevas_canciones)} canciones encontradas | "
                    f"Con duración válida: {con_duracion} | En 0:00: {len(nuevas_canciones) - con_duracion}"
                )
                sincronizar_canciones_carpeta(nuevas_canciones)
                self.canciones = obtener_todas_las_canciones()
                self.pagina_actual = 0
                self.viendo_favoritos = False
                self.btn_filtro_playlist.config(text="✪  Favoritos  ▼")
            else:
                messagebox.showinfo(
                    "Sin canciones compatibles",
                    "No se encontraron archivos de audio compatibles (.mp3, .wav, .ogg, .flac) en la carpeta seleccionada."
                )

        except Exception as e:
            print(f"[Error GUI] Error al leer la carpeta: {e}")

        self.actualizar_vista_canciones()

    def buscar_canciones_ui(self, texto):
        """Filtra y actualiza las canciones mostradas en la interfaz mediante una consulta a la BD.

        Parámetros:
            texto (str): Cadena escrita en el buscador de la Navbar.
        """
        # =========================================================================
        # CAMBIO: CONSULTA A SQLITE EN TIEMPO REAL
        # =========================================================================
        # - Qué se cambió: Ejecuta 'buscar_canciones' en la base de datos con LIKE %texto%
        #   y redibuja la cuadrícula con las coincidencias encontradas.
        if self.viendo_favoritos:
            # Si el usuario está viendo favoritos, filtrar sobre favoritos
            favs = obtener_favoritos()
            texto_min = texto.lower()
            self.canciones = [
                c for c in favs
                if texto_min in c["titulo"].lower() or texto_min in c["artista"].lower()
            ]
        else:
            self.canciones = buscar_canciones(texto)

        self.pagina_actual = 0
        self.actualizar_vista_canciones()

    def toggle_vista_favoritos(self):
        """Alterna la vista entre todas las canciones y únicamente las marcadas como favoritas."""
        # =========================================================================
        # CAMBIO: FILTRO DE FAVORITOS USANDO LA BASE DE DATOS
        # =========================================================================
        # - Qué se cambió: Permite alternar la cuadrícula entre todas las canciones
        #   y las canciones con 'favorito = 1' en la base de datos.
        if not self.viendo_favoritos:
            self.canciones = obtener_favoritos()
            self.viendo_favoritos = True
            self.btn_filtro_playlist.config(text="☰  Ver Todas  ▲")
        else:
            self.canciones = obtener_todas_las_canciones()
            self.viendo_favoritos = False
            self.btn_filtro_playlist.config(text="✪  Favoritos  ▼")

        self.pagina_actual = 0
        self.actualizar_vista_canciones()

    def toggle_favorito_actual(self):
        """Alterna el estado de favorito de la canción en reproducción en la base de datos."""
        # =========================================================================
        # CAMBIO: ACTUALIZACIÓN DE FAVORITOS EN BASE DE DATOS
        # =========================================================================
        # - Qué se cambió: Llama a 'alternar_favorito' en SQLite para la canción actual,
        #   actualiza el diccionario en memoria y el color del botón en PlayerBar.
        if not self.cancion_actual or "id" not in self.cancion_actual:
            return

        nuevo_estado = alternar_favorito(self.cancion_actual["id"])
        if nuevo_estado is not None:
            self.cancion_actual["favorito"] = 1 if nuevo_estado else 0
            self.player_bar.set_favorito_activo(nuevo_estado)

            # Si se está en la vista de favoritos, refrescar para reflejar la eliminación
            if self.viendo_favoritos:
                self.canciones = obtener_favoritos()
                self.actualizar_vista_canciones()

    def _on_mousewheel(self, evento):
        """Permite desplazar la cuadrícula de canciones con la rueda del ratón."""
        if self.canciones:
            self.canvas_grid.yview_scroll(int(-1 * (evento.delta / 120)), "units")

    def cambiar_pagina(self, delta):
        """Cambia a la página anterior o siguiente de la cuadrícula de canciones.

        Parámetros:
            delta (int): Desplazamiento de página (-1 para anterior, +1 para siguiente).
        """
        total_paginas = max(
            1, (len(self.canciones) + self.canciones_por_pagina - 1) // self.canciones_por_pagina
        )
        nueva_pagina = max(0, min(self.pagina_actual + delta, total_paginas - 1))
        if nueva_pagina != self.pagina_actual:
            self.pagina_actual = nueva_pagina
            self.actualizar_vista_canciones()

    def actualizar_vista_canciones(self):
        """Dibuja las tarjetas (cards) paginadas si hay canciones, o muestra el mensaje instructivo."""
        # Limpiar contenedor y controles de paginación antes de volver a dibujar
        for widget in self.frame_grid.winfo_children():
            widget.destroy()
        for widget in self.frame_paginacion.winfo_children():
            widget.destroy()

        # Restablecer el scroll al inicio cada vez que se refresca la vista
        self.canvas_grid.yview_moveto(0)

        # Si no hay canciones, mostrar mensaje y botón para agregar ruta
        if not self.canciones:
            frame_vacio = tk.Frame(self.frame_grid, bg=COLOR_GRID_BG)
            frame_vacio.pack(expand=True, pady=70)

            mensaje_titulo = "No hay canciones favoritas aún" if self.viendo_favoritos else "Aún no hay una carpeta agregada"
            mensaje_desc = (
                "Marca canciones con el corazón para verlas aquí."
                if self.viendo_favoritos
                else "Selecciona una carpeta en tu equipo para escanear tus canciones."
            )

            tk.Label(
                frame_vacio, text="⭐" if self.viendo_favoritos else "📁", font=("Segoe UI", 42),
                bg=COLOR_GRID_BG, fg="#FFFFFF"
            ).pack(pady=(0, 8))

            tk.Label(
                frame_vacio, text=mensaje_titulo,
                font=("Segoe UI", 15, "bold"), bg=COLOR_GRID_BG, fg="#FFFFFF"
            ).pack(pady=4)

            tk.Label(
                frame_vacio, text=mensaje_desc,
                font=("Segoe UI", 10), bg=COLOR_GRID_BG, fg="#EFEFEF"
            ).pack(pady=(0, 16))

            if not self.viendo_favoritos:
                tk.Button(
                    frame_vacio, text="➕  Agregar Ruta de Música",
                    bg=COLOR_PURPLE, fg="#FFFFFF",
                    font=("Segoe UI", 10, "bold"), bd=0, padx=16, pady=8, cursor="hand2",
                    command=self.seleccionar_carpeta
                ).pack()
            return

        # Calcular rango de canciones para la página actual
        total_canciones = len(self.canciones)
        total_paginas = max(
            1, (total_canciones + self.canciones_por_pagina - 1) // self.canciones_por_pagina
        )
        self.pagina_actual = min(self.pagina_actual, total_paginas - 1)

        inicio = self.pagina_actual * self.canciones_por_pagina
        fin = inicio + self.canciones_por_pagina
        canciones_pagina = self.canciones[inicio:fin]

        # Dibujar cuadrícula de 4 columnas conservando la altura natural de cada tarjeta
        columnas = 4
        for c in range(columnas):
            self.frame_grid.columnconfigure(c, weight=1, uniform="col")

        for idx, cancion in enumerate(canciones_pagina):
            f = idx // columnas
            c = idx % columnas
            card = CardCancion(self.frame_grid, cancion, self.reproducir_cancion)
            card.grid(row=f, column=c, padx=10, pady=10, sticky="ew")

        # Dibujar barra de paginación inferior con información de página y total
        controles_pag = tk.Frame(self.frame_paginacion, bg=COLOR_GRID_BG)
        controles_pag.pack()

        tk.Button(
            controles_pag,
            text="◀ Anterior",
            bg=COLOR_PURPLE if self.pagina_actual > 0 else COLOR_PURPLE_LIGHT,
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2" if self.pagina_actual > 0 else "arrow",
            state="normal" if self.pagina_actual > 0 else "disabled",
            command=lambda: self.cambiar_pagina(-1),
        ).pack(side="left", padx=8)

        tk.Label(
            controles_pag,
            text=f"Página {self.pagina_actual + 1} de {total_paginas}  ({total_canciones} canciones)",
            bg=COLOR_GRID_BG,
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=12)

        tk.Button(
            controles_pag,
            text="Siguiente ▶",
            bg=COLOR_PURPLE if self.pagina_actual < total_paginas - 1 else COLOR_PURPLE_LIGHT,
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2" if self.pagina_actual < total_paginas - 1 else "arrow",
            state="normal" if self.pagina_actual < total_paginas - 1 else "disabled",
            command=lambda: self.cambiar_pagina(1),
        ).pack(side="left", padx=8)

    def reproducir_cancion(self, cancion):
        """Inicia la reproducción de una pista, registra el historial en SQLite y actualiza la GUI.

        Parámetros:
            cancion (dict): Datos de la canción seleccionada (ruta, título, id, favorito).
        """
        self.cancion_actual = cancion
        self.reproduciendo = True
        self.player_bar.set_play_icon(True)

        # =========================================================================
        # CAMBIO: REGISTRO DE HISTORIAL Y ACTUALIZACIÓN DE BOTÓN FAVORITO
        # =========================================================================
        # - Qué se cambió: Se registra la reproducción en 'historial_reproduccion'
        #   y se actualiza el estado visual del corazón en PlayerBar según la BD.
        if "id" in cancion and cancion["id"]:
            registrar_historial(cancion["id"])

        es_fav = bool(cancion.get("favorito", 0))
        self.player_bar.set_favorito_activo(es_fav)

        # =========================================================================
        # CAMBIO: RESOLUCIÓN DE DURACIÓN TOTAL Y REINICIO DEL PROGRESO VISUAL
        # =========================================================================
        # - Qué se agregó: Se obtiene la duración en segundos desde el campo
        #   'duracion' de la BD; si aún estaba en '0:00', se lee con mutagen
        #   al vuelo y se guarda en SQLite para futuras sesiones.
        duracion_bd = cancion.get("duracion", "0:00")
        self.duracion_actual_seg = self._parsear_duracion_a_segundos(duracion_bd)
        print(
            f"[Reproducción] '{cancion.get('titulo')}' | "
            f"Duración en BD: '{duracion_bd}' ({self.duracion_actual_seg}s)"
        )
        if self.duracion_actual_seg <= 0:
            duracion_leida = int(self.audio.obtener_duracion_segundos(cancion["ruta"]))
            if duracion_leida > 0:
                self.duracion_actual_seg = duracion_leida
                duracion_texto = formatear_duracion(duracion_leida)
                cancion["duracion"] = duracion_texto
                actualizado = False
                if cancion.get("id"):
                    actualizado = actualizar_duracion_cancion(cancion["id"], duracion_texto)
                print(
                    f"[Reproducción] Duración calculada al vuelo: '{duracion_texto}' "
                    f"({duracion_leida}s) | Guardada en BD: {actualizado}"
                )
            else:
                print(
                    f"[Reproducción] No se pudo calcular duración al vuelo para "
                    f"'{cancion.get('titulo')}' (seguirá en 0:00)."
                )

        self.player_bar.actualizar_progreso(0, self.duracion_actual_seg)
        self.audio.reproducir(cancion["ruta"])

    # =========================================================================
    # CAMBIO: CONVERSIÓN DE DURACIÓN Y MONITOREO PERIÓDICO DE AUDIO
    # =========================================================================
    # - Qué se agregó:
    #   1. _parsear_duracion_a_segundos(): Convierte 'm:ss' (de la BD) a segundos.
    #   2. verificar_estado_audio(): Consulta cada 500 ms a AudioPlayer usando
    #      self.after() sin congelar Tkinter, actualiza PlayerBar y avanza a
    #      la siguiente pista cuando la canción actual finaliza.
    @staticmethod
    def _parsear_duracion_a_segundos(duracion_texto) -> int:
        """Convierte una cadena 'm:ss' o 'h:mm:ss' a segundos enteros."""
        if not duracion_texto or not isinstance(duracion_texto, str):
            return 0
        try:
            partes = [int(p) for p in duracion_texto.strip().split(":")]
            if len(partes) == 2:
                return partes[0] * 60 + partes[1]
            if len(partes) == 3:
                return partes[0] * 3600 + partes[1] * 60 + partes[2]
        except ValueError:
            pass
        return 0

    def verificar_estado_audio(self):
        """Monitorea periódicamente el estado de pygame.mixer cada 500 ms sin bloquear la GUI.

        Si la pista sigue activa, actualiza el tiempo transcurrido y el slider en PlayerBar.
        Si dejó de reproducirse de forma natural, avanza automáticamente a la siguiente canción
        (o detiene el estado visual si solo hay una pista).
        """
        if self.reproduciendo and self.cancion_actual:
            if self.audio.esta_reproduciendo():
                pos_ms = self.audio.obtener_posicion_ms()
                if pos_ms >= 0:
                    actual_seg = pos_ms // 1000
                    self.player_bar.actualizar_progreso(actual_seg, self.duracion_actual_seg)
            else:
                # La canción terminó de forma natural
                print(f"[Reproducción] Finalizó '{self.cancion_actual.get('titulo')}'.")
                if len(self.canciones) > 1:
                    self.siguiente_cancion()
                else:
                    self.reproduciendo = False
                    self.player_bar.set_play_icon(False)
                    self.player_bar.reiniciar_progreso()

        self.after(500, self.verificar_estado_audio)

    def toggle_play(self):
        """Alterna el estado general de reproducción entre Play y Pausa."""
        if not self.cancion_actual and self.canciones:
            self.reproducir_cancion(self.canciones[0])
            return

        if not self.reproduciendo:
            self.reproduciendo = True
            self.player_bar.set_play_icon(True)
            self.audio.reanudar()
        else:
            self.reproduciendo = False
            self.player_bar.set_play_icon(False)
            self.audio.pausar()

    # =========================================================================
    # CAMBIO: NAVEGACIÓN ENTRE PISTAS (ANTERIOR / SIGUIENTE) Y CONFIGURACIÓN
    # =========================================================================
    # - Qué se agregó:
    #   1. _obtener_indice_actual(): Busca la posición de la canción actual en
    #      la lista visible (self.canciones), incluso si cambió por filtros.
    #   2. siguiente_cancion(): Avanza a la siguiente pista con recorrido circular.
    #   3. anterior_cancion(): Retrocede a la pista anterior con recorrido circular.
    #   4. abrir_configuracion(): Muestra la ventana modal ConfigDialog.
    def _obtener_indice_actual(self):
        """Localiza el índice de la canción actual dentro de la lista 'self.canciones'.

        Compara por 'id' (si existe en la BD) o por 'ruta' como respaldo, para
        evitar errores cuando la lista visible cambia tras una búsqueda o filtro.

        Retorna:
            int: Índice (0..n-1) si se encuentra en la lista actual, o -1 si no está.
        """
        if not self.cancion_actual or not self.canciones:
            return -1

        id_actual = self.cancion_actual.get("id")
        ruta_actual = self.cancion_actual.get("ruta")

        for idx, cancion in enumerate(self.canciones):
            if id_actual is not None and cancion.get("id") == id_actual:
                return idx
            if ruta_actual and cancion.get("ruta") == ruta_actual:
                return idx

        return -1

    def siguiente_cancion(self):
        """Reproduce la siguiente canción de la lista visible actual.

        Si no hay ninguna canción sonando, inicia desde la primera (índice 0).
        Si está en la última pista, vuelve automáticamente al inicio (módulo '%').
        """
        if not self.canciones:
            return

        indice = self._obtener_indice_actual()
        if indice == -1:
            siguiente_indice = 0
        else:
            siguiente_indice = (indice + 1) % len(self.canciones)

        self.reproducir_cancion(self.canciones[siguiente_indice])

    def anterior_cancion(self):
        """Reproduce la canción anterior de la lista visible actual.

        Si no hay ninguna canción sonando, inicia desde la primera (índice 0).
        Si está en la primera pista, salta automáticamente a la última (módulo '%').
        """
        if not self.canciones:
            return

        indice = self._obtener_indice_actual()
        if indice == -1:
            anterior_indice = 0
        else:
            anterior_indice = (indice - 1) % len(self.canciones)

        self.reproducir_cancion(self.canciones[anterior_indice])

    def abrir_configuracion(self):
        """Abre la ventana modal de configuración con datos actuales del reproductor.

        Consulta en la base de datos el total de canciones y favoritos para mostrar
        estadísticas reales y permite abrir el selector de carpeta desde el modal.
        """
        total_canciones = len(obtener_todas_las_canciones())
        total_favoritos = len(obtener_favoritos())
        configDialog(
            self,
            total_canciones=total_canciones,
            total_favoritos=total_favoritos,
            on_select_folder=self.seleccionar_carpeta,
        )


AppGUI = AppMusicPlayer
