import os
import tkinter as tk
from tkinter import ttk
from src.config.styles import COLOR_BAR_BG, COLOR_PURPLE, COLOR_PURPLE_LIGHT, ICONS_DIR


class PlayerBar(tk.Frame):

    def __init__(self, master, on_toggle_play, on_volume, on_toggle_fav=None, on_prev=None, on_next=None):

        super().__init__(master, bg=COLOR_BAR_BG, height=75)
        self.pack_propagate(False)

        self.icon_heart = tk.PhotoImage(file=os.path.join(ICONS_DIR, "favorite.png"))
        self.icon_prev = tk.PhotoImage(file=os.path.join(ICONS_DIR, "skip_previous.png"))
        self.icon_play = tk.PhotoImage(file=os.path.join(ICONS_DIR, "play_arrow.png"))
        self.icon_pause = tk.PhotoImage(file=os.path.join(ICONS_DIR, "pause.png"))
        self.icon_next = tk.PhotoImage(file=os.path.join(ICONS_DIR, "skip_next.png"))
        self.icon_volume = tk.PhotoImage(file=os.path.join(ICONS_DIR, "volume_up.png"))

        # Controles centrales
        controles = tk.Frame(self, bg=COLOR_BAR_BG)
        controles.pack(pady=(6, 2))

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
        track = tk.Frame(self, bg=COLOR_BAR_BG)
        track.pack(fill="x", padx=35, pady=(2, 6))

        """
        los elementos de la barra de progreso se empaquetan directamente en el frame track, y no se guardan como atributos de la clase PlayerBar. 
        Esto significa que no se pueden acceder directamente desde fuera de la clase, pero se pueden manipular a través de los métodos que se definan en la clase.
        """
        self.lbl_tiempo_actual=tk.Label(track, text="0:00", bg=COLOR_BAR_BG, font=("Segoe UI", 8))
        self.lbl_tiempo_actual.pack(side="left", padx=5) 

        self.barra_de_progreso=ttk.Scale(track, from_=0, to=100, orient="horizontal")
        self.barra_de_progreso.pack(side="left", fill="x", expand=True, padx=8)
        
        self.lbl_duracion=tk.Label(track, text="0:00", bg=COLOR_BAR_BG, font=("Segoe UI", 8))
        self.lbl_duracion.pack(side="left", padx=5)

        #Barra de volumen
        lbl_volume = tk.Label(track, image=self.icon_volume, bg=COLOR_BAR_BG)
        lbl_volume.image = self.icon_volume
        lbl_volume.pack(side="left", padx=(18, 4))

        ttk.Scale(track, from_=0, to=1, orient="horizontal", value=0.7, length=120, command=on_volume).pack(side="left", padx=5)

    def set_play_icon(self, reproduciendo):

        nuevo_icono = self.icon_pause if reproduciendo else self.icon_play
        self.btn_play.config(image=nuevo_icono)
        self.btn_play.image = nuevo_icono

    def set_favorito_activo(self, activo):

        color_fondo = "#FFCCD5" if activo else COLOR_BAR_BG
        self.btn_fav.config(bg=color_fondo, activebackground=color_fondo)

        '''
        tk.Button(controles, text="❤️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=0, padx=8)
        tk.Button(controles, text="⏮️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=1, padx=6)

        self.btn_play = tk.Button(
            controles, text="▶️", bg="#222222", fg="#ffffff", bg=1, relief="ridge", font=("Arial", 14, "bold"), width=3, height=1, 
            command=on_toggle_play
        ).grid(row=0, column=2, padx=8)

        tk.button(controles, text="⏭️", bg="#222222", font=("Arial", 12), relief="flat").grid(row=0, column=3, padx=6)
        '''