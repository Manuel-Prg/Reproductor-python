from src.ui.app_gui import AppMusicPlayer

def main():
    """Inicializa la aplicación de escritorio y arranca el ciclo de eventos (mainloop)."""
    app = AppMusicPlayer()
    app.mainloop()


if __name__ == "__main__":
    main()
