"""Capa de base de datos (SQLite).

Provee la interfaz unificada para inicializar la base de datos,
gestionar conexiones y realizar operaciones CRUD sobre canciones y listas de reproducción.
"""

# =========================================================================
# CAMBIO: EXPORTACIÓN DE MÓDULOS Y FUNCIONES DE BASE DE DATOS
# =========================================================================
# - Qué se cambió:
#   Se centralizaron las importaciones de db_connection, canciones_dao y playlist_dao
#   en este archivo __init__.py para que el resto del sistema pueda consumirlas
#   fácilmente mediante:
#       from src.database import inicializar_base_de_datos, canciones_dao, ...

from .db_conexion import (
    obtener_conexion,
    inicializar_base_de_datos
)

from .canciones_dao import (
    insertar_o_actualizar_cancion,
    sincronizar_canciones_carpeta,
    obtener_todas_las_canciones,
    obtener_cancion_por_id,
    buscar_canciones,
    alternar_favorito,
    obtener_favoritos,
    eliminar_cancion,
    registrar_historial,
    actualizar_duracion_cancion
)

from .playlist_dao import (
    crear_playlist,
    obtener_playlists,
    obtener_playlist_por_id,
    agregar_cancion_a_playlist,
    obtener_canciones_de_playlist,
    eliminar_cancion_de_playlist,
    eliminar_playlist
)

__all__ = [
    # Conexión e inicialización
    "obtener_conexion",
    "inicializar_base_de_datos",
    # DAO Canciones
    "insertar_o_actualizar_cancion",
    "sincronizar_canciones_carpeta",
    "obtener_todas_las_canciones",
    "obtener_cancion_por_id",
    "buscar_canciones",
    "alternar_favorito",
    "obtener_favoritos",
    "eliminar_cancion",
    "registrar_historial",
    "actualizar_duracion_cancion",
    # DAO Playlists
    "crear_playlist",
    "obtener_playlists",
    "obtener_playlist_por_id",
    "agregar_cancion_a_playlist",
    "obtener_canciones_de_playlist",
    "eliminar_cancion_de_playlist",
    "eliminar_playlist"
]
