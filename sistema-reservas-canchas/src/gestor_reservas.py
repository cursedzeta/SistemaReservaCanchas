from datetime import date, time, datetime, timedelta
from typing import List, Optional, Dict, Tuple
from base_datos import BaseDatos
from modelos import (
    Cliente,
    Cancha,
    Reserva,
    Horario,
    ServicioAdicional,
    Torneo,
    Equipo,
    Partido,
)


class GestorReservas:
    def __init__(self):
        self.bd = BaseDatos()

    # CRUD Clientes
    def agregar_cliente(self, cliente: Cliente) -> bool:
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO clientes (dni, nombre, apellido, telefono, email)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        cliente.dni,
                        cliente.nombre,
                        cliente.apellido,
                        cliente.telefono,
                        cliente.email,
                    ),
                )
                return True
        except Exception as e:
            print(f"Error al agregar cliente: {e}")
            return False

    def obtener_cliente(self, dni: str) -> Optional[Cliente]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clientes WHERE dni = ?", (dni,))
            fila = cursor.fetchone()
            if fila:
                return Cliente(*fila)
            return None

    def obtener_todos_clientes(self) -> List[Cliente]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clientes ORDER BY apellido, nombre")
            return [Cliente(*fila) for fila in cursor.fetchall()]

    def actualizar_cliente(self, cliente: Cliente) -> bool:
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE clientes SET nombre=?, apellido=?, telefono=?, email=?
                    WHERE dni=?
                """,
                    (
                        cliente.nombre,
                        cliente.apellido,
                        cliente.telefono,
                        cliente.email,
                        cliente.dni,
                    ),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar cliente: {e}")
            return False

    def eliminar_cliente(self, dni: str, forzar: bool = False) -> bool:
        """
        Elimina un cliente de la base de datos

        Args:
            dni: DNI del cliente a eliminar
            forzar: Si es True, elimina el cliente y todas sus reservas.
                   Si es False, solo elimina si no tiene reservas futuras activas.

        Returns:
            True si se eliminó correctamente, False en caso contrario
        """
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()

                if not forzar:
                    # Verificar si tiene reservas futuras activas (confirmadas o pendientes)
                    cursor.execute(
                        """SELECT COUNT(*) FROM reservas 
                           WHERE dni_cliente = ? 
                           AND estado IN ('Confirmada', 'Pendiente')
                           AND fecha >= date('now')""",
                        (dni,),
                    )
                    if cursor.fetchone()[0] > 0:
                        return False  # No se puede eliminar cliente con reservas futuras activas
                else:
                    # Eliminar primero todas las reservas del cliente
                    cursor.execute("DELETE FROM reservas WHERE dni_cliente = ?", (dni,))

                # Eliminar el cliente
                cursor.execute("DELETE FROM clientes WHERE dni = ?", (dni,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al eliminar cliente: {e}")
            return False

    # CRUD Canchas
    def agregar_cancha(self, cancha: Cancha = None, *, nombre: str = None, tipo_deporte: str = None, precio_hora: float = None, tiene_iluminacion: bool = None) -> bool:
        """Agregar una cancha - acepta objeto Cancha o parámetros individuales"""
        try:
            # Si se pasa un objeto Cancha, usar sus datos
            if cancha is not None:
                nombre_cancha = cancha.nombre
                tipo_deporte_cancha = cancha.tipo_deporte
                precio_hora_cancha = cancha.precio_hora
                tiene_iluminacion_cancha = cancha.tiene_iluminacion
            else:
                # Si se pasan parámetros individuales, usarlos
                if not all([nombre, tipo_deporte, precio_hora is not None]):
                    raise ValueError("Faltan parámetros requeridos")
                nombre_cancha = nombre
                tipo_deporte_cancha = tipo_deporte
                precio_hora_cancha = precio_hora
                tiene_iluminacion_cancha = tiene_iluminacion if tiene_iluminacion is not None else False
            
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO canchas (nombre, tipo_deporte, precio_hora, tiene_iluminacion)
                    VALUES (?, ?, ?, ?)
                """,
                    (
                        nombre_cancha,
                        tipo_deporte_cancha,
                        precio_hora_cancha,
                        tiene_iluminacion_cancha,
                    ),
                )
                return True
        except Exception as e:
            print(f"Error al agregar cancha: {e}")
            return False

    def obtener_cancha(self, id_cancha: int) -> Optional[Cancha]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM canchas WHERE id_cancha = ?", (id_cancha,))
            fila = cursor.fetchone()
            if fila:
                return Cancha(*fila)
            return None

    def obtener_todas_canchas(self) -> List[Cancha]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM canchas ORDER BY nombre")
            return [Cancha(*fila) for fila in cursor.fetchall()]

    def obtener_canchas_por_deporte(self, tipo_deporte: str) -> List[Cancha]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM canchas WHERE tipo_deporte = ? ORDER BY nombre",
                (tipo_deporte,),
            )
            return [Cancha(*fila) for fila in cursor.fetchall()]

    def actualizar_cancha(self, cancha: Cancha) -> bool:
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE canchas SET nombre=?, tipo_deporte=?, precio_hora=?, tiene_iluminacion=?
                    WHERE id_cancha=?
                """,
                    (
                        cancha.nombre,
                        cancha.tipo_deporte,
                        cancha.precio_hora,
                        cancha.tiene_iluminacion,
                        cancha.id_cancha,
                    ),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar cancha: {e}")
            return False

    def eliminar_cancha(self, id_cancha: int) -> bool:
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                # Verificar si tiene reservas futuras
                cursor.execute(
                    """
                    SELECT COUNT(*) FROM reservas 
                    WHERE id_cancha = ? AND fecha >= date('now')
                """,
                    (id_cancha,),
                )
                if cursor.fetchone()[0] > 0:
                    return False  # No se puede eliminar cancha con reservas futuras

                cursor.execute("DELETE FROM canchas WHERE id_cancha = ?", (id_cancha,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al eliminar cancha: {e}")
            return False

    # CRUD Reservas
    def crear_reserva(
        self, reserva: Reserva, servicios: Optional[Dict[int, int]] = None
    ) -> Optional[int]:
        """
        Crea una reserva y opcionalmente le agrega servicios
        Retorna el ID de la reserva creada, o None si falla
        """
        try:
            if not self.validar_disponibilidad(
                reserva.id_cancha, reserva.fecha, reserva.hora_inicio, reserva.hora_fin
            ):
                return None

            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO reservas (dni_cliente, id_cancha, fecha, hora_inicio, 
                                        hora_fin, precio_total, estado, metodo_pago, estado_pago)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        reserva.dni_cliente,
                        reserva.id_cancha,
                        reserva.fecha.isoformat(),
                        reserva.hora_inicio.strftime("%H:%M"),
                        reserva.hora_fin.strftime("%H:%M"),
                        reserva.precio_total,
                        reserva.estado,
                        reserva.metodo_pago,
                        getattr(reserva, 'estado_pago', 'Pendiente'),
                    ),
                )
                id_reserva = cursor.lastrowid

                # Agregar servicios si fueron especificados
                if servicios:
                    self.agregar_servicios_a_reserva(id_reserva, servicios)

                return id_reserva
        except Exception as e:
            print(f"Error al crear reserva: {e}")
            return None

    def obtener_reservas_cliente(self, dni_cliente: str) -> List[Reserva]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM reservas WHERE dni_cliente = ? 
                ORDER BY fecha DESC, hora_inicio DESC
            """,
                (dni_cliente,),
            )
            reservas = []
            for fila in cursor.fetchall():
                fecha = datetime.strptime(fila[3], "%Y-%m-%d").date()
                hora_inicio = datetime.strptime(fila[4], "%H:%M").time()
                hora_fin = datetime.strptime(fila[5], "%H:%M").time()
                metodo_pago = fila[8] if len(fila) > 8 else "Efectivo"
                estado_pago = fila[9] if len(fila) > 9 else "Pendiente"
                reservas.append(
                    Reserva(
                        fila[0],
                        fila[1],
                        fila[2],
                        fecha,
                        hora_inicio,
                        hora_fin,
                        fila[6],
                        fila[7],
                        metodo_pago,
                        estado_pago,
                    )
                )
            return reservas

    def obtener_todas_reservas(self) -> List[Reserva]:
        """Obtiene todas las reservas del sistema"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM reservas 
                ORDER BY fecha DESC, hora_inicio DESC
            """
            )
            reservas = []
            for fila in cursor.fetchall():
                fecha = datetime.strptime(fila[3], "%Y-%m-%d").date()
                hora_inicio = datetime.strptime(fila[4], "%H:%M").time()
                hora_fin = datetime.strptime(fila[5], "%H:%M").time()
                metodo_pago = fila[8] if len(fila) > 8 else "Efectivo"
                estado_pago = fila[9] if len(fila) > 9 else "Pendiente"
                reservas.append(
                    Reserva(
                        fila[0],
                        fila[1],
                        fila[2],
                        fecha,
                        hora_inicio,
                        hora_fin,
                        fila[6],
                        fila[7],
                        metodo_pago,
                        estado_pago,
                    )
                )
            return reservas

    def obtener_reservas_cancha(
        self, id_cancha: int, fecha_desde: date, fecha_hasta: date
    ) -> List[Reserva]:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM reservas 
                WHERE id_cancha = ? AND fecha BETWEEN ? AND ?
                ORDER BY fecha, hora_inicio
            """,
                (id_cancha, fecha_desde.isoformat(), fecha_hasta.isoformat()),
            )
            reservas = []
            for fila in cursor.fetchall():
                fecha = datetime.strptime(fila[3], "%Y-%m-%d").date()
                hora_inicio = datetime.strptime(fila[4], "%H:%M").time()
                hora_fin = datetime.strptime(fila[5], "%H:%M").time()
                metodo_pago = fila[8] if len(fila) > 8 else "Efectivo"
                reservas.append(
                    Reserva(
                        fila[0],
                        fila[1],
                        fila[2],
                        fecha,
                        hora_inicio,
                        hora_fin,
                        fila[6],
                        fila[7],
                        metodo_pago,
                    )
                )
            return reservas

    def obtener_todas_reservas_cancha(self, id_cancha: int) -> List[Reserva]:
        """Obtiene todas las reservas de una cancha específica (para reportes)"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM reservas 
                WHERE id_cancha = ?
                ORDER BY fecha, hora_inicio
            """,
                (id_cancha,),
            )
            reservas = []
            for fila in cursor.fetchall():
                fecha = datetime.strptime(fila[3], "%Y-%m-%d").date()
                hora_inicio = datetime.strptime(fila[4], "%H:%M").time()
                hora_fin = datetime.strptime(fila[5], "%H:%M").time()
                metodo_pago = fila[8] if len(fila) > 8 else "Efectivo"
                reservas.append(
                    Reserva(
                        fila[0],
                        fila[1],
                        fila[2],
                        fecha,
                        hora_inicio,
                        hora_fin,
                        fila[6],
                        fila[7],
                        metodo_pago,
                    )
                )
            return reservas

    def cancelar_reserva(self, id_reserva: int) -> bool:
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE reservas SET estado = 'Cancelada' 
                    WHERE id_reserva = ?
                """,
                    (id_reserva,),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al cancelar reserva: {e}")
            return False

    def modificar_reserva(self, id_reserva: int, nueva_fecha: date, nueva_hora_inicio: time, nueva_hora_fin: time, nuevo_precio: float) -> bool:
        """Modifica una reserva existente"""
        try:
            # Primero verificar que la reserva existe y no está cancelada
            reserva_actual = self.obtener_reserva_por_id(id_reserva)
            if not reserva_actual:
                return False
            
            if reserva_actual.estado == 'Cancelada':
                return False
            
            # Verificar disponibilidad en la nueva fecha/hora (excluyendo la reserva actual)
            if not self.validar_disponibilidad_modificacion(reserva_actual.id_cancha, nueva_fecha, nueva_hora_inicio, nueva_hora_fin, id_reserva):
                return False
            
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE reservas 
                    SET fecha = ?, hora_inicio = ?, hora_fin = ?, precio_total = ?
                    WHERE id_reserva = ?
                    """,
                    (nueva_fecha.strftime('%Y-%m-%d'), nueva_hora_inicio.strftime('%H:%M'), 
                     nueva_hora_fin.strftime('%H:%M'), nuevo_precio, id_reserva),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al modificar reserva: {e}")
            return False

    def obtener_reserva_por_id(self, id_reserva: int) -> Optional[Reserva]:
        """Obtiene una reserva por su ID"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM reservas WHERE id_reserva = ?", (id_reserva,))
                fila = cursor.fetchone()
                if fila:
                    fecha = datetime.strptime(fila[3], "%Y-%m-%d").date()
                    hora_inicio = datetime.strptime(fila[4], "%H:%M").time()
                    hora_fin = datetime.strptime(fila[5], "%H:%M").time()
                    metodo_pago = fila[8] if len(fila) > 8 else "Efectivo"
                    estado_pago = fila[9] if len(fila) > 9 else "Pendiente"
                    return Reserva(
                        fila[0], fila[1], fila[2], fecha, hora_inicio, hora_fin,
                        fila[6], fila[7], metodo_pago, estado_pago
                    )
                return None
        except Exception as e:
            print(f"Error al obtener reserva: {e}")
            return None

    def validar_disponibilidad_modificacion(self, id_cancha: int, fecha: date, hora_inicio: time, hora_fin: time, id_reserva_excluir: int) -> bool:
        """Valida disponibilidad excluyendo una reserva específica (para modificaciones)"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT COUNT(*) FROM reservas 
                WHERE id_cancha = ? AND fecha = ? AND estado != 'Cancelada' AND id_reserva != ?
                AND ((hora_inicio < ? AND hora_fin > ?) OR 
                     (hora_inicio < ? AND hora_fin > ?) OR
                     (hora_inicio >= ? AND hora_fin <= ?))
                """,
                (id_cancha, fecha.strftime('%Y-%m-%d'), id_reserva_excluir,
                 hora_fin.strftime('%H:%M'), hora_inicio.strftime('%H:%M'),
                 hora_inicio.strftime('%H:%M'), hora_inicio.strftime('%H:%M'),
                 hora_inicio.strftime('%H:%M'), hora_fin.strftime('%H:%M'))
            )
            return cursor.fetchone()[0] == 0

    def actualizar_estado_pago(self, id_reserva: int, nuevo_estado_pago: str, metodo_pago: str = None) -> bool:
        """Actualiza el estado de pago de una reserva"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                if metodo_pago:
                    cursor.execute(
                        """
                        UPDATE reservas 
                        SET estado_pago = ?, metodo_pago = ?
                        WHERE id_reserva = ?
                        """,
                        (nuevo_estado_pago, metodo_pago, id_reserva),
                    )
                else:
                    cursor.execute(
                        """
                        UPDATE reservas 
                        SET estado_pago = ?
                        WHERE id_reserva = ?
                        """,
                        (nuevo_estado_pago, id_reserva),
                    )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar estado de pago: {e}")
            return False

    def validar_disponibilidad(
        self, id_cancha: int, fecha: date, hora_inicio: time, hora_fin: time
    ) -> bool:
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT COUNT(*) FROM reservas 
                WHERE id_cancha = ? AND fecha = ? AND estado != 'Cancelada'
                AND ((hora_inicio <= ? AND hora_fin > ?) OR 
                     (hora_inicio < ? AND hora_fin >= ?) OR
                     (hora_inicio >= ? AND hora_fin <= ?))
            """,
                (
                    id_cancha,
                    fecha.isoformat(),
                    hora_inicio.strftime("%H:%M"),
                    hora_inicio.strftime("%H:%M"),
                    hora_fin.strftime("%H:%M"),
                    hora_fin.strftime("%H:%M"),
                    hora_inicio.strftime("%H:%M"),
                    hora_fin.strftime("%H:%M"),
                ),
            )
            return cursor.fetchone()[0] == 0

    def obtener_horarios_ocupados(
        self, id_cancha: int, fecha: date
    ) -> List[Tuple[time, time]]:
        """Obtiene los horarios ocupados de una cancha en una fecha específica"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT hora_inicio, hora_fin FROM reservas 
                WHERE id_cancha = ? AND fecha = ? AND estado != 'Cancelada'
                ORDER BY hora_inicio
            """,
                (id_cancha, fecha.isoformat()),
            )

            horarios = []
            for fila in cursor.fetchall():
                hora_inicio = datetime.strptime(fila[0], "%H:%M").time()
                hora_fin = datetime.strptime(fila[1], "%H:%M").time()
                horarios.append((hora_inicio, hora_fin))
            return horarios

    # CRUD Servicios Adicionales
    def obtener_servicios_por_deporte(
        self, tipo_deporte: Optional[str] = None
    ) -> List[ServicioAdicional]:
        """Obtiene servicios adicionales, opcionalmente filtrados por tipo de deporte"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            if tipo_deporte:
                cursor.execute(
                    """
                    SELECT * FROM servicios_adicionales 
                    WHERE tipo_deporte = ? OR tipo_deporte IS NULL
                    ORDER BY nombre
                """,
                    (tipo_deporte,),
                )
            else:
                cursor.execute(
                    """
                    SELECT * FROM servicios_adicionales 
                    ORDER BY nombre
                """
                )

            servicios = []
            for fila in cursor.fetchall():
                servicios.append(
                    ServicioAdicional(fila[0], fila[1], fila[2], fila[3], fila[4])
                )
            return servicios

    def obtener_todos_servicios(self) -> List[ServicioAdicional]:
        """Obtiene todos los servicios adicionales disponibles"""
        return self.obtener_servicios_por_deporte()

    def agregar_servicios_a_reserva(
        self, id_reserva: int, servicios: Dict[int, int]
    ) -> bool:
        """
        Agrega servicios a una reserva
        servicios: Dict con {id_servicio: cantidad}
        """
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                for id_servicio, cantidad in servicios.items():
                    cursor.execute(
                        """
                        INSERT INTO reservas_servicios (id_reserva, id_servicio, cantidad)
                        VALUES (?, ?, ?)
                    """,
                        (id_reserva, id_servicio, cantidad),
                    )
                return True
        except Exception as e:
            print(f"Error al agregar servicios a reserva: {e}")
            return False

    def obtener_servicios_reserva(self, id_reserva: int) -> List[Dict]:
        """Obtiene los servicios asociados a una reserva"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT s.*, rs.cantidad
                FROM servicios_adicionales s
                JOIN reservas_servicios rs ON s.id_servicio = rs.id_servicio
                WHERE rs.id_reserva = ?
            """,
                (id_reserva,),
            )

            servicios = []
            for fila in cursor.fetchall():
                servicios.append(
                    {
                        "servicio": ServicioAdicional(
                            fila[0], fila[1], fila[2], fila[3], fila[4]
                        ),
                        "cantidad": fila[5],
                        "subtotal": fila[3] * fila[5],
                    }
                )
            return servicios

    # CRUD Torneos
    def crear_torneo(self, torneo: Torneo) -> Optional[int]:
        """Crea un nuevo torneo"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO torneos (nombre, tipo_deporte, fecha_inicio, fecha_fin, 
                                       cantidad_equipos, estado, descripcion)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        torneo.nombre,
                        torneo.tipo_deporte,
                        torneo.fecha_inicio.isoformat(),
                        torneo.fecha_fin.isoformat() if torneo.fecha_fin else None,
                        torneo.cantidad_equipos,
                        torneo.estado,
                        torneo.descripcion,
                    ),
                )
                return cursor.lastrowid
        except Exception as e:
            print(f"Error al crear torneo: {e}")
            return None

    def obtener_torneos(self) -> List[Torneo]:
        """Obtiene todos los torneos"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM torneos ORDER BY fecha_inicio DESC")

            torneos = []
            for fila in cursor.fetchall():
                fecha_inicio = datetime.strptime(fila[3], "%Y-%m-%d").date()
                fecha_fin = (
                    datetime.strptime(fila[4], "%Y-%m-%d").date() if fila[4] else None
                )
                torneos.append(
                    Torneo(
                        fila[0],
                        fila[1],
                        fila[2],
                        fecha_inicio,
                        fila[5],
                        fecha_fin,
                        fila[6],
                        fila[7] or "",
                    )
                )
            return torneos

    def obtener_todos_torneos(self) -> List[Torneo]:
        """Alias para obtener_torneos para compatibilidad con la interfaz"""
        return self.obtener_torneos()

    def agregar_equipo(self, equipo: Equipo) -> Optional[int]:
        """Agrega un equipo a un torneo"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO equipos (id_torneo, nombre, capitan, contacto)
                    VALUES (?, ?, ?, ?)
                """,
                    (equipo.id_torneo, equipo.nombre, equipo.capitan, equipo.contacto),
                )
                return cursor.lastrowid
        except Exception as e:
            print(f"Error al agregar equipo: {e}")
            return None

    def obtener_equipos_torneo(self, id_torneo: int) -> List[Equipo]:
        """Obtiene los equipos de un torneo"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM equipos WHERE id_torneo = ? ORDER BY nombre",
                (id_torneo,),
            )

            equipos = []
            for fila in cursor.fetchall():
                equipos.append(
                    Equipo(fila[0], fila[1], fila[2], fila[3] or "", fila[4] or "")
                )
            return equipos

    def crear_partido(self, partido: Partido) -> Optional[int]:
        """Crea un nuevo partido"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO partidos (id_torneo, id_equipo1, id_equipo2, id_cancha,
                                        fecha, hora, resultado_equipo1, resultado_equipo2, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        partido.id_torneo,
                        partido.id_equipo1,
                        partido.id_equipo2,
                        partido.id_cancha,
                        partido.fecha.isoformat() if partido.fecha else None,
                        partido.hora.strftime("%H:%M") if partido.hora else None,
                        partido.resultado_equipo1,
                        partido.resultado_equipo2,
                        partido.estado,
                    ),
                )
                return cursor.lastrowid
        except Exception as e:
            print(f"Error al crear partido: {e}")
            return None

    def obtener_partidos_torneo(self, id_torneo: int) -> List[Partido]:
        """Obtiene los partidos de un torneo"""
        with self.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM partidos WHERE id_torneo = ? ORDER BY fecha, hora",
                (id_torneo,),
            )

            partidos = []
            for fila in cursor.fetchall():
                fecha = (
                    datetime.strptime(fila[5], "%Y-%m-%d").date() if fila[5] else None
                )
                hora = datetime.strptime(fila[6], "%H:%M").time() if fila[6] else None
                partidos.append(
                    Partido(
                        fila[0],
                        fila[1],
                        fila[2],
                        fila[3],
                        fila[4],
                        fecha,
                        hora,
                        fila[7],
                        fila[8],
                        fila[9],
                    )
                )
            return partidos

    def actualizar_resultado_partido(
        self, id_partido: int, resultado_eq1: int, resultado_eq2: int
    ) -> bool:
        """Actualiza el resultado de un partido"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE partidos 
                    SET resultado_equipo1 = ?, resultado_equipo2 = ?, estado = 'Jugado'
                    WHERE id_partido = ?
                """,
                    (resultado_eq1, resultado_eq2, id_partido),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar resultado: {e}")
            return False

    # Métodos adicionales para CRUD completo
    
    def actualizar_torneo(self, torneo: Torneo) -> bool:
        """Actualiza un torneo existente"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE torneos 
                    SET nombre = ?, tipo_deporte = ?, fecha_inicio = ?, 
                        cantidad_equipos = ?, estado = ?, descripcion = ?
                    WHERE id_torneo = ?
                """,
                    (
                        torneo.nombre,
                        torneo.tipo_deporte,
                        torneo.fecha_inicio.isoformat(),
                        torneo.cantidad_equipos,
                        torneo.estado,
                        torneo.descripcion,
                        torneo.id_torneo,
                    ),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar torneo: {e}")
            return False

    def eliminar_torneo(self, id_torneo: int) -> bool:
        """Elimina un torneo y todos sus datos relacionados"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                
                # Eliminar partidos del torneo
                cursor.execute("DELETE FROM partidos WHERE id_torneo = ?", (id_torneo,))
                
                # Eliminar equipos del torneo
                cursor.execute("DELETE FROM equipos WHERE id_torneo = ?", (id_torneo,))
                
                # Eliminar el torneo
                cursor.execute("DELETE FROM torneos WHERE id_torneo = ?", (id_torneo,))
                
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al eliminar torneo: {e}")
            return False

    def actualizar_equipo(self, equipo: Equipo) -> bool:
        """Actualiza un equipo existente"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    UPDATE equipos 
                    SET nombre = ?, capitan = ?, contacto = ?
                    WHERE id_equipo = ?
                """,
                    (equipo.nombre, equipo.capitan, equipo.contacto, equipo.id_equipo),
                )
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar equipo: {e}")
            return False

    def eliminar_equipo(self, id_equipo: int) -> bool:
        """Elimina un equipo y sus partidos relacionados"""
        try:
            with self.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                
                # Eliminar partidos donde participa el equipo
                cursor.execute(
                    """DELETE FROM partidos 
                       WHERE id_equipo1 = ? OR id_equipo2 = ?""",
                    (id_equipo, id_equipo),
                )
                
                # Eliminar el equipo
                cursor.execute("DELETE FROM equipos WHERE id_equipo = ?", (id_equipo,))
                
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al eliminar equipo: {e}")
            return False
