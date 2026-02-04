import sqlite3
import os
from datetime import date, time, datetime
from typing import List, Optional, Tuple
from modelos import Cliente, Cancha, Reserva, Horario

# Datos iniciales para canchas
canchas_datos = [
    ("Cancha de Fútbol 5", "Fútbol", 15000.0, 1),
    ("Cancha de Fútbol 11", "Fútbol", 25000.0, 1),
    ("Cancha de Básquet", "Básquet", 12000.0, 1),
    ("Cancha de Tenis 1", "Tenis", 10000.0, 1),
    ("Cancha de Paddle", "Paddle", 8000.0, 0),
    ("Cancha de Volley", "Volley", 11000.0, 1),
    ("Cancha de Fútbol 7", "Fútbol", 18000.0, 1),
]

# Datos iniciales para clientes
clientes_datos = [
    ("12345678", "Juan", "Pérez", "3516789012", "juan.perez@email.com"),
    ("23456789", "María", "González", "3517890123", "maria.gonzalez@email.com"),
    ("34567890", "Carlos", "Rodríguez", "3518901234", "carlos.rodriguez@email.com"),
]


class BaseDatos:
    def __init__(self, nombre_bd: str = "reservas_canchas.db"):
        # La base de datos está en la raíz del proyecto, no en src/
        ruta_proyecto = os.path.dirname(os.path.dirname(__file__))
        self.ruta_bd = os.path.join(ruta_proyecto, nombre_bd)
        self.crear_tablas()
        self.insertar_datos_iniciales()

    def obtener_conexion(self):
        return sqlite3.connect(self.ruta_bd)

    def crear_tablas(self):
        with self.obtener_conexion() as conn:
            cursor = conn.cursor()

            # Tabla clientes
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS clientes (
                    dni TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    telefono TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL
                )
            """
            )

            # Tabla canchas
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS canchas (
                    id_cancha INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    tipo_deporte TEXT NOT NULL,
                    precio_hora REAL NOT NULL,
                    tiene_iluminacion BOOLEAN DEFAULT 0
                )
            """
            )

            # Tabla reservas
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS reservas (
                    id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
                    dni_cliente TEXT NOT NULL,
                    id_cancha INTEGER NOT NULL,
                    fecha DATE NOT NULL,
                    hora_inicio TIME NOT NULL,
                    hora_fin TIME NOT NULL,
                    precio_total REAL NOT NULL,
                    estado TEXT DEFAULT 'Confirmada',
                    metodo_pago TEXT DEFAULT 'Efectivo',
                    FOREIGN KEY (dni_cliente) REFERENCES clientes(dni),
                    FOREIGN KEY (id_cancha) REFERENCES canchas(id_cancha)
                )
            """
            )

            # Agregar columna metodo_pago si no existe (para bases de datos existentes)
            try:
                cursor.execute("SELECT metodo_pago FROM reservas LIMIT 1")
            except sqlite3.OperationalError:
                cursor.execute(
                    "ALTER TABLE reservas ADD COLUMN metodo_pago TEXT DEFAULT 'Efectivo'"
                )

            # Agregar columna estado_pago si no existe
            try:
                cursor.execute("SELECT estado_pago FROM reservas LIMIT 1")
            except sqlite3.OperationalError:
                cursor.execute(
                    "ALTER TABLE reservas ADD COLUMN estado_pago TEXT DEFAULT 'Pendiente'"
                )

            # Tabla horarios
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS horarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_cancha INTEGER NOT NULL,
                    dia_semana INTEGER NOT NULL,
                    hora_apertura TIME NOT NULL,
                    hora_cierre TIME NOT NULL,
                    disponible BOOLEAN DEFAULT 1,
                    FOREIGN KEY (id_cancha) REFERENCES canchas(id_cancha)
                )
            """
            )

            # Tabla servicios adicionales
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS servicios_adicionales (
                    id_servicio INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    descripcion TEXT,
                    precio REAL NOT NULL,
                    tipo_deporte TEXT
                )
            """
            )

            # Tabla relación reservas-servicios
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS reservas_servicios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_reserva INTEGER NOT NULL,
                    id_servicio INTEGER NOT NULL,
                    cantidad INTEGER DEFAULT 1,
                    FOREIGN KEY (id_reserva) REFERENCES reservas(id_reserva),
                    FOREIGN KEY (id_servicio) REFERENCES servicios_adicionales(id_servicio)
                )
            """
            )

            # Tabla torneos
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS torneos (
                    id_torneo INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    tipo_deporte TEXT NOT NULL,
                    fecha_inicio DATE NOT NULL,
                    fecha_fin DATE,
                    cantidad_equipos INTEGER NOT NULL,
                    estado TEXT DEFAULT 'En Progreso',
                    descripcion TEXT
                )
            """
            )

            # Tabla equipos
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS equipos (
                    id_equipo INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_torneo INTEGER NOT NULL,
                    nombre TEXT NOT NULL,
                    capitan TEXT,
                    contacto TEXT,
                    FOREIGN KEY (id_torneo) REFERENCES torneos(id_torneo)
                )
            """
            )

            # Tabla partidos
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS partidos (
                    id_partido INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_torneo INTEGER NOT NULL,
                    id_equipo1 INTEGER NOT NULL,
                    id_equipo2 INTEGER NOT NULL,
                    id_cancha INTEGER,
                    fecha DATE,
                    hora TIME,
                    resultado_equipo1 INTEGER,
                    resultado_equipo2 INTEGER,
                    estado TEXT DEFAULT 'Programado',
                    FOREIGN KEY (id_torneo) REFERENCES torneos(id_torneo),
                    FOREIGN KEY (id_equipo1) REFERENCES equipos(id_equipo),
                    FOREIGN KEY (id_equipo2) REFERENCES equipos(id_equipo),
                    FOREIGN KEY (id_cancha) REFERENCES canchas(id_cancha)
                )
            """
            )

    def insertar_datos_iniciales(self):
        with self.obtener_conexion() as conn:
            cursor = conn.cursor()

            # Verificar si ya hay datos
            cursor.execute("SELECT COUNT(*) FROM canchas")
            if cursor.fetchone()[0] > 0:
                return

            cursor.executemany(
                """
                INSERT INTO canchas (nombre, tipo_deporte, precio_hora, tiene_iluminacion)
                VALUES (?, ?, ?, ?)
            """,
                canchas_datos,
            )

            cursor.executemany(
                """
                INSERT INTO clientes (dni, nombre, apellido, telefono, email)
                VALUES (?, ?, ?, ?, ?)
            """,
                clientes_datos,
            )

            # Insertar horarios de ejemplo (todas las canchas abiertas de 8:00 a 22:00, lunes a domingo)
            horarios_datos = []
            for cancha_id in range(1, 8):  # IDs de canchas del 1 al 7
                for dia in range(7):  # Lunes a domingo
                    horarios_datos.append((cancha_id, dia, "08:00", "22:00", 1))

            cursor.executemany(
                """
                INSERT INTO horarios (id_cancha, dia_semana, hora_apertura, hora_cierre, disponible)
                VALUES (?, ?, ?, ?, ?)
            """,
                horarios_datos,
            )

            # Insertar servicios adicionales
            cursor.execute("SELECT COUNT(*) FROM servicios_adicionales")
            if cursor.fetchone()[0] == 0:
                servicios_datos = [
                    # Servicios generales
                    (
                        "Iluminación",
                        "Iluminación LED profesional para juego nocturno",
                        3000.0,
                        None,
                    ),
                    (
                        "Árbitro Profesional",
                        "Árbitro certificado para el partido",
                        5000.0,
                        None,
                    ),
                    (
                        "Pecheras (juego completo)",
                        "Set de 10 pecheras para diferenciación de equipos",
                        1500.0,
                        None,
                    ),
                    ("Planillero", "Servicio de planillero oficial", 2500.0, None),
                    # Servicios de Fútbol
                    ("Pelota de Fútbol", "Pelota oficial de fútbol", 1500.0, "Fútbol"),
                    # Servicios de Tenis
                    ("Raqueta de Tenis", "Raqueta profesional de tenis", 2000.0, "Tenis"),
                    (
                        "Pelota de Tenis (tubo)",
                        "Tubo con 3 pelotas de tenis",
                        1200.0,
                        "Tenis",
                    ),
                    # Servicios de Paddle
                    ("Paleta de Paddle", "Paleta profesional de paddle", 2500.0, "Paddle"),
                    (
                        "Pelota de Paddle (tubo)",
                        "Tubo con 3 pelotas de paddle",
                        1300.0,
                        "Paddle",
                    ),
                    # Servicios de Básquet
                    ("Pelota de Básquet", "Pelota oficial de básquet", 1800.0, "Básquet"),
                    # Servicios de Volley
                    ("Pelota de Volley", "Pelota oficial de volley", 1600.0, "Volley"),
                ]

                cursor.executemany(
                    """
                    INSERT INTO servicios_adicionales (nombre, descripcion, precio, tipo_deporte)
                    VALUES (?, ?, ?, ?)
                """,
                    servicios_datos,
                )
