import os
import tkinter as tk
from src.config.styles import COLOR_BAR_BG, ICONS_DIR

"""
Clase PlayerBar: Representa la barra de reproducción de música en la interfaz de usuario
"""
class PlayerBar(tk.Frame):
    
    #los parámetros de la clase PlayerBar son:
    #- root: La ventana principal de la aplicación
    #- on_toggle_play: Función para alternar la reproducción
    #- on_volume: Función para controlar el volumen
    #- >>>
    #- <<<
    #- ==========
    #"""
    def __init__(self, root, on_toggle_play, on_volume):
        super().__init__(root, bg=COLOR_BAR_BG, height=60)
        self.pack_propagate(tk.FALSE)

        """
        Cargar los íconos de los botones desde la carpeta de íconos
        """
        self.icon_corazon = tk.PhotoImage(file=os.path.join(ICONS_DIR, "favorite.png"))
        self.icon_anterior = tk.PhotoImage(file=os.path.join(ICONS_DIR, "arrow_left.png"))
        self.icon_reproducir = tk.PhotoImage(file=os.path.join(ICONS_DIR, "play_arrow.png"))
        self.icon_pausar = tk.PhotoImage(file=os.path.join(ICONS_DIR, "pause.png"))
        self.icon_siguiente = tk.PhotoImage(file=os.path.join(ICONS_DIR, "arrow_right.png"))
        self.icon_volumen = tk.PhotoImage(file=os.path.join(ICONS_DIR, "volume_up.png"))
        self.icon_fav = tk.PhotoImage(file=os.path.join(ICONS_DIR, favorite_active.png))

        #CONTROLES CENTRALES
        controles = tk.Frame(self, bg=COLOR_BAR_BG)
        controles.pack(pady=(6,2))



        """
        Crear los botones de control de reproducción y asignarles las funciones correspondientes
        """
        #Botones controls
        btn_corazon = tk.Button(
            controles,image = self.icon_corazon, bd=0, relief="flat", bg = COLOR_BAR_BG, cursor="hand2", command=on_toggle_fav, font=("Arial",10,"bold")
        ).grid(row=0, column=0, padx=8)

        btn_anterior = tk.Button(
            controles,image = self.icon_anterior, bd=0, relief="flat", bg = COLOR_BAR_BG, cursor="hand2",command=on_prev, font=("Arial",10,"bold")
        ).grid(row=0, column=1, padx=6)

        self.btn_play = tk.Button(
            controles,image = self.icon_reproducir, bd=0, relief="flat", bg = COLOR_BAR_BG, cursor="hand2",command=on_toggle_play, font=("Arial",10,"bold")
        ).grid(row=0, column=2, padx=8)

        btn_siguiente = tk.Button(
            controles,image = self.icon_siguiente, bd=0, relief="flat", bg = COLOR_BAR_BG, cursor="hand2",command=on_next , font=("Arial",10,"bold")
        ).grid(row=0, column=3, padx=6)

        btn_volumen = tk.Button(
            controles,image = self.icon_volumen, bd=0, relief="flat", bg = COLOR_BAR_BG, cursor="hand2", command=on_volume, font=("Arial",10,"bold")
        ).grid(row=0, column=4, padx=8)



        """
        configuración de la barra de progreso y los tiempos de reproducción
        """
        #Tiempo y barra de progreso
        track = tk.Frame(self, bg=COLOR_BAR_BG)
        track.pack(fill="x", padx=30, pady=(2, 6))

        tk.Label(track, text="0:00", bg= COLOR_BAR_BG, font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx = 5 )
        tk.Scale(track, from_=0, to=100, orient="horizontal").pack(side="left", fill="x", expand=True, padx=8)
        tk.Label(track, text="0:00", bg= COLOR_BAR_BG, font=("Arial", 10, "bold")).pack(side=tk.RIGHT, padx = 5 )

        self.btn_fav = tk.Button(
            controles,
            image=self.icon_fav,
            bg=COLOR_BAR_BG,
            activebackground=COLOR_BAR_BG,
            bg=0,
            cursor="hand2",
            command=on_toggle_play
        )
        self.btn_fav.image = self.icon_fav
        self.btn_fav.grid(row=0, column=0, padx=8)

    """
    función para cambiar el icono del botón de reproducción dependiendo del estado de reproducción
    """
    def set_play_icon(self, reproduciendo):
        nuevo_icono = self.icon_pausar if reproduciendo else self.icon_reproducir
        self.btn_play.config(image = nuevo_icono)
        self.btn_play.image = nuevo_icono
    

    def set_favorito_activo(self, activo):
        color_fondo = "#FFCCD5" if activo else COLOR_BAR_BG   
        self.btn_fav.config(bg=color_fondo, activekground=color_fondo)   
#el botón de pausa tiene ser una función tiene que escuchar la variable reproduciendo
#btn_play con una condicional if else
        '''
        tk.Button(controles, text="❤️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=0, padx=8)
        tk.Button(controles, text="⏮️", bg= "#2222222", bg= 0, font=('Arial', 12), cursor="hand2" ).grid(row=0, column=1, padx=6)

        self.btn_play = tk.Button(
            controles, text="▶️", bg="#222222", fg="#ffffff", bg=1, relief="ridge", font=("Arial", 14, "bold"), width=3, height=1, 
            command=on_toggle_play
        ).grid(row=0, column=2, padx=8)

        tk.button(controles, text="⏭️", bg="#222222", font=("Arial", 12), relief="flat").grid(row=0, column=3, padx=6)
        '''