"""
Módulo de Reportes Modernos
Sistema de Reservas de Canchas Deportivas

Proporciona ventanas modernas para visualización de reportes con:
- Gráficos interactivos (matplotlib)
- Tablas elegantes (ttkbootstrap)
- Exportación a PDF (reportlab)
- Múltiples vistas por reporte
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from datetime import date, datetime, timedelta
import os
from typing import Dict, List, Any, Optional


# Función para configurar iconos
def configurar_icono_ventana(ventana):
    """Configura el icono de la aplicación para cualquier ventana y barra de tareas."""
    try:
        # Obtener la ruta del directorio actual del script
        directorio_actual = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ruta_icono = os.path.join(directorio_actual, "Soccer_icon-icons.com_67819.ico")
        
        # Verificar que el archivo existe
        if os.path.exists(ruta_icono):
            # Configurar icono para la ventana
            ventana.iconbitmap(ruta_icono)
            
            # Configuración específica para Windows - forzar icono en barra de tareas
            try:
                import sys
                if sys.platform.startswith('win'):
                    # Método 1: Configurar usando ctypes para Windows
                    try:
                        import ctypes
                        from ctypes import wintypes
                        
                        # Obtener handle de la ventana
                        hwnd = ventana.winfo_id()
                        
                        # Cargar el icono
                        hicon = ctypes.windll.user32.LoadImageW(
                            None, ruta_icono, 1, 0, 0, 0x00000010 | 0x00008000
                        )
                        
                        if hicon:
                            # Establecer icono pequeño y grande para la ventana
                            ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 0, hicon)  # WM_SETICON, ICON_SMALL
                            ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 1, hicon)  # WM_SETICON, ICON_BIG
                    except Exception as e:
                        print(f"Error con ctypes: {e}")
                        
                    # Método 2: Configuraciones adicionales de Tkinter
                    ventana.wm_iconbitmap(ruta_icono)
                    ventana.wm_iconname("Sistema de Reservas")
                    
            except Exception as e:
                print(f"Error en configuración específica de Windows: {e}")
                
        else:
            print(f"Advertencia: No se encontró el archivo de icono en {ruta_icono}")
    except Exception as e:
        print(f"Error al configurar el icono: {e}")

# Importaciones para gráficos y PDF
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    
    # Configurar estilo moderno para matplotlib
    plt.rcParams.update({
        'font.size': 10,
        'font.family': 'Segoe UI',
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'axes.grid': True,
        'grid.alpha': 0.3
    })
    MATPLOTLIB_DISPONIBLE = True
except ImportError:
    MATPLOTLIB_DISPONIBLE = False
    print("⚠️  Matplotlib no disponible - Gráficos deshabilitados")

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    REPORTLAB_DISPONIBLE = True
except ImportError:
    REPORTLAB_DISPONIBLE = False
    print("⚠️  ReportLab no disponible - Exportación PDF deshabilitada")

try:
    import pandas as pd
    PANDAS_DISPONIBLE = True
except ImportError:
    PANDAS_DISPONIBLE = False
    print("⚠️  Pandas no disponible - Análisis de datos limitado")


class VentanaReporteModerno:
    """Ventana moderna para mostrar reportes con gráficos y tablas elegantes."""
    
    def __init__(self, parent, titulo: str, datos: Dict[str, Any], tipo_reporte: str):
        self.parent = parent
        self.titulo = titulo
        self.datos = datos
        self.tipo_reporte = tipo_reporte
        self.ventana = None
        self.vista_actual = "tabla"  # tabla, grafico_barras, grafico_torta
        self.figura = None
        self.canvas = None
        
        self.crear_ventana()
    
    def crear_ventana(self):
        """Crea la ventana principal del reporte."""
        self.ventana = ttkb.Toplevel(self.parent)
        self.ventana.title(f"📊 {self.titulo}")
        self.ventana.geometry("1200x800")  # Tamaño mayor para evitar gráficos cortados
        self.ventana.minsize(1000, 700)  # Tamaño mínimo más grande
        
        # Configurar icono de la aplicación
        configurar_icono_ventana(self.ventana)
        
        # Configurar estilos mejorados para tablas
        self.style = ttkb.Style()
        
        # Estilos mejorados para tablas (Treeview) con mejor espaciado
        self.style.configure(
            "Custom.Treeview",
            background="white",
            foreground="#212529",
            fieldbackground="white",
            borderwidth=1,
            relief="solid",
            rowheight=35,  # Aumentar altura de filas para más espaciado
            font=("Segoe UI", 10)
        )
        
        # Header de las tablas con estilo naranja
        self.style.configure(
            "Custom.Treeview.Heading",
            background="#fd7e14",
            foreground="white",
            borderwidth=1,
            relief="solid",
            font=("Segoe UI", 11, "bold")
        )
        
        # Configurar colores alternados para filas (zebra striping) y líneas separadoras
        self.style.map(
            "Custom.Treeview",
            background=[("selected", "#fd7e14"), ("focus", "#fd7e14")],
            foreground=[("selected", "white"), ("focus", "white")]
        )
        
        # Configurar líneas separadoras entre elementos
        self.style.configure(
            "Custom.Treeview.Item",
            borderwidth=1,
            relief="solid",
            padding=(5, 3, 5, 3)  # padding: izq, arriba, der, abajo
        )
        
        # Centrar ventana en la pantalla
        self.ventana.update_idletasks()
        width = self.ventana.winfo_width()
        height = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (width // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (height // 2)
        self.ventana.geometry(f'{width}x{height}+{x}+{y}')
        
        # Configurar grid
        self.ventana.grid_rowconfigure(1, weight=1)
        self.ventana.grid_columnconfigure(0, weight=1)
        
        # Header con título y botones de vista
        self.crear_header()
        
        # Frame para contenido (tabla o gráfico)
        self.content_frame = ttkb.Frame(self.ventana, bootstyle="light")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        # Footer con botones de acción
        self.crear_footer()
        
        # Mostrar contenido inicial (tabla)
        self.mostrar_tabla()
    
    def crear_header(self):
        """Crea el header con título y botones de vista."""
        header_frame = ttkb.Frame(self.ventana, bootstyle="warning")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Título
        title_label = ttkb.Label(
            header_frame,
            text=f"📊 {self.titulo}",
            font=("Segoe UI", 18, "bold"),
            bootstyle="warning-inverse"
        )
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        # Botones de vista
        if MATPLOTLIB_DISPONIBLE:
            view_frame = ttkb.Frame(header_frame, bootstyle="warning")
            view_frame.grid(row=0, column=1, sticky="e", padx=20, pady=10)
            
            # Botón tabla
            btn_tabla = ttkb.Button(
                view_frame,
                text="📋 Tabla",
                command=self.mostrar_tabla,
                bootstyle="light" if self.vista_actual == "tabla" else "warning-outline",
                width=10
            )
            btn_tabla.grid(row=0, column=0, padx=5)
            
            # Botón gráfico de barras
            btn_barras = ttkb.Button(
                view_frame,
                text="📊 Barras",
                command=self.mostrar_grafico_barras,
                bootstyle="light" if self.vista_actual == "grafico_barras" else "warning-outline",
                width=10
            )
            btn_barras.grid(row=0, column=1, padx=5)
            
            # Botón gráfico de torta
            btn_torta = ttkb.Button(
                view_frame,
                text="🥧 Torta",
                command=self.mostrar_grafico_torta,
                bootstyle="light" if self.vista_actual == "grafico_torta" else "warning-outline",
                width=10
            )
            btn_torta.grid(row=0, column=2, padx=5)
    
    def crear_footer(self):
        """Crea el footer con botones de exportación."""
        footer_frame = ttkb.Frame(self.ventana, bootstyle="light")
        footer_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        footer_frame.grid_columnconfigure(1, weight=1)
        
        # Botones de exportación
        if REPORTLAB_DISPONIBLE:
            btn_pdf = ttkb.Button(
                footer_frame,
                text="📄 Exportar PDF Detallado",
                command=self.exportar_pdf,
                bootstyle="dark",
                width=20
            )
            btn_pdf.grid(row=0, column=0, sticky="w", padx=10)
        
        # Botón cerrar
        btn_cerrar = ttkb.Button(
            footer_frame,
            text="❌ Cerrar",
            command=self.ventana.destroy,
            bootstyle="danger",
            width=10
        )
        btn_cerrar.grid(row=0, column=2, sticky="e", padx=10)
    
    def limpiar_contenido(self):
        """Limpia el frame de contenido."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def mostrar_tabla(self):
        """Muestra los datos en formato tabla moderna."""
        self.vista_actual = "tabla"
        self.limpiar_contenido()
        
        # Crear tabla con estilo moderno
        tabla_frame = ttkb.Frame(self.content_frame, bootstyle="light")
        tabla_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        tabla_frame.grid_rowconfigure(0, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)
        
        # Preparar datos según tipo de reporte
        if self.tipo_reporte == "reservas_cliente":
            self.crear_tabla_reservas_cliente(tabla_frame)
        elif self.tipo_reporte == "reservas_cancha":
            self.crear_tabla_reservas_cancha(tabla_frame)
        elif self.tipo_reporte == "utilizacion":
            self.crear_tabla_utilizacion(tabla_frame)
        elif self.tipo_reporte == "mensuales":
            self.crear_tabla_estadisticas(tabla_frame)
    
    def crear_tabla_reservas_cliente(self, parent):
        """Crea tabla específica para reservas por cliente."""
        # Treeview con estilos mejorados y mejor espaciado
        tree = ttkb.Treeview(
            parent,
            columns=("cliente", "reservas", "ingresos", "ultima_reserva"),
            show="headings",
            style="Custom.Treeview"
        )
        
        # Headers
        tree.heading("cliente", text="👤 Cliente")
        tree.heading("reservas", text="📅 Total Reservas")
        tree.heading("ingresos", text="💰 Ingresos Generados")
        tree.heading("ultima_reserva", text="📆 Última Reserva")
        
        # Configurar columnas
        tree.column("cliente", width=200)
        tree.column("reservas", width=150, anchor="center")
        tree.column("ingresos", width=180, anchor="center")
        tree.column("ultima_reserva", width=150, anchor="center")
        
        # Scrollbars
        scrollbar_y = ttkb.Scrollbar(parent, orient="vertical", command=tree.yview)
        scrollbar_x = ttkb.Scrollbar(parent, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Grid
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        # Insertar datos (reales si existen, o de demostración)
        if "datos" in self.datos and self.datos["datos"]:
            for i, item in enumerate(self.datos["datos"]):
                # Alternar colores de filas para mejor visibilidad
                tags = ("even",) if i % 2 == 0 else ("odd",)
                tree.insert("", "end", values=item, tags=tags)
        else:
            # Datos de demostración si no hay datos reales
            datos_demo = [
                ("Juan Pérez", "12", "$15,000", "20/11/2025"),
                ("María García", "8", "$9,500", "18/11/2025"),
                ("Carlos López", "15", "$18,750", "22/11/2025"),
                ("Ana Rodríguez", "6", "$7,200", "15/11/2025")
            ]
            for i, item in enumerate(datos_demo):
                tags = ("even",) if i % 2 == 0 else ("odd",)
                tree.insert("", "end", values=item, tags=tags)
        
        # Configurar colores alternados
        tree.tag_configure("even", background="#F8F9FA")
        tree.tag_configure("odd", background="#FFFFFF")
    
    def crear_tabla_reservas_cancha(self, parent):
        """Crea tabla específica para reservas por cancha."""
        tree = ttkb.Treeview(
            parent,
            columns=("cancha", "reservas", "ingresos", "utilizacion"),
            show="headings",
            style="Custom.Treeview"
        )
        
        tree.heading("cancha", text="🏟️ Cancha")
        tree.heading("reservas", text="📅 Reservas")
        tree.heading("ingresos", text="💰 Ingresos")
        tree.heading("utilizacion", text="📊 % Utilización")
        
        tree.column("cancha", width=200)
        tree.column("reservas", width=150, anchor="center")
        tree.column("ingresos", width=150, anchor="center")
        tree.column("utilizacion", width=150, anchor="center")
        
        scrollbar = ttkb.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Datos de ejemplo
        if "datos" in self.datos and self.datos["datos"]:
            for item in self.datos["datos"]:
                tree.insert("", "end", values=item)
        else:
            tree.insert("", "end", values=("Sin datos", "0", "$0", "0%"))
    
    def crear_tabla_utilizacion(self, parent):
        """Crea tabla de canchas más utilizadas."""
        tree = ttkb.Treeview(
            parent,
            columns=("ranking", "cancha", "reservas", "ingresos"),
            show="headings",
            style="Custom.Treeview"
        )
        
        tree.heading("ranking", text="🏆 Ranking")
        tree.heading("cancha", text="🏟️ Cancha")
        tree.heading("reservas", text="📅 Reservas")
        tree.heading("ingresos", text="💰 Ingresos")
        
        tree.column("ranking", width=100, anchor="center")
        tree.column("cancha", width=250)
        tree.column("reservas", width=150, anchor="center")
        tree.column("ingresos", width=150, anchor="center")
        
        scrollbar = ttkb.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Datos de ejemplo
        if "datos" in self.datos and self.datos["datos"]:
            for i, item in enumerate(self.datos["datos"], 1):
                tree.insert("", "end", values=(f"#{i}", *item))
        else:
            tree.insert("", "end", values=("#1", "Sin datos", "0", "$0"))
    
    def crear_tabla_estadisticas(self, parent):
        """Crea tabla de estadísticas mensuales."""
        tree = ttkb.Treeview(
            parent,
            columns=("metrica", "valor", "variacion"),
            show="headings"
        )
        
        tree.heading("metrica", text="📈 Métrica")
        tree.heading("valor", text="💯 Valor")
        tree.heading("variacion", text="📊 Variación")
        
        tree.column("metrica", width=300)
        tree.column("valor", width=200, anchor="center")
        tree.column("variacion", width=150, anchor="center")
        
        scrollbar = ttkb.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Insertar estadísticas
        if "datos" in self.datos and self.datos["datos"]:
            for item in self.datos["datos"]:
                tree.insert("", "end", values=item)
        else:
            estadisticas = [
                ("Total de Reservas", "0", "0%"),
                ("Ingresos Totales", "$0", "0%"),
                ("Promedio por Reserva", "$0", "0%"),
                ("Canchas Activas", "0", "0%")
            ]
            for item in estadisticas:
                tree.insert("", "end", values=item)
    
    def mostrar_grafico_barras(self):
        """Muestra gráfico de barras con datos reales."""
        if not MATPLOTLIB_DISPONIBLE:
            messagebox.showwarning("Advertencia", "Matplotlib no está disponible")
            return
            
        self.vista_actual = "grafico_barras"
        self.limpiar_contenido()
        
        # Crear figura matplotlib con mejor configuración
        self.figura = Figure(figsize=(12, 7), dpi=80, facecolor='white', tight_layout=True)
        ax = self.figura.add_subplot(111)
        
        # Usar datos reales de self.datos
        if 'datos' not in self.datos or not self.datos['datos']:
            ax.text(0.5, 0.5, 'No hay datos para mostrar', 
                   horizontalalignment='center', verticalalignment='center', 
                   transform=ax.transAxes, fontsize=14)
            ax.set_title(f"Gráfico de Barras - {self.titulo}", fontsize=16, fontweight='bold')
        else:
            datos_tabla = self.datos['datos']
            
            if self.tipo_reporte == "reservas_cliente":
                # Columnas: [Cliente, Total Reservas, Ingresos Generados, Última Reserva]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de clientes
                valores = [int(fila[1]) for fila in datos_tabla]  # Total reservas
                ax.bar(labels, valores, color='#FF6B35', alpha=0.8)
                ax.set_title("Reservas por Cliente", fontsize=16, fontweight='bold')
                ax.set_ylabel("Número de Reservas")
                
            elif self.tipo_reporte == "reservas_cancha":
                # Columnas: [Cancha, Reservas, Ingresos, Utilización%]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de canchas
                valores = [int(fila[1]) for fila in datos_tabla]  # Número de reservas
                ax.bar(labels, valores, color='#2ECC71', alpha=0.8)
                ax.set_title("Reservas por Cancha", fontsize=16, fontweight='bold')
                ax.set_ylabel("Número de Reservas")
                
            elif self.tipo_reporte == "utilizacion":
                # Columnas: [Cancha, Reservas, Ingresos]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de canchas
                valores = [int(fila[1]) for fila in datos_tabla]  # Número de reservas
                ax.bar(labels, valores, color='#3498DB', alpha=0.8)
                ax.set_title("Canchas Más Utilizadas", fontsize=16, fontweight='bold')
                ax.set_ylabel("Número de Reservas")
                
            else:  # mensuales u otros
                # Usar las primeras dos columnas como etiquetas y valores
                if len(datos_tabla[0]) >= 2:
                    labels = [str(fila[0]) for fila in datos_tabla]
                    # Extraer valores numéricos de la segunda columna
                    valores = []
                    for fila in datos_tabla:
                        try:
                            # Si es string con $, eliminar símbolos y convertir
                            val_str = str(fila[1]).replace('$', '').replace(',', '').replace('%', '')
                            valores.append(float(val_str))
                        except:
                            valores.append(0)
                    ax.bar(labels, valores, color='#E74C3C', alpha=0.8)
                    ax.set_title(f"Análisis - {self.titulo}", fontsize=16, fontweight='bold')
            
            # Rotar etiquetas si son muy largas
            if labels and max(len(str(label)) for label in labels) > 10:
                plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Mejorar apariencia
        ax.grid(True, alpha=0.3)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Ajustar layout automáticamente
        self.figura.tight_layout()
        
        # Integrar con Tkinter con mejor configuración
        self.canvas = FigureCanvasTkAgg(self.figura, self.content_frame)
        self.canvas.draw()
        widget = self.canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Asegurar que el widget se expanda correctamente
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
    
    def mostrar_grafico_torta(self):
        """Muestra gráfico de torta con datos reales."""
        if not MATPLOTLIB_DISPONIBLE:
            messagebox.showwarning("Advertencia", "Matplotlib no está disponible")
            return
            
        self.vista_actual = "grafico_torta"
        self.limpiar_contenido()
        
        # Crear figura matplotlib con mejor tamaño
        self.figura = Figure(figsize=(9, 7), dpi=90, facecolor='white', tight_layout=True)
        ax = self.figura.add_subplot(111)
        
        # Usar datos reales de self.datos
        if 'datos' not in self.datos or not self.datos['datos']:
            ax.text(0.5, 0.5, 'No hay datos para mostrar', 
                   horizontalalignment='center', verticalalignment='center', 
                   transform=ax.transAxes, fontsize=14)
            ax.set_title(f"Gráfico de Torta - {self.titulo}", fontsize=14, fontweight='bold')
        else:
            datos_tabla = self.datos['datos']
            colors = ['#FF6B35', '#3498DB', '#2ECC71', '#E74C3C', '#9B59B6', '#F39C12', '#95A5A6', '#D35400']
            
            if self.tipo_reporte == "reservas_cliente":
                # Columnas: [Cliente, Total Reservas, Ingresos Generados, Última Reserva]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de clientes
                sizes = [int(fila[1]) for fila in datos_tabla]  # Total reservas
                titulo_grafico = "Distribución de Reservas por Cliente"
                
            elif self.tipo_reporte == "reservas_cancha":
                # Columnas: [Cancha, Reservas, Ingresos, Utilización%]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de canchas
                sizes = [int(fila[1]) for fila in datos_tabla]  # Número de reservas
                titulo_grafico = "Distribución de Reservas por Cancha"
                
            elif self.tipo_reporte == "utilizacion":
                # Columnas: [Cancha, Reservas, Ingresos]
                labels = [fila[0] for fila in datos_tabla]  # Nombres de canchas
                sizes = [int(fila[1]) for fila in datos_tabla]  # Número de reservas
                titulo_grafico = "Distribución por Utilización de Canchas"
                
            else:  # mensuales u otros
                # Usar las primeras dos columnas como etiquetas y valores
                if len(datos_tabla[0]) >= 2:
                    labels = [str(fila[0]) for fila in datos_tabla]
                    # Extraer valores numéricos de la segunda columna
                    sizes = []
                    for fila in datos_tabla:
                        try:
                            # Si es string con $, eliminar símbolos y convertir
                            val_str = str(fila[1]).replace('$', '').replace(',', '').replace('%', '')
                            sizes.append(float(val_str))
                        except:
                            sizes.append(0)
                    titulo_grafico = f"Distribución - {self.titulo}"
                else:
                    # Fallback si no hay suficientes columnas
                    labels = ["Sin datos"]
                    sizes = [1]
                    titulo_grafico = "Sin datos disponibles"
            
            # Filtrar datos con valor 0 para el gráfico de torta
            datos_filtrados = [(label, size) for label, size in zip(labels, sizes) if size > 0]
            
            if datos_filtrados:
                labels_filtrados, sizes_filtrados = zip(*datos_filtrados)
                colors_usados = colors[:len(labels_filtrados)]
                
                # Crear gráfico de torta
                wedges, texts, autotexts = ax.pie(
                    sizes_filtrados, 
                    labels=labels_filtrados, 
                    colors=colors_usados,
                    autopct='%1.1f%%',
                    startangle=90,
                    explode=[0.05] * len(sizes_filtrados)  # Separar un poco las porciones
                )
                
                # Mejorar texto
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
                    autotext.set_fontsize(10)
                    
                # Mejorar etiquetas
                for text in texts:
                    text.set_fontsize(9)
            else:
                ax.text(0.5, 0.5, 'No hay datos válidos para mostrar', 
                       horizontalalignment='center', verticalalignment='center', 
                       transform=ax.transAxes, fontsize=14)
            
            ax.set_title(titulo_grafico, fontsize=14, fontweight='bold', pad=10)
        
        # Ajustar layout con márgenes específicos
        self.figura.subplots_adjust(left=0.05, bottom=0.05, right=0.95, top=0.90)
        
        # Integrar con Tkinter con mejor configuración
        self.canvas = FigureCanvasTkAgg(self.figura, self.content_frame)
        self.canvas.draw()
        widget = self.canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Asegurar que el widget se expanda correctamente
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
    
    def exportar_pdf(self):
        """Exporta el reporte completo a PDF con tabla y gráficos."""
        if not REPORTLAB_DISPONIBLE:
            messagebox.showwarning("Advertencia", "ReportLab no está disponible para exportar PDF")
            return
        
        # Seleccionar archivo
        filename = filedialog.asksaveasfilename(
            title="Guardar Reporte PDF Completo",
            defaultextension=".pdf",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")]
        )
        
        if filename:
            try:
                # Crear documento PDF con márgenes más amplios
                from reportlab.platypus import PageBreak
                from reportlab.lib import utils
                import tempfile
                
                doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=50, bottomMargin=50)
                story = []
                
                # Estilos personalizados
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=20,
                    spaceAfter=30,
                    textColor=colors.HexColor("#fd7e14"),
                    alignment=1  # Centrado
                )
                
                subtitle_style = ParagraphStyle(
                    'CustomSubtitle',
                    parent=styles['Heading2'],
                    fontSize=14,
                    spaceAfter=15,
                    textColor=colors.HexColor("#212529")
                )
                
                # === PORTADA Y ENCABEZADO ===
                story.append(Paragraph(f"📊 {self.titulo}", title_style))
                story.append(Spacer(1, 20))
                
                # Información general
                story.append(Paragraph(f"<b>Fecha de generación:</b> {date.today().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
                story.append(Paragraph(f"<b>Tipo de reporte:</b> {self.tipo_reporte.replace('_', ' ').title()}", styles['Normal']))
                story.append(Paragraph(f"<b>Sistema:</b> Gestión de Reservas de Canchas Deportivas", styles['Normal']))
                story.append(Spacer(1, 30))
                
                # === SECCIÓN: TABLA DE DATOS ===
                story.append(Paragraph("📋 Datos Tabulados", subtitle_style))
                story.append(Spacer(1, 10))
                
                if "datos" in self.datos and self.datos["datos"]:
                    # Preparar datos para tabla según tipo
                    if self.tipo_reporte == "reservas_cliente":
                        headers = ["👤 Cliente", "📅 Reservas", "💰 Ingresos", "📆 Última Reserva"]
                    elif self.tipo_reporte == "reservas_cancha":
                        headers = ["🏟️ Cancha", "📅 Reservas", "💰 Ingresos", "📊 % Utilización"]
                    elif self.tipo_reporte == "utilizacion":
                        headers = ["🏆 Ranking", "🏟️ Cancha", "📅 Reservas", "💰 Ingresos"]
                    else:
                        headers = ["📊 Métrica", "💯 Valor", "📈 Variación"]
                    
                    tabla_datos = [headers] + list(self.datos["datos"])
                    
                    # Crear tabla PDF con estilo mejorado
                    tabla = Table(tabla_datos, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                    tabla.setStyle(TableStyle([
                        # Header
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#fd7e14")),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 15),
                        ('TOPPADDING', (0, 0), (-1, 0), 15),
                        
                        # Datos - filas alternadas
                        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('TOPPADDING', (0, 1), (-1, -1), 8),
                        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                        
                        # Bordes
                        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#dee2e6")),
                        ('LINEBELOW', (0, 0), (-1, 0), 2, colors.HexColor("#fd7e14"))
                    ]))
                    
                    story.append(tabla)
                    story.append(Spacer(1, 30))
                else:
                    story.append(Paragraph("⚠️ No hay datos disponibles para este reporte.", styles['Normal']))
                    story.append(Spacer(1, 20))
                
                # === NUEVA PÁGINA PARA GRÁFICOS ===
                story.append(PageBreak())
                
                # === SECCIÓN: ANÁLISIS VISUAL ===
                story.append(Paragraph("📊 Análisis Visual de Datos", subtitle_style))
                story.append(Spacer(1, 10))
                
                # Información sobre gráficos disponibles en la interfaz
                story.append(Paragraph("Los gráficos interactivos están disponibles en la interfaz del sistema:", styles['Normal']))
                story.append(Spacer(1, 5))
                story.append(Paragraph("• 📊 Gráfico de Barras - Para análisis comparativo", styles['Normal']))
                story.append(Paragraph("• 🥧 Gráfico de Torta - Para visualizar distribuciones", styles['Normal']))
                story.append(Spacer(1, 10))
                
                # Resumen estadístico en texto
                if "datos" in self.datos and self.datos["datos"]:
                    story.append(Paragraph("📈 Resumen Estadístico:", subtitle_style))
                    story.append(Spacer(1, 10))
                    
                    total_registros = len(self.datos["datos"])
                    story.append(Paragraph(f"• Total de registros analizados: {total_registros}", styles['Normal']))
                    
                    if self.tipo_reporte in ["reservas_cliente", "reservas_cancha", "utilizacion"]:
                        # Calcular estadísticas básicas
                        valores = [int(fila[1]) if self.tipo_reporte == "reservas_cliente" 
                                  else int(fila[1]) if self.tipo_reporte == "reservas_cancha"
                                  else int(fila[2]) for fila in self.datos["datos"]]
                        
                        if valores:
                            promedio = sum(valores) / len(valores)
                            maximo = max(valores)
                            minimo = min(valores)
                            total = sum(valores)
                            
                            story.append(Paragraph(f"• Promedio: {promedio:.1f}", styles['Normal']))
                            story.append(Paragraph(f"• Máximo: {maximo}", styles['Normal']))
                            story.append(Paragraph(f"• Mínimo: {minimo}", styles['Normal']))
                            story.append(Paragraph(f"• Total: {total}", styles['Normal']))
                            
                            # Top 3
                            if total_registros >= 3:
                                story.append(Spacer(1, 10))
                                story.append(Paragraph("🏆 Top 3 Destacados:", styles['Normal']))
                                for i, fila in enumerate(self.datos["datos"][:3]):
                                    nombre = fila[0] if self.tipo_reporte == "reservas_cliente" else fila[0] if self.tipo_reporte == "reservas_cancha" else fila[1]
                                    valor = fila[1] if self.tipo_reporte == "reservas_cliente" else fila[1] if self.tipo_reporte == "reservas_cancha" else fila[2]
                                    story.append(Paragraph(f"{i+1}. {nombre}: {valor}", styles['Normal']))
                
                # === PIE DE PÁGINA ===
                story.append(Spacer(1, 50))
                story.append(Paragraph("📋 Reporte generado por Sistema de Reservas de Canchas Deportivas", styles['Italic']))
                story.append(Paragraph(f"🕒 {datetime.now().strftime('%d/%m/%Y a las %H:%M')}", styles['Italic']))
                
                # Generar PDF
                doc.build(story)
                messagebox.showinfo("✅ Exportación Exitosa", 
                                  f"Reporte completo exportado exitosamente:\n{filename}\n\n📋 Incluye: Tabla de datos detallada\n📈 Análisis estadístico completo\n💡 Los gráficos interactivos están disponibles en la interfaz")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar PDF completo:\\n{str(e)}")


def abrir_reporte_moderno(parent, tipo_reporte: str, datos: Dict[str, Any], titulo: str):
    """Función helper para abrir reportes modernos."""
    ventana = VentanaReporteModerno(parent, titulo, datos, tipo_reporte)
    return ventana