import os
import tkinter as tk
from src.config.styles import COLOR_PURPLE, ICONS_DIR


class Navbar(tk.Frame):

    def __init__(self, master, on_search=None, on_config=None):

        super().__init__(master, bg="#111318", height=60)
        self.pack_propagate(False)

        self.icon_search = tk.PhotoImage(file=os.path.join(ICONS_DIR, "search.png"))

        self.icon_settings = tk.PhotoImage(file=os.path.join(ICONS_DIR, "settings.png"))

        # Buscador
        frame_search = tk.Frame(self, bg=COLOR_PURPLE, padx=12, pady=6)
        frame_search.pack(side="left", padx=25, pady=10)

        # CAMBIO 1: Ícono de búsqueda reemplazado por search.svg
        lbl_icono = tk.Label(frame_search, image=self.icon_search, bg=COLOR_PURPLE)
        lbl_icono.image = self.icon_search  # Configuración extra: mantener referencia en el widget
        lbl_icono.pack(side="left", padx=(0, 8))

        self.entry_buscar = tk.Entry(
            frame_search, bg=COLOR_PURPLE, fg="#FFFFFF",
            insertbackground="white", bd=0, font=("Segoe UI", 10), width=35
        )
        self.entry_buscar.pack(side="left")

        if on_search:
            self.entry_buscar.bind(
                "<KeyRelease>",
                lambda _evento: on_search(self.entry_buscar.get())
            )

        self.btn_config = tk.Button(
            self,
            image=self.icon_settings,
            bg="#9300FF",
            activebackground="#FFFFFF",
            bd=0,
            cursor="hand2",
            command=on_config
        )
        self.btn_config.image = self.icon_settings  # Configuración extra: mantener referencia en el widget
        self.btn_config.pack(side="right", padx=25)