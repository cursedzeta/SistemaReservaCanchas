from datetime import datetime, date, time
from typing import Optional


class Cliente:
    def __init__(self, dni: str, nombre: str, apellido: str, telefono: str, email: str):
        self.dni = dni
        self.nombre = nombre
        self.apellido = apellido
        self.telefono = telefono
        self.email = email

    def __str__(self):
        return f"{self.nombre} {self.apellido} (DNI: {self.dni})"


class Cancha:
    def __init__(
        self,
        id_cancha: int,
        nombre: str,
        tipo_deporte: str,
        precio_hora: float,
        tiene_iluminacion: bool = False,
    ):
        self.id_cancha = id_cancha
        self.nombre = nombre
        self.tipo_deporte = tipo_deporte
        self.precio_hora = precio_hora
        self.tiene_iluminacion = tiene_iluminacion

    def __str__(self):
        return f"{self.nombre} ({self.tipo_deporte})"


class Reserva:
    def __init__(
        self,
        id_reserva: int,
        dni_cliente: str,
        id_cancha: int,
        fecha: date,
        hora_inicio: time,
        hora_fin: time,
        precio_total: float,
        estado: str = "Confirmada",
        metodo_pago: str = "Efectivo",
        estado_pago: str = "Pendiente",
    ):
        self.id_reserva = id_reserva
        self.dni_cliente = dni_cliente
        self.id_cancha = id_cancha
        self.fecha = fecha
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin
        self.precio_total = precio_total
        self.estado = estado  # Confirmada, Cancelada, Completada
        self.metodo_pago = (
            metodo_pago  # Efectivo, Tarjeta Crédito, Tarjeta Débito, Transferencia
        )
        self.estado_pago = estado_pago  # Pendiente, Pagado, Fallido

    def duracion_horas(self) -> float:
        inicio_minutos = self.hora_inicio.hour * 60 + self.hora_inicio.minute
        fin_minutos = self.hora_fin.hour * 60 + self.hora_fin.minute
        return (fin_minutos - inicio_minutos) / 60

    def __str__(self):
        return f"Reserva {self.id_reserva}: {self.fecha} {self.hora_inicio}-{self.hora_fin}"


class Horario:
    def __init__(
        self,
        id_cancha: int,
        dia_semana: int,
        hora_apertura: time,
        hora_cierre: time,
        disponible: bool = True,
    ):
        self.id_cancha = id_cancha
        self.dia_semana = dia_semana  # 0=Lunes, 6=Domingo
        self.hora_apertura = hora_apertura
        self.hora_cierre = hora_cierre
        self.disponible = disponible


class ServicioAdicional:
    def __init__(
        self,
        id_servicio: int,
        nombre: str,
        descripcion: str,
        precio: float,
        tipo_deporte: Optional[str] = None,
    ):
        self.id_servicio = id_servicio
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.tipo_deporte = tipo_deporte

    def __str__(self):
        return f"{self.nombre} - ${self.precio:,.2f}"


class Torneo:
    def __init__(
        self,
        id_torneo: int,
        nombre: str,
        tipo_deporte: str,
        fecha_inicio: date,
        cantidad_equipos: int,
        fecha_fin: Optional[date] = None,
        estado: str = "En Progreso",
        descripcion: str = "",
    ):
        self.id_torneo = id_torneo
        self.nombre = nombre
        self.tipo_deporte = tipo_deporte
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.cantidad_equipos = cantidad_equipos
        self.estado = estado  # En Progreso, Finalizado, Cancelado
        self.descripcion = descripcion

    def __str__(self):
        return f"{self.nombre} ({self.tipo_deporte})"


class Equipo:
    def __init__(
        self,
        id_equipo: int,
        id_torneo: int,
        nombre: str,
        capitan: str = "",
        contacto: str = "",
    ):
        self.id_equipo = id_equipo
        self.id_torneo = id_torneo
        self.nombre = nombre
        self.capitan = capitan
        self.contacto = contacto

    def __str__(self):
        return self.nombre


class Partido:
    def __init__(
        self,
        id_partido: int,
        id_torneo: int,
        id_equipo1: int,
        id_equipo2: int,
        id_cancha: Optional[int] = None,
        fecha: Optional[date] = None,
        hora: Optional[time] = None,
        resultado_equipo1: Optional[int] = None,
        resultado_equipo2: Optional[int] = None,
        estado: str = "Programado",
    ):
        self.id_partido = id_partido
        self.id_torneo = id_torneo
        self.id_equipo1 = id_equipo1
        self.id_equipo2 = id_equipo2
        self.id_cancha = id_cancha
        self.fecha = fecha
        self.hora = hora
        self.resultado_equipo1 = resultado_equipo1
        self.resultado_equipo2 = resultado_equipo2
        self.estado = estado  # Programado, Jugado, Cancelado

    def __str__(self):
        return f"Partido {self.id_partido}: Equipo {self.id_equipo1} vs Equipo {self.id_equipo2}"
