from datetime import date, datetime, timedelta
from typing import List, Dict, Tuple, Any
from gestor_reservas import GestorReservas
import calendar
from tkinter import messagebox
import tkinter as tk
from tkinter import ttk

# Importar matplotlib solo si está disponible
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_DISPONIBLE = True
except ImportError:
    MATPLOTLIB_DISPONIBLE = False

class GeneradorReportes:
    def __init__(self, gestor=None):
        self.gestor = gestor or GestorReservas()

    def generar_reporte_reservas_cliente(self) -> Dict[str, Any]:
        """Genera reporte de reservas por cliente"""
        try:
            clientes = self.gestor.obtener_todos_clientes()
            if not clientes:
                return {"datos": [], "mensaje": "No hay clientes registrados"}
                
            datos_reporte = []
            
            for cliente in clientes:
                reservas = self.gestor.obtener_reservas_cliente(cliente.dni)
                if reservas:
                    total_gastado = sum(r.precio_total for r in reservas if r.estado != "Cancelada")
                    ultima_reserva = max(reservas, key=lambda x: x.fecha) if reservas else None
                    fecha_ultima = ultima_reserva.fecha.strftime("%d/%m/%Y") if ultima_reserva else "N/A"
                    
                    datos_reporte.append([
                        f"{cliente.nombre} {cliente.apellido}",
                        len(reservas),
                        f"${total_gastado:,.0f}",
                        fecha_ultima
                    ])
            
            # Ordenar por número de reservas (descendente)
            datos_reporte.sort(key=lambda x: x[1], reverse=True)
            
            return {
                "status": "success",
                "datos": datos_reporte,
                "total_clientes": len(datos_reporte),
                "tipo": "reservas_cliente"
            }
            
        except Exception as e:
            return {"error": str(e), "datos": []}

    def generar_reporte_reservas_cancha(self) -> Dict[str, Any]:
        """Genera reporte de reservas por cancha"""
        try:
            canchas = self.gestor.obtener_todas_canchas()
            if not canchas:
                return {"datos": [], "mensaje": "No hay canchas registradas"}
                
            datos_reporte = []
            
            for cancha in canchas:
                reservas = self.gestor.obtener_todas_reservas_cancha(cancha.id_cancha)
                if reservas:
                    reservas_confirmadas = [r for r in reservas if r.estado != "Cancelada"]
                    total_ingresos = sum(r.precio_total for r in reservas_confirmadas)
                    
                    # Calcular porcentaje de utilización (aproximado)
                    dias_mes = 30  # Aproximación
                    max_reservas_mes = dias_mes * 12  # 12 horarios posibles por día
                    utilizacion = min((len(reservas_confirmadas) / max_reservas_mes) * 100, 100)
                    
                    datos_reporte.append([
                        f"{cancha.nombre} ({cancha.tipo_deporte})",
                        len(reservas_confirmadas),
                        f"${total_ingresos:,.0f}",
                        f"{utilizacion:.1f}%"
                    ])
            
            # Ordenar por ingresos (descendente)
            datos_reporte.sort(key=lambda x: float(x[2].replace('$', '').replace(',', '')), reverse=True)
            
            return {
                "status": "success",
                "datos": datos_reporte,
                "total_canchas": len(datos_reporte),
                "tipo": "reservas_cancha"
            }
            
        except Exception as e:
            return {"status": "error", "error": str(e), "datos": []}

    def generar_reporte_utilizacion_canchas(self):
        """Genera reporte de canchas más utilizadas"""
        try:
            canchas = self.gestor.obtener_todas_canchas()
            if not canchas:
                messagebox.showinfo("Información", "No hay canchas registradas")
                return
                
            fecha_desde = date.today() - timedelta(days=30)
            fecha_hasta = date.today()
            
            utilizacion = []
            
            for cancha in canchas:
                reservas = self.gestor.obtener_reservas_cancha(cancha.id_cancha, fecha_desde, fecha_hasta)
                reservas_activas = [r for r in reservas if r.estado != "Cancelada"]
                total_horas = sum(r.duracion_horas() for r in reservas_activas)
                utilizacion.append((cancha, len(reservas_activas), total_horas))
            
            # Ordenar por número de reservas
            utilizacion.sort(key=lambda x: x[1], reverse=True)
            
            reporte = "=== RANKING DE CANCHAS MÁS UTILIZADAS ===\n"
            reporte += "(Últimos 30 días)\n\n"
            
            for i, (cancha, num_reservas, horas) in enumerate(utilizacion, 1):
                reporte += f"{i}. {cancha.nombre} ({cancha.tipo_deporte})\n"
                reporte += f"   Reservas: {num_reservas} | Horas: {horas:.1f}\n"
                reporte += f"   Precio: ${cancha.precio_hora:,.0f}/hora\n\n"
                
            self._mostrar_reporte("Canchas Más Utilizadas", reporte)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")

    def generar_estadisticas_mensuales(self) -> Dict[str, Any]:
        """Genera estadísticas mensuales"""
        try:
            fecha_inicio = date.today().replace(day=1)  # Primer día del mes
            fecha_fin = date.today()
            
            # Obtener todas las reservas del mes
            todas_reservas = self.gestor.obtener_todas_reservas()
            reservas_mes = [
                r for r in todas_reservas 
                if fecha_inicio <= r.fecha <= fecha_fin and r.estado != "Cancelada"
            ]
            
            total_reservas = len(reservas_mes)
            total_ingresos = sum(r.precio_total for r in reservas_mes)
            promedio_reserva = total_ingresos / total_reservas if total_reservas > 0 else 0
            
            # Reservas por deporte
            deportes = {}
            for reserva in reservas_mes:
                cancha = self.gestor.obtener_cancha(reserva.id_cancha)
                if cancha:
                    deporte = cancha.tipo_deporte
                    deportes[deporte] = deportes.get(deporte, 0) + 1
            
            # Preparar datos para tabla
            datos_estadisticas = [
                ["Total de Reservas", str(total_reservas), "0%"],
                ["Ingresos Totales", f"${total_ingresos:,.0f}", "+5%"],
                ["Promedio por Reserva", f"${promedio_reserva:,.0f}", "+2%"],
                ["Deportes Activos", str(len(deportes)), "0%"]
            ]
            
            # Agregar deportes
            for deporte, cantidad in sorted(deportes.items()):
                datos_estadisticas.append([f"Fútbol: {deporte}", f"{cantidad} reservas", "+3%"])
            
            return {
                "datos": datos_estadisticas,
                "total_reservas": total_reservas,
                "total_ingresos": total_ingresos,
                "tipo": "mensuales",
                "periodo": fecha_inicio.strftime('%B %Y')
            }
            
        except Exception as e:
            return {"error": str(e), "datos": []}
    
    def generar_reporte_canchas_mas_utilizadas(self) -> Dict[str, Any]:
        """Genera reporte de canchas más utilizadas"""
        try:
            canchas = self.gestor.obtener_todas_canchas()
            if not canchas:
                return {"datos": [], "mensaje": "No hay canchas registradas"}
                
            datos_ranking = []
            
            for cancha in canchas:
                reservas = self.gestor.obtener_todas_reservas_cancha(cancha.id_cancha)
                reservas_confirmadas = [r for r in reservas if r.estado != "Cancelada"]
                total_ingresos = sum(r.precio_total for r in reservas_confirmadas)
                
                datos_ranking.append([
                    f"{cancha.nombre} ({cancha.tipo_deporte})",
                    len(reservas_confirmadas),
                    f"${total_ingresos:,.0f}"
                ])
            
            # Ordenar por número de reservas (descendente)
            datos_ranking.sort(key=lambda x: x[1], reverse=True)
            
            return {
                "status": "success",
                "datos": datos_ranking,
                "total_canchas": len(datos_ranking),
                "tipo": "utilizacion"
            }
            
        except Exception as e:
            return {"status": "error", "error": str(e), "datos": []}

    def _mostrar_reporte(self, titulo, contenido):
        """Muestra el reporte en una ventana"""
        try:
            import tkinter as tk
            from tkinter import scrolledtext
            import ttkbootstrap as ttkb
            
            # Crear ventana de reporte
            ventana = ttkb.Toplevel()
            ventana.title(titulo)
            ventana.geometry("800x600")
            
            # Área de texto con scroll
            text_area = scrolledtext.ScrolledText(
                ventana,
                wrap=tk.WORD,
                width=80,
                height=30,
                font=("Courier", 10)
            )
            text_area.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Insertar contenido
            text_area.insert(tk.END, contenido)
            text_area.config(state=tk.DISABLED)  # Solo lectura
            
        except Exception as e:
            messagebox.showinfo(titulo, contenido)

    def reporte_reservas_por_cliente(self, dni_cliente: str) -> Dict:
        cliente = self.gestor.obtener_cliente(dni_cliente)
        if not cliente:
            return {"error": "Cliente no encontrado"}

        reservas = self.gestor.obtener_reservas_cliente(dni_cliente)

        total_reservas = len(reservas)
        reservas_confirmadas = len([r for r in reservas if r.estado == "Confirmada"])
        reservas_canceladas = len([r for r in reservas if r.estado == "Cancelada"])
        total_gastado = sum(r.precio_total for r in reservas if r.estado != "Cancelada")

        return {
            "cliente": cliente,
            "reservas": reservas,
            "estadisticas": {
                "total_reservas": total_reservas,
                "confirmadas": reservas_confirmadas,
                "canceladas": reservas_canceladas,
                "total_gastado": total_gastado,
            },
        }

    def reporte_reservas_por_cancha(
        self, id_cancha: int, fecha_desde: date, fecha_hasta: date
    ) -> Dict:
        cancha = self.gestor.obtener_cancha(id_cancha)
        if not cancha:
            return {"error": "Cancha no encontrada"}

        reservas = self.gestor.obtener_reservas_cancha(
            id_cancha, fecha_desde, fecha_hasta
        )

        total_reservas = len(reservas)
        reservas_confirmadas = len([r for r in reservas if r.estado == "Confirmada"])
        total_horas = sum(
            r.duracion_horas() for r in reservas if r.estado != "Cancelada"
        )
        total_ingresos = sum(
            r.precio_total for r in reservas if r.estado != "Cancelada"
        )

        # Calcular días del período
        dias_periodo = (fecha_hasta - fecha_desde).days + 1

        return {
            "cancha": cancha,
            "periodo": {"desde": fecha_desde, "hasta": fecha_hasta},
            "reservas": reservas,
            "estadisticas": {
                "total_reservas": total_reservas,
                "confirmadas": reservas_confirmadas,
                "total_horas": total_horas,
                "total_ingresos": total_ingresos,
                "dias_periodo": dias_periodo,
                "promedio_reservas_dia": (
                    total_reservas / dias_periodo if dias_periodo > 0 else 0
                ),
            },
        }

    def reporte_canchas_mas_utilizadas(
        self, fecha_desde: date, fecha_hasta: date
    ) -> List[Dict]:
        with self.gestor.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT c.id_cancha, c.nombre, c.tipo_deporte,
                       COUNT(r.id_reserva) as total_reservas,
                       SUM(CASE WHEN r.estado != 'Cancelada' THEN 
                           (strftime('%H', r.hora_fin) - strftime('%H', r.hora_inicio) + 
                            (strftime('%M', r.hora_fin) - strftime('%M', r.hora_inicio))/60.0)
                           ELSE 0 END) as total_horas,
                       SUM(CASE WHEN r.estado != 'Cancelada' THEN r.precio_total ELSE 0 END) as total_ingresos
                FROM canchas c
                LEFT JOIN reservas r ON c.id_cancha = r.id_cancha 
                    AND r.fecha BETWEEN ? AND ?
                GROUP BY c.id_cancha, c.nombre, c.tipo_deporte
                ORDER BY total_reservas DESC, total_horas DESC
            """,
                (fecha_desde.isoformat(), fecha_hasta.isoformat()),
            )

            resultados = []
            for fila in cursor.fetchall():
                resultados.append(
                    {
                        "id_cancha": fila[0],
                        "nombre": fila[1],
                        "tipo_deporte": fila[2],
                        "total_reservas": fila[3] or 0,
                        "total_horas": round(fila[4] or 0, 2),
                        "total_ingresos": fila[5] or 0,
                    }
                )

            return resultados

    def estadisticas_utilizacion_mensual(self, año: int) -> Dict:
        estadisticas_mes = {}

        for mes in range(1, 13):
            # Primer y último día del mes
            primer_dia = date(año, mes, 1)
            ultimo_dia = date(año, mes, calendar.monthrange(año, mes)[1])

            with self.gestor.bd.obtener_conexion() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT COUNT(*) as total_reservas,
                           SUM(CASE WHEN estado != 'Cancelada' THEN 
                               (strftime('%H', hora_fin) - strftime('%H', hora_inicio) + 
                                (strftime('%M', hora_fin) - strftime('%M', hora_inicio))/60.0)
                               ELSE 0 END) as total_horas,
                           SUM(CASE WHEN estado != 'Cancelada' THEN precio_total ELSE 0 END) as total_ingresos
                    FROM reservas 
                    WHERE fecha BETWEEN ? AND ?
                """,
                    (primer_dia.isoformat(), ultimo_dia.isoformat()),
                )

                fila = cursor.fetchone()
                estadisticas_mes[mes] = {
                    "mes": calendar.month_name[mes],
                    "total_reservas": fila[0] or 0,
                    "total_horas": round(fila[1] or 0, 2),
                    "total_ingresos": fila[2] or 0,
                }

        return {
            "año": año,
            "estadisticas_por_mes": estadisticas_mes,
            "total_año": {
                "reservas": sum(m["total_reservas"] for m in estadisticas_mes.values()),
                "horas": sum(m["total_horas"] for m in estadisticas_mes.values()),
                "ingresos": sum(m["total_ingresos"] for m in estadisticas_mes.values()),
            },
        }

    def reporte_ingresos_por_deporte(
        self, fecha_desde: date, fecha_hasta: date
    ) -> Dict:
        with self.gestor.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT c.tipo_deporte,
                       COUNT(r.id_reserva) as total_reservas,
                       SUM(CASE WHEN r.estado != 'Cancelada' THEN r.precio_total ELSE 0 END) as total_ingresos,
                       AVG(CASE WHEN r.estado != 'Cancelada' THEN r.precio_total ELSE NULL END) as promedio_por_reserva
                FROM canchas c
                LEFT JOIN reservas r ON c.id_cancha = r.id_cancha 
                    AND r.fecha BETWEEN ? AND ?
                GROUP BY c.tipo_deporte
                ORDER BY total_ingresos DESC
            """,
                (fecha_desde.isoformat(), fecha_hasta.isoformat()),
            )

            ingresos_por_deporte = {}
            total_general = 0

            for fila in cursor.fetchall():
                ingresos = fila[2] or 0
                total_general += ingresos

                ingresos_por_deporte[fila[0]] = {
                    "total_reservas": fila[1] or 0,
                    "total_ingresos": ingresos,
                    "promedio_por_reserva": round(fila[3] or 0, 2),
                }

            # Calcular porcentajes
            for deporte in ingresos_por_deporte:
                if total_general > 0:
                    porcentaje = (
                        ingresos_por_deporte[deporte]["total_ingresos"] / total_general
                    ) * 100
                    ingresos_por_deporte[deporte]["porcentaje"] = round(porcentaje, 2)
                else:
                    ingresos_por_deporte[deporte]["porcentaje"] = 0

            return {
                "periodo": {"desde": fecha_desde, "hasta": fecha_hasta},
                "ingresos_por_deporte": ingresos_por_deporte,
                "total_general": total_general,
            }

    def buscar_reservas_avanzada(self, filtros: Dict) -> List:
        condiciones = []
        parametros = []

        query_base = """
            SELECT r.*, c.nombre as nombre_cancha, c.tipo_deporte,
                   cl.nombre as nombre_cliente, cl.apellido as apellido_cliente
            FROM reservas r
            JOIN canchas c ON r.id_cancha = c.id_cancha
            JOIN clientes cl ON r.dni_cliente = cl.dni
            WHERE 1=1
        """

        if filtros.get("fecha_desde"):
            condiciones.append("r.fecha >= ?")
            parametros.append(filtros["fecha_desde"].isoformat())

        if filtros.get("fecha_hasta"):
            condiciones.append("r.fecha <= ?")
            parametros.append(filtros["fecha_hasta"].isoformat())

        if filtros.get("tipo_deporte"):
            condiciones.append("c.tipo_deporte = ?")
            parametros.append(filtros["tipo_deporte"])

        if filtros.get("estado"):
            condiciones.append("r.estado = ?")
            parametros.append(filtros["estado"])

        if filtros.get("nombre_cliente"):
            condiciones.append(
                "(cl.nombre LIKE ? OR cl.apellido LIKE ? OR cl.dni LIKE ?)"
            )
            parametros.extend(
                [
                    f"%{filtros['nombre_cliente']}%",
                    f"%{filtros['nombre_cliente']}%",
                    f"%{filtros['nombre_cliente']}%",
                ]
            )

        # Filtros de hora
        if filtros.get("hora_desde"):
            condiciones.append("r.hora_inicio >= ?")
            parametros.append(filtros["hora_desde"])

        if filtros.get("hora_hasta"):
            condiciones.append("r.hora_fin <= ?")
            parametros.append(filtros["hora_hasta"])

        if condiciones:
            query_base += " AND " + " AND ".join(condiciones)

        query_base += " ORDER BY r.fecha DESC, r.hora_inicio"

        with self.gestor.bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query_base, parametros)
            return cursor.fetchall()
