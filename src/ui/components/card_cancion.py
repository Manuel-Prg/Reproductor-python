import os
import tkinter as tk
from src.config.styles import COLOR_CARD_BG, COLOR_COVER_BG, COLOR_ACCENT, ICONS_DIR


class CardCancion(tk.Frame):

    # Caché a nivel de clase para compartir la imagen entre todas las tarjetas
    # y evitar recargar el archivo SVG desde disco por cada canción.
    _icon_play = None

    def __init__(self, master, cancion, on_play):

        super().__init__(master, bg=COLOR_CARD_BG, width=200, height=175)
        # CAMBIO: Usar pack_propagate(False) porque los hijos internos usan .pack(),
        # conservando así la altura fija de 175px de la tarjeta.
        self.pack_propagate(False)


        # Portada
        cover = tk.Label(self, text="[ Portada ]", bg=COLOR_COVER_BG, fg="#FFFFFF", font=("Segoe UI", 10, "bold"))
        cover.pack(fill="both", expand=True)

        # Pie con avatar, texto y botón play
        footer = tk.Frame(self, bg=COLOR_CARD_BG, height=55, padx=8, pady=6)
        footer.pack(fill="x", side="bottom")

        tk.Label(footer, text="👤", font=("Segoe UI", 12), bg=COLOR_CARD_BG, fg="#555555").pack(side="left", padx=(0, 6))

        info = tk.Frame(footer, bg=COLOR_CARD_BG)
        info.pack(side="left", fill="x", expand=True)

        # Acortar texto si es muy largo
        titulo = cancion["titulo"]
        if len(titulo) > 16:
            titulo = titulo[:14] + "..."

        tk.Label(info, text=titulo, font=("Segoe UI", 9, "bold"), bg=COLOR_CARD_BG, anchor="w").pack(anchor="w")
        tk.Label(info, text=cancion["artista"], font=("Segoe UI", 8), bg=COLOR_CARD_BG, fg="#666666", anchor="w").pack(anchor="w")

        if CardCancion._icon_play is None:
            CardCancion._icon_play = tk.PhotoImage(file=os.path.join(ICONS_DIR, "play_arrow.png"))
        self.icon_play = CardCancion._icon_play

        btn_play = tk.Button(
            footer,
            image=self.icon_play,
            bg=COLOR_ACCENT,
            activebackground=COLOR_ACCENT,
            bd=0,
            padx=4,
            pady=2,
            cursor="hand2",
            command=lambda: on_play(cancion)
        )
        btn_play.image = self.icon_play  # Configuración extra: retención de referencia
        btn_play.pack(side="right")