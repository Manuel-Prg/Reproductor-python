"""Módulo de Acceso a Datos (DAO) para la entidad Canción.

Gestiona las operaciones CRUD (Crear, Leer, Actualizar, Eliminar),
búsquedas, filtros por favoritos e historial de reproducción en la tabla 'canciones'.
"""

import sqlite3
from src.database.db_conexion import obtener_conexion


def insertar_o_actualizar_cancion(titulo, ruta, artista="Archivo Local", album="Desconocido", duracion="0:00", favorito=0, ruta_db=None):
    """Inserta una canción en la base de datos o actualiza sus metadatos si la ruta ya existe.

    Utiliza 'INSERT INTO ... ON CONFLICT(ruta) DO UPDATE' para evitar duplicados
    al escanear la misma carpeta múltiples veces, conservando el ID existente
    y el estado de favorito configurado previamente por el usuario.

    Parámetros:
        titulo (str): Nombre o título de la canción.
        ruta (str): Ruta absoluta del archivo de audio en el sistema de archivos.
        artista (str, opcional): Nombre del artista. Por defecto 'Archivo Local'.
        album (str, opcional): Álbum al que pertenece. Por defecto 'Desconocido'.
        duracion (str, opcional): Duración en formato 'MM:SS'. Por defecto '0:00'.
        favorito (int, opcional): 1 si es favorita, 0 si no lo es. Por defecto 0.
        ruta_db (str, opcional): Ruta a la base de datos SQLite personalizada.

    Retorna:
        int: ID de la canción insertada o actualizada, o None si ocurrió un error.
    """
    consulta = """
        INSERT INTO canciones (titulo, artista, album, duracion, ruta, favorito)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(ruta) DO UPDATE SET
            titulo = excluded.titulo,
            artista = excluded.artista,
            album = excluded.album,
            duracion = excluded.duracion
        RETURNING id;
    """
    try:
        # Abrir la conexión y preparar el cursor
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (titulo, artista, album, duracion, ruta, favorito))
            fila = cursor.fetchone()
            conexion.commit()
            return fila["id"] if fila else None
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] No se pudo insertar/actualizar '{titulo}': {error}")
        return None


def sincronizar_canciones_carpeta(lista_canciones, ruta_db=None):
    """Guarda o actualiza de forma masiva una lista de canciones escaneadas en disco.

    Aprovecha una sola transacción SQLite (BEGIN / COMMIT) para insertar
    múltiples registros eficientemente sin degradar el rendimiento de la interfaz gráfica.

    Parámetros:
        lista_canciones (list[dict]): Lista de diccionarios, donde cada elemento contiene
                                      al menos 'titulo' y 'ruta', y opcionalmente 'artista',
                                      'album' y 'duracion'.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        int: Cantidad de canciones procesadas exitosamente.
    """
    consulta = """
        INSERT INTO canciones (titulo, artista, album, duracion, ruta)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(ruta) DO UPDATE SET
            titulo = excluded.titulo,
            artista = excluded.artista,
            duracion = CASE
                WHEN excluded.duracion != '0:00' THEN excluded.duracion
                ELSE canciones.duracion
            END;
    """
    procesadas = 0
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            for cancion in lista_canciones:
                cursor.execute(consulta, (
                    cancion.get("titulo", "Sin título"),
                    cancion.get("artista", "Archivo Local"),
                    cancion.get("album", "Desconocido"),
                    cancion.get("duracion", "0:00"),
                    cancion.get("ruta")
                ))
                procesadas += 1
            conexion.commit()
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error durante la sincronización masiva: {error}")

    return procesadas


def obtener_todas_las_canciones(ruta_db=None):
    """Recupera todas las canciones registradas en la base de datos.

    Ordena los resultados alfabéticamente por título para una presentación limpia
    en la cuadrícula de reproducción.

    Parámetros:
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        list[dict]: Lista de diccionarios con la información completa de cada canción
                    (id, titulo, artista, album, duracion, ruta, favorito, fecha_agregado).
    """
    consulta = "SELECT * FROM canciones ORDER BY titulo COLLATE NOCASE ASC;"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta)
            filas = cursor.fetchall()
            # Convertir cada sqlite3.Row a diccionario de Python estándar
            return [dict(f) for f in filas]
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al obtener todas las canciones: {error}")
        return []


def obtener_cancion_por_id(cancion_id, ruta_db=None):
    """Busca y retorna los datos de una canción específica por su identificador primario.

    Parámetros:
        cancion_id (int): Identificador único de la canción en la tabla.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        dict | None: Diccionario con los datos de la canción si existe, o None si no se encuentra.
    """
    consulta = "SELECT * FROM canciones WHERE id = ? LIMIT 1;"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (cancion_id,))
            fila = cursor.fetchone()
            return dict(fila) if fila else None
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al buscar canción con ID {cancion_id}: {error}")
        return None


