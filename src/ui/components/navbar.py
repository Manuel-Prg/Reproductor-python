import os
import tkinter as tk
from src.config.styles import COLOR_PURPLE, ICONS_DIR,COLOR_NAVBAR_BG

class Navbar(tk.Frame):
    def __init__(self, root, on_search=None, on_config=None):
        
        super().__init__(root, bg=COLOR_NAVBAR_BG, height=60)
        self.pack_propagate(False)

        #buscardor
        frame_buscar = tk.Frame(self, bg =COLOR_PURPLE, padx= 12, pady=6)
        frame_buscar.pack(side="left", padx=25, pady=10)

        #lbl_buscar_icono = tk.Label(frame_buscar, text="🔍", bg=COLOR_PURPLE, fg="white", font=("Arial", 16, "bold"))
        #lbl_buscar_icono.pack(side="left", padx=(0, 8))
        #boton configuración
        #btn_config = tk.BOTTOM(self, text="⚙️", bg="#ffffff", fg="#444444",bg=0, font=("Arial", 16), cursor="hand2")
        #btn_config.pack(side="right", padx=25)

        self.icon_buscar = tk.PhotoImage(file=os.path.join(ICONS_DIR, "search.png"))
        self.icon_configuracion = tk.PhotoImage(file=os.path.join(ICONS_DIR, "settings.png"))

        #Boton configuracion
        btn_config = tk.Button(
            self,
            image=self.icon_configuracion,
            bg = COLOR_PURPLE,
            bd = 0,
            relief = "flat",
            cursor="hand2",
            command=on_config,
            )
        btn_config.pack(side="right", padx=25)
        
        #Boton buscar
        lbl_buscar = tk.Label(
            frame_buscar,
            image=self.icon_buscar,
            bg = COLOR_PURPLE,
            fg = "white",
            font = ("Arial", 12, "bold"),
            command=on_search,
            )
        lbl_buscar.pack(side="left", padx=(0, 6))


        #Entry buscar
        self.entry_buscar = tk.Entry(
            frame_buscar,
            bg = COLOR_PURPLE,
            fg = "white",
            font=("Arial", 12),
            bd = 0,
            relief = "flat",
            #placeholder="Buscar", Tkinter no soporta este parametro y bloquea la ejecución de la aplicación
            insertbackground = "white",

        )
        self.entry_buscar.pack(side="left")

        if on_search:
            self.entry_buscar.bind(
                "<KeyRelease>",
                lambda _evento: on_search(self.entry_buscar.get())
            )