def buscar_canciones(termino, ruta_db=None):
    """Filtra canciones por coincidencia parcial de texto en el título o en el artista.

    Ideal para la barra de búsqueda (search) en tiempo real.

    Parámetros:
        termino (str): Cadena de texto a buscar.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        list[dict]: Canciones cuyo título o artista coinciden con el término.
    """
    if not termino or not termino.strip():
        # Si el término está vacío, retornar todas las canciones
        return obtener_todas_las_canciones(ruta_db)

    consulta = """
        SELECT * FROM canciones
        WHERE titulo LIKE ? OR artista LIKE ? OR album LIKE ?
        ORDER BY titulo COLLATE NOCASE ASC;
    """
    patron = f"%{termino.strip()}%"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (patron, patron, patron))
            filas = cursor.fetchall()
            return [dict(f) for f in filas]
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al buscar canciones con '{termino}': {error}")
        return []


def alternar_favorito(cancion_id, ruta_db=None):
    """Alterna el estado de favorito de una canción (de 0 a 1, o de 1 a 0).

    Parámetros:
        cancion_id (int): Identificador de la canción.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        bool | None: True si quedó marcada como favorita, False si quedó desmarcada,
                     o None en caso de error.
    """
    consulta_actualizar = """
        UPDATE canciones
        SET favorito = CASE WHEN favorito = 1 THEN 0 ELSE 1 END
        WHERE id = ?
        RETURNING favorito;
    """
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta_actualizar, (cancion_id,))
            fila = cursor.fetchone()
            conexion.commit()
            if fila is not None:
                return bool(fila["favorito"])
            return None
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al alternar favorito para canción ID {cancion_id}: {error}")
        return None


def obtener_favoritos(ruta_db=None):
    """Obtiene la lista de canciones que el usuario ha marcado como favoritas.

    Parámetros:
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        list[dict]: Canciones con favorito = 1.
    """
    consulta = "SELECT * FROM canciones WHERE favorito = 1 ORDER BY titulo COLLATE NOCASE ASC;"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta)
            filas = cursor.fetchall()
            return [dict(f) for f in filas]
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al obtener canciones favoritas: {error}")
        return []


def eliminar_cancion(cancion_id, ruta_db=None):
    """Elimina una canción de la base de datos por su ID.

    Gracias a ON DELETE CASCADE, también se removerán automáticamente sus referencias
    en las listas de reproducción y en el historial.

    Parámetros:
        cancion_id (int): Identificador único de la canción a eliminar.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        bool: True si se eliminó correctamente, False de lo contrario.
    """
    consulta = "DELETE FROM canciones WHERE id = ?;"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (cancion_id,))
            conexion.commit()
            return cursor.rowcount > 0
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al eliminar canción ID {cancion_id}: {error}")
        return False


def registrar_historial(cancion_id, ruta_db=None):
    """Registra en la tabla 'historial_reproduccion' que una canción comenzó a reproducirse.

    Parámetros:
        cancion_id (int): Identificador de la canción reproducida.
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        bool: True si el registro fue exitoso, False de lo contrario.
    """
    consulta = "INSERT INTO historial_reproduccion (cancion_id) VALUES (?);"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (cancion_id,))
            conexion.commit()
            return True
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al registrar historial para canción ID {cancion_id}: {error}")
        return False


# =========================================================================
# CAMBIO: ACTUALIZACIÓN DE DURACIÓN DE UNA CANCIÓN EN SQLITE
# =========================================================================
# - Qué se agregó: Función DAO para actualizar el campo 'duracion' cuando se
#   calcula la duración real de una canción ya registrada con '0:00'.
def actualizar_duracion_cancion(cancion_id, duracion, ruta_db=None):
    """Actualiza el campo 'duracion' de una canción específica en la base de datos.

    Parámetros:
        cancion_id (int): Identificador único de la canción.
        duracion (str): Duración formateada (ej. '3:45').
        ruta_db (str, opcional): Ruta a la base de datos SQLite.

    Retorna:
        bool: True si se actualizó correctamente, False en caso contrario.
    """
    consulta = "UPDATE canciones SET duracion = ? WHERE id = ?;"
    try:
        with obtener_conexion(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta, (duracion, cancion_id))
            conexion.commit()
            return cursor.rowcount > 0
    except sqlite3.Error as error:
        print(f"[Error DAO Canciones] Error al actualizar duración de canción ID {cancion_id}: {error}")
        return False
