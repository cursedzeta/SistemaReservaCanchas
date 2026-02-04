import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import customtkinter as ctk
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from datetime import date, time, datetime, timedelta
from typing import Optional
import re
import os
from PIL import Image, ImageTk, ImageDraw
from gestor_reservas import GestorReservas
from reportes import GeneradorReportes
from modelos import Cliente, Cancha, Reserva
from formularios import FormularioCliente, FormularioCancha, FormularioTorneo, GestorEquipos
from interfaz import VentanaReserva
from reportes_modernos import abrir_reporte_moderno

# Importaciones para gráficos
try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use("TkAgg")  # Backend para integración con Tkinter
    MATPLOTLIB_DISPONIBLE = True
except ImportError:
    MATPLOTLIB_DISPONIBLE = False

# Importaciones para Mercado Pago
try:
    from mercadopago_handler import MercadoPagoHandler
    import sys
    import os
    import importlib.util
    
    # Importar config_mp usando la ruta absoluta
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config', 'config_mp.py')
    spec = importlib.util.spec_from_file_location("config_mp", config_path)
    config_mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_mp)
    
    MP_ACCESS_TOKEN = config_mp.MP_ACCESS_TOKEN
    MP_ENABLED = config_mp.MP_ENABLED
    MP_DISPONIBLE = True
except (ImportError, AttributeError, FileNotFoundError) as e:
    MP_DISPONIBLE = False
    MP_ENABLED = False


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
                    
                    # Método 2: Configurar AppUserModelID para Windows 7+
                    try:
                        import ctypes
                        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SistemaReservas.Canchas.App.1.0")
                    except Exception as e:
                        print(f"Error con AppUserModelID: {e}")
                        
                # Método 3: Configuraciones adicionales de Tkinter
                ventana.wm_iconbitmap(ruta_icono)
                ventana.wm_iconname("Sistema de Reservas")
                
            except Exception as e:
                print(f"Error en configuración específica de Windows: {e}")
                
        else:
            print(f"Advertencia: No se encontró el archivo de icono en {ruta_icono}")
    except Exception as e:
        print(f"Error al configurar el icono: {e}")


# Funciones de validación
def validar_email(email: str) -> bool:
    """Valida que el email tenga formato correcto (usuario@dominio.com)"""
    patron = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(patron, email) is not None


def validar_telefono(telefono: str) -> bool:
    """Valida que el teléfono tenga 10 dígitos (puede tener espacios)"""
    # Eliminar espacios para contar solo dígitos
    solo_digitos = telefono.replace(" ", "").replace("-", "")
    return solo_digitos.isdigit() and len(solo_digitos) == 10


def validar_dni(dni: str) -> bool:
    """Valida que el DNI tenga entre 7 y 8 dígitos"""
    return dni.isdigit() and 7 <= len(dni) <= 8


class VentanaPrincipal:
    """Ventana principal de la aplicación con diseño moderno.

    Utiliza CustomTkinter y ttkbootstrap para crear una interfaz
    moderna con gradientes, colores vibrantes y efectos visuales.
    """

    def __init__(self):
        # Configurar identificador de aplicación para Windows antes de crear la ventana
        self._configurar_app_windows()
        
        self.gestor = GestorReservas()
        self.reportes = GeneradorReportes()

        # Configurar el tema moderno con colores claros
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Crear ventana principal con ttkbootstrap - tema claro
        self.root = ttkb.Window(themename="flatly")  # Tema claro y moderno
        
        # Configurar estilos personalizados naranja/blanco
        self.configurar_estilos_naranja()
        self.root.title("Sistema de Reservas de Canchas Deportivas")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Configurar icono de la aplicación
        configurar_icono_ventana(self.root)
        
        # Configuración adicional para Windows - garantizar icono en barra de tareas
        try:
            # Configurar el nombre de la aplicación para Windows
            self.root.tk.call('wm', 'iconname', self.root._w, 'Sistema de Reservas')
            # Asegurar que la ventana aparezca en la barra de tareas
            self.root.wm_attributes('-toolwindow', False)
        except:
            pass
        
        # Configurar colores personalizados
        self.configurar_colores_personalizados()
        
        # Configurar el grid para que se expanda
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Configurar estilos personalizados simples
        self.style = ttkb.Style()
        
        # Estilo para frames con fondo negro elegante
        self.style.configure(
            "DarkBg.TFrame",
            background="#212529",
            relief="flat"
        )
        
        # Estilo personalizado para botones naranjas con hover blanco
        self.style.configure(
            "CustomWarning.TButton",
            background="#fd7e14",  # Naranja por defecto
            foreground="white",
            bordercolor="#fd7e14",
            focuscolor="none",
            relief="flat",
            borderwidth=1
        )
        
        # Configurar el hover (cuando pasa el mouse por encima)
        self.style.map(
            "CustomWarning.TButton",
            background=[("active", "white"), ("pressed", "#e8f4f8")],  # Blanco al hover
            foreground=[("active", "#fd7e14"), ("pressed", "#fd7e14")],  # Texto naranja al hover
            bordercolor=[("active", "#fd7e14"), ("pressed", "#fd7e14")]
        )
        
        # Estilo para labels con fondo negro
        self.style.configure(
            "DarkBg.TLabel",
            background="#212529",
            foreground="white"
        )
        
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
        
        self.crear_interfaz_moderna()

    def configurar_estilos_naranja(self):
        """Configura estilos naranja personalizados para la aplicación."""
        # Por ahora no configuramos estilos personalizados complejos
        # ya que ttkbootstrap tiene limitaciones para estilos custom
        # En su lugar usaremos los estilos predefinidos de ttkbootstrap
        pass

    def configurar_colores_personalizados(self):
        """Configura la paleta de colores personalizada naranja/blanco/negro"""
        # Usamos los temas predefinidos de ttkbootstrap
        # No necesitamos configurar estilos custom complejos
        
        # Configurar el fondo de la ventana principal como claro
        self.root.configure(bg="#F8F9FA")  # Gris muy claro

    def crear_interfaz_moderna(self):
        """Crea la interfaz principal con diseño moderno y gradientes."""
        
        # Frame principal con fondo claro
        main_frame = ttkb.Frame(self.root, bootstyle="light")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        # Header moderno con gradiente
        self.crear_header_moderno(main_frame)
        
        # Notebook con pestañas modernas
        self.crear_notebook_moderno(main_frame)

    def crear_header_moderno(self, parent):
        """Crea un header moderno con gradiente y efectos visuales."""
        header_frame = ttkb.Frame(parent, bootstyle="warning")  # Usar estilo warning para naranja
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Ícono y título con gradiente
        title_frame = ttkb.Frame(header_frame, bootstyle="warning")
        title_frame.grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        # Título principal con efectos
        title_label = ttkb.Label(
            title_frame,
            text="⚽ Sistema de Reservas de Canchas",
            font=("Segoe UI", 24, "bold"),
            bootstyle="warning-inverse"  # Texto blanco sobre fondo naranja
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        # Subtítulo moderno
        subtitle_label = ttkb.Label(
            title_frame,
            text="Gestión Profesional de Instalaciones Deportivas",
            font=("Segoe UI", 12),
            bootstyle="warning-inverse"
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Panel de información rápida
        info_frame = ttkb.Frame(header_frame, bootstyle="warning")
        info_frame.grid(row=0, column=1, sticky="e", padx=20, pady=10)
        
        # Estadísticas rápidas
        self.crear_stats_rapidas(info_frame)

    def crear_stats_rapidas(self, parent):
        """Crea un panel de estadísticas rápidas moderno con esquema naranja."""
        stats_frame = ttkb.Frame(parent, bootstyle="light")
        stats_frame.pack(fill="both", expand=True)
        
        # Total clientes
        clientes_count = len(self.gestor.obtener_todos_clientes())
        client_card = self.crear_stat_card(stats_frame, "👥", str(clientes_count), "Clientes")
        client_card.grid(row=0, column=0, padx=5)
        
        # Total canchas
        canchas_count = len(self.gestor.obtener_todas_canchas())
        cancha_card = self.crear_stat_card(stats_frame, "🏟️", str(canchas_count), "Canchas")
        cancha_card.grid(row=0, column=1, padx=5)
        
        # Reservas hoy
        reservas_hoy = len([r for r in self.gestor.obtener_todas_reservas() if r.fecha == date.today()])
        reserva_card = self.crear_stat_card(stats_frame, "📅", str(reservas_hoy), "Hoy")
        reserva_card.grid(row=0, column=2, padx=5)

    def crear_stat_card(self, parent, icono, valor, texto):
        """Crea una tarjeta de estadística más compacta."""
        # Frame principal con diseño mejorado
        card = ttkb.Frame(parent, bootstyle="light")
        
        # Contenido principal
        main_frame = ttkb.Frame(card, bootstyle="warning")
        main_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Layout horizontal para hacer más chato
        content_frame = ttkb.Frame(main_frame, bootstyle="warning")
        content_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        # Ícono a la izquierda (más pequeño)
        icon_label = ttkb.Label(
            content_frame, 
            text=icono, 
            font=("Segoe UI", 18),  # Reducido de 24
            bootstyle="warning-inverse"
        )
        icon_label.pack(side="left", padx=(0, 8))
        
        # Datos a la derecha
        data_frame = ttkb.Frame(content_frame, bootstyle="warning")
        data_frame.pack(side="left", fill="both", expand=True)
        
        # Valor principal (más pequeño)
        value_label = ttkb.Label(
            data_frame, 
            text=valor, 
            font=("Segoe UI", 18, "bold"),  # Reducido de 26
            bootstyle="warning-inverse"
        )
        value_label.pack(anchor="w")
        
        # Texto descriptivo (más pequeño)
        text_label = ttkb.Label(
            data_frame, 
            text=texto, 
            font=("Segoe UI", 10, "bold"),  # Reducido de 12
            bootstyle="warning-inverse"
        )
        text_label.pack(anchor="w")
        
        return card

    def crear_notebook_moderno(self, parent):
        """Crea el notebook con pestañas modernas."""
        style = ttkb.Style()
        
        # Configurar estilo personalizado para las pestañas
        style.configure(
            "Modern.TNotebook.Tab",
            padding=[20, 12],
            font=("Segoe UI", 11, "bold")
        )
        
        self.notebook = ttkb.Notebook(parent, bootstyle="dark")
        self.notebook.grid(row=1, column=0, sticky="nsew")
        
        # Crear las pestañas con diseño moderno
        self.crear_tab_clientes_moderno()
        self.crear_tab_canchas_moderno()
        self.crear_tab_reservas_moderno()
        self.crear_tab_torneos_moderno()
        self.crear_tab_reportes_moderno()

    def crear_tab_clientes_moderno(self):
        """Crea la pestaña de Clientes con diseño moderno y efectos visuales."""
        tab_clientes = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_clientes, text="👤  Clientes")
        
        # Grid configuration
        tab_clientes.grid_rowconfigure(1, weight=1)
        tab_clientes.grid_columnconfigure(0, weight=1)

        # Header con gradiente
        header_frame = self.crear_header_seccion(tab_clientes, "Gestión de Clientes", "")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        # Contenedor principal con cards
        content_frame = ttkb.Frame(tab_clientes, bootstyle="light")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Panel de acciones con botones modernos
        action_card = self.crear_action_card(content_frame, [
            ("➕ Nuevo Cliente", self.nuevo_cliente, "success"),
            ("✏️ Editar", self.editar_cliente_seleccionado, "primary"),
            ("🗑️ Eliminar", self.eliminar_cliente_seleccionado, "danger"),
            ("🔄 Actualizar", self.actualizar_lista_clientes, "info")
        ])
        action_card.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        # Tabla moderna con efectos
        tabla_card = self.crear_tabla_moderna(
            content_frame,
            "Lista de Clientes Registrados",
            ("dni", "nombre", "apellido", "telefono", "email"),
            ("DNI", "Nombre", "Apellido", "Teléfono", "Email"),
            (100, 150, 150, 120, 200)
        )
        tabla_card.grid(row=1, column=0, sticky="nsew")
        
        self.tree_clientes = tabla_card.tree
        self.actualizar_lista_clientes()

    def crear_tab_canchas_moderno(self):
        """Crea la pestaña de Canchas con diseño moderno."""
        tab_canchas = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_canchas, text="🏀  Canchas")
        
        tab_canchas.grid_rowconfigure(1, weight=1)
        tab_canchas.grid_columnconfigure(0, weight=1)

        # Header
        header_frame = self.crear_header_seccion(tab_canchas, "Gestión de Canchas", "")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        # Contenido principal
        content_frame = ttkb.Frame(tab_canchas, bootstyle="light")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Panel de acciones
        action_card = self.crear_action_card(content_frame, [
            ("➕ Nueva Cancha", self.nueva_cancha, "success"),
            ("✏️ Editar", self.editar_cancha_seleccionada, "primary"),
            ("🗑️ Eliminar", self.eliminar_cancha_seleccionada, "danger"),
            ("🔄 Actualizar", self.actualizar_lista_canchas, "info")
        ])
        action_card.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        # Tabla de canchas
        tabla_card = self.crear_tabla_moderna(
            content_frame,
            "Instalaciones Deportivas Disponibles",
            ("id", "nombre", "deporte", "precio", "iluminacion"),
            ("ID", "Nombre", "Deporte", "Precio/Hora", "Iluminación"),
            (60, 200, 120, 120, 100)
        )
        tabla_card.grid(row=1, column=0, sticky="nsew")
        
        self.tree_canchas = tabla_card.tree
        self.actualizar_lista_canchas()

    def crear_tab_reservas_moderno(self):
        """Crea la pestaña de Reservas con diseño moderno."""
        tab_reservas = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_reservas, text="📅  Reservas")
        
        tab_reservas.grid_rowconfigure(1, weight=1)
        tab_reservas.grid_columnconfigure(0, weight=1)

        # Header
        header_frame = self.crear_header_seccion(tab_reservas, "Gestión de Reservas", "")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        # Contenido principal
        content_frame = ttkb.Frame(tab_reservas, bootstyle="light")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Panel de acciones
        action_card = self.crear_action_card(content_frame, [
            ("➕ Nueva Reserva", self.nueva_reserva, "success"),
            ("✏️ Editar", self.editar_reserva_seleccionada, "primary"),
            ("🗑️ Eliminar", self.eliminar_reserva_seleccionada, "danger"),
            ("🔄 Actualizar", self.actualizar_lista_reservas, "info")
        ])
        action_card.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        # Tabla de reservas
        tabla_card = self.crear_tabla_moderna(
            content_frame,
            "Reservas Registradas en el Sistema",
            ("id", "cliente", "cancha", "fecha", "hora", "precio", "estado", "estado_pago"),
            ("ID", "Cliente", "Cancha", "Fecha", "Horario", "Precio Total", "Estado", "Pago"),
            (50, 150, 150, 100, 120, 100, 100, 100)
        )
        tabla_card.grid(row=1, column=0, sticky="nsew")
        
        self.tree_reservas = tabla_card.tree
        self.actualizar_lista_reservas()

    def crear_tab_torneos_moderno(self):
        """Crea la pestaña de Torneos con diseño moderno."""
        tab_torneos = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_torneos, text="🏆  Torneos")
        
        tab_torneos.grid_rowconfigure(1, weight=1)
        tab_torneos.grid_columnconfigure(0, weight=1)

        # Header
        header_frame = self.crear_header_seccion(tab_torneos, "Gestión de Torneos", "")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        # Contenido principal
        content_frame = ttkb.Frame(tab_torneos, bootstyle="light")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Panel de acciones
        action_card = self.crear_action_card(content_frame, [
            ("➕ Nuevo Torneo", self.nuevo_torneo, "success"),
            ("✏️ Editar", self.editar_torneo_seleccionado, "primary"),
            ("👥 Equipos", self.gestionar_equipos_torneo, "warning"),
            ("🗑️ Eliminar", self.eliminar_torneo_seleccionado, "danger"),
            ("🔄 Actualizar", self.actualizar_lista_torneos, "info")
        ])
        action_card.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        # Tabla de torneos
        tabla_card = self.crear_tabla_moderna(
            content_frame,
            "Torneos y Competencias Activas",
            ("id", "nombre", "deporte", "fecha_inicio", "equipos", "estado"),
            ("ID", "Nombre", "Deporte", "Fecha Inicio", "N° Equipos", "Estado"),
            (50, 180, 100, 120, 100, 120)
        )
        tabla_card.grid(row=1, column=0, sticky="nsew")
        
        self.tree_torneos = tabla_card.tree
        self.actualizar_lista_torneos()

    def crear_tab_reportes_moderno(self):
        """Crea la pestaña de Reportes con diseño moderno."""
        tab_reportes = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_reportes, text="📊  Reportes")
        
        tab_reportes.grid_rowconfigure(1, weight=1)
        tab_reportes.grid_columnconfigure(0, weight=1)

        # Header
        header_frame = self.crear_header_seccion(tab_reportes, "Reportes y Analytics", "")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        # Contenido principal con cards de reportes
        content_frame = ttkb.Frame(tab_reportes, bootstyle="light")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Grid de reportes modernos
        reports_grid = ttkb.Frame(content_frame, bootstyle="light")
        reports_grid.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        reports_grid.grid_columnconfigure((0, 1), weight=1)

        # Cards de reportes
        self.crear_report_card(reports_grid, "📋", "Reservas por Cliente", 
                             "Analiza el historial de reservas por cliente", 
                             self.reporte_cliente, 0, 0)
        
        self.crear_report_card(reports_grid, "🏟️", "Reservas por Cancha", 
                             "Utilización de canchas e ingresos generados", 
                             self.reporte_cancha, 0, 1)
        
        self.crear_report_card(reports_grid, "⭐", "Canchas Más Utilizadas", 
                             "Ranking de popularidad de instalaciones", 
                             self.reporte_utilizacion, 1, 0)
        
        self.crear_report_card(reports_grid, "📈", "Estadísticas Mensuales", 
                             "Tendencias y análisis de rendimiento", 
                             self.reporte_mensual, 1, 1)

    def crear_report_card(self, parent, icono, titulo, descripcion, comando, row, col):
        """Crea una tarjeta de reporte moderna con estilo negro/naranja y bordes limpios."""
        # Frame principal con fondo negro y padding elegante
        card = ttkb.Frame(
            parent, 
            padding=15,
            style="DarkBg.TFrame"
        )
        card.grid(row=row, column=col, sticky="ew", padx=15, pady=15)
        card.grid_columnconfigure(1, weight=1)
        
        # Contenedor con efecto de elevación
        content_frame = ttkb.Frame(card, style="DarkBg.TFrame", padding=10)
        content_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        content_frame.grid_columnconfigure(1, weight=1)
        
        # Ícono con fondo destacado
        icon_frame = ttkb.Frame(content_frame, style="DarkBg.TFrame", width=80, height=80)
        icon_frame.grid(row=0, column=0, rowspan=2, padx=(0, 20), pady=10, sticky="ns")
        icon_frame.grid_propagate(False)
        
        icon_label = ttkb.Label(
            icon_frame, 
            text=icono, 
            font=("Segoe UI", 36, "bold"), 
            foreground="white",
            background="#212529",
            anchor="center"
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Título con tipografía limpia
        title_label = ttkb.Label(
            content_frame, 
            text=titulo, 
            font=("Segoe UI", 16, "bold"), 
            foreground="white",
            background="#212529",
            anchor="w"
        )
        title_label.grid(row=0, column=1, sticky="ew", pady=(15, 5))
        
        # Botón con estilo naranja elegante
        btn = ttkb.Button(
            content_frame, 
            text="▶ Generar Reporte", 
            command=comando, 
            style="CustomWarning.TButton",
            width=18,
            padding=(10, 8)
        )
        btn.grid(row=1, column=1, sticky="w", pady=(5, 15))

    def crear_header_seccion(self, parent, titulo, subtitulo):
        """Crea un header moderno para cada sección."""
        header = ttkb.Frame(parent, bootstyle="primary")
        header.grid_columnconfigure(0, weight=1)
        
        # Gradiente visual (simulado con frame)
        gradient_frame = ttkb.Frame(header, bootstyle="primary", height=4)
        gradient_frame.grid(row=0, column=0, sticky="ew")
        
        content = ttkb.Frame(header, bootstyle="primary")
        content.grid(row=1, column=0, sticky="ew", padx=20, pady=15)
        content.grid_columnconfigure(0, weight=1)
        
        # Título principal
        title_label = ttkb.Label(
            content,
            text=titulo,
            font=("Segoe UI", 20, "bold"),
            bootstyle="primary-inverse"
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        # Subtítulo solo si no está vacío
        if subtitulo:
            subtitle_label = ttkb.Label(
                content,
                text=subtitulo,
                font=("Segoe UI", 11),
                bootstyle="light"
            )
            subtitle_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        return header

    def crear_action_card(self, parent, botones):
        """Crea una tarjeta con botones de acción modernos."""
        card = ttkb.Frame(parent, bootstyle="light")
        
        button_frame = ttkb.Frame(card, bootstyle="light")
        button_frame.pack(fill="x", padx=10, pady=8)
        
        for i, (texto, comando, estilo) in enumerate(botones):
            btn = ttkb.Button(
                button_frame,
                text=texto,
                command=comando,
                bootstyle="dark",  # Botones negros en todas las secciones
                width=15
            )
            btn.grid(row=0, column=i, padx=8)
            
        return card

    def crear_tabla_moderna(self, parent, titulo, columnas, headers, widths):
        """Crea una tabla moderna con efectos visuales."""
        card = ttkb.Frame(parent, bootstyle="light")
        card.grid_rowconfigure(2, weight=1)
        card.grid_columnconfigure(0, weight=1)
        
        # Header de la tabla
        header_frame = ttkb.Frame(card, bootstyle="secondary")
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)
        
        title_label = ttkb.Label(
            header_frame,
            text=titulo,
            font=("Segoe UI", 14, "bold"),
            bootstyle="secondary-inverse"
        )
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=12)
        
        # Contenedor de la tabla
        table_frame = ttkb.Frame(card, bootstyle="light")
        table_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Tabla con estilos mejorados y espaciado elegante
        tree = ttkb.Treeview(
            table_frame,
            columns=columnas,
            show="headings",
            style="Custom.Treeview"
        )
        
        # Configurar columnas
        for i, (col, header, width) in enumerate(zip(columnas, headers, widths)):
            tree.heading(col, text=header)
            tree.column(col, width=width, minwidth=50)
        
        # Scrollbar simple sin resaltados
        scrollbar = ttkb.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Guardar referencia al tree
        card.tree = tree
        return card

    # === MÉTODOS DE ACTUALIZACIÓN DE DATOS ===
    
    def actualizar_lista_clientes(self):
        """Actualiza la lista de clientes en el Treeview"""
        # Limpiar tabla
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)

        # Configurar colores alternados para las filas
        self.tree_clientes.tag_configure("even", background="#f8f9fa")
        self.tree_clientes.tag_configure("odd", background="white")

        # Obtener y mostrar clientes
        clientes = self.gestor.obtener_todos_clientes()
        for i, cliente in enumerate(clientes):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree_clientes.insert(
                "",
                "end",
                values=(
                    cliente.dni,
                    cliente.nombre,
                    cliente.apellido,
                    cliente.telefono,
                    cliente.email,
                ),
                tags=(tag,)
            )

    def actualizar_lista_canchas(self):
        """Actualiza la lista de canchas en el Treeview"""
        # Limpiar tabla
        for item in self.tree_canchas.get_children():
            self.tree_canchas.delete(item)

        # Obtener y mostrar canchas
        canchas = self.gestor.obtener_todas_canchas()
        for cancha in canchas:
            iluminacion = "Sí" if cancha.tiene_iluminacion else "No"
            self.tree_canchas.insert(
                "",
                "end",
                values=(
                    cancha.id_cancha,
                    cancha.nombre,
                    cancha.tipo_deporte,
                    f"${cancha.precio_hora:,.0f}",
                    iluminacion,
                ),
            )

    def actualizar_lista_reservas(self):
        """Actualiza la lista de reservas en el Treeview"""
        # Limpiar tabla
        for item in self.tree_reservas.get_children():
            self.tree_reservas.delete(item)

        # Configurar colores alternados para las filas
        self.tree_reservas.tag_configure("even", background="#f8f9fa")
        self.tree_reservas.tag_configure("odd", background="white")

        # Obtener y mostrar reservas
        reservas = self.gestor.obtener_todas_reservas()
        for i, reserva in enumerate(reservas):
            tag = "even" if i % 2 == 0 else "odd"
            # Obtener nombre del cliente
            cliente = self.gestor.obtener_cliente(reserva.dni_cliente)
            nombre_cliente = f"{cliente.nombre} {cliente.apellido}" if cliente else "Cliente no encontrado"
            
            # Obtener nombre de la cancha
            cancha = self.gestor.obtener_cancha(reserva.id_cancha)
            nombre_cancha = cancha.nombre if cancha else "Cancha no encontrada"
            
            horario = f"{reserva.hora_inicio.strftime('%H:%M')} - {reserva.hora_fin.strftime('%H:%M')}"
            
            self.tree_reservas.insert(
                "",
                "end",
                values=(
                    reserva.id_reserva,
                    nombre_cliente,
                    nombre_cancha,
                    reserva.fecha.strftime('%d/%m/%Y'),
                    horario,
                    f"${reserva.precio_total:,.0f}",
                    reserva.estado,
                    getattr(reserva, 'estado_pago', 'Pendiente'),
                ),
                tags=(tag,)
            )

    def actualizar_lista_torneos(self):
        """Actualiza la lista de torneos en el Treeview"""
        # Limpiar tabla
        for item in self.tree_torneos.get_children():
            self.tree_torneos.delete(item)

        # Obtener y mostrar torneos
        torneos = self.gestor.obtener_todos_torneos()
        for torneo in torneos:
            # Obtener cantidad de equipos
            equipos_count = len(self.gestor.obtener_equipos_torneo(torneo.id_torneo))
            
            self.tree_torneos.insert(
                "",
                "end",
                values=(
                    torneo.id_torneo,
                    torneo.nombre,
                    torneo.tipo_deporte,
                    torneo.fecha_inicio.strftime('%d/%m/%Y'),
                    equipos_count,
                    torneo.estado,
                ),
            )

    # === MÉTODOS CRUD FUNCIONALES ===
    
    def nuevo_cliente(self):
        """Abre el formulario para crear un nuevo cliente"""
        FormularioCliente(self.root, self.gestor, callback=self.actualizar_lista_clientes)
    
    def editar_cliente_seleccionado(self):
        """Edita el cliente seleccionado"""
        seleccion = self.tree_clientes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un cliente para editar")
            return
            
        item = self.tree_clientes.item(seleccion[0])
        dni = item['values'][0]
        cliente = self.gestor.obtener_cliente(dni)
        
        if cliente:
            FormularioCliente(self.root, self.gestor, cliente, self.actualizar_lista_clientes)
        else:
            messagebox.showerror("Error", "No se pudo encontrar el cliente")
    
    def eliminar_cliente_seleccionado(self):
        """Elimina el cliente seleccionado"""
        seleccion = self.tree_clientes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un cliente para eliminar")
            return
            
        item = self.tree_clientes.item(seleccion[0])
        dni = item['values'][0]
        nombre_completo = f"{item['values'][1]} {item['values'][2]}"
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar al cliente '{nombre_completo}'?"):
            if self.gestor.eliminar_cliente(dni):
                messagebox.showinfo("Éxito", "Cliente eliminado correctamente")
                self.actualizar_lista_clientes()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el cliente")
    
    def nueva_cancha(self):
        """Abre el formulario para crear una nueva cancha"""
        FormularioCancha(self.root, self.gestor, callback=self.actualizar_lista_canchas)
    
    def editar_cancha_seleccionada(self):
        """Edita la cancha seleccionada"""
        seleccion = self.tree_canchas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar una cancha para editar")
            return
            
        item = self.tree_canchas.item(seleccion[0])
        id_cancha = item['values'][0]
        cancha = self.gestor.obtener_cancha(id_cancha)
        
        if cancha:
            FormularioCancha(self.root, self.gestor, cancha, self.actualizar_lista_canchas)
        else:
            messagebox.showerror("Error", "No se pudo encontrar la cancha")
    
    def eliminar_cancha_seleccionada(self):
        """Elimina la cancha seleccionada"""
        seleccion = self.tree_canchas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar una cancha para eliminar")
            return
            
        item = self.tree_canchas.item(seleccion[0])
        id_cancha = item['values'][0]
        nombre_cancha = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar la cancha '{nombre_cancha}'?"):
            if self.gestor.eliminar_cancha(id_cancha):
                messagebox.showinfo("Éxito", "Cancha eliminada correctamente")
                self.actualizar_lista_canchas()
            else:
                messagebox.showerror("Error", "No se pudo eliminar la cancha")
    
    def nueva_reserva(self):
        """Abre el formulario para crear una nueva reserva"""
        from interfaz import VentanaReserva  # Importar la clase original
        VentanaReserva(self.root, self.gestor, callback=self.actualizar_lista_reservas)
    
    def editar_reserva_seleccionada(self):
        """Edita la reserva seleccionada"""
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar una reserva para editar")
            return
            
        item = self.tree_reservas.item(seleccion[0])
        id_reserva = item['values'][0]
        
        # Obtener la reserva completa
        reserva = self.gestor.obtener_reserva_por_id(id_reserva)
        if not reserva:
            messagebox.showerror("Error", "No se pudo obtener la información de la reserva")
            return
        
        if reserva.estado == 'Cancelada':
            messagebox.showwarning("Advertencia", "No se puede editar una reserva cancelada")
            return
        
        # Abrir formulario de edición
        self.abrir_formulario_edicion_reserva(reserva)
    
    def eliminar_reserva_seleccionada(self):
        """Elimina la reserva seleccionada"""
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar una reserva para eliminar")
            return
            
        item = self.tree_reservas.item(seleccion[0])
        id_reserva = item['values'][0]
        
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar la reserva?"):
            if self.gestor.cancelar_reserva(id_reserva):
                messagebox.showinfo("Éxito", "Reserva cancelada correctamente")
                self.actualizar_lista_reservas()
            else:
                messagebox.showerror("Error", "No se pudo cancelar la reserva")
    
    def nuevo_torneo(self):
        """Abre el formulario para crear un nuevo torneo"""
        FormularioTorneo(self.root, self.gestor, callback=self.actualizar_lista_torneos)
    
    def editar_torneo_seleccionado(self):
        """Edita el torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un torneo para editar")
            return
            
        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item['values'][0]
        
        # Buscar el torneo
        torneos = self.gestor.obtener_todos_torneos()
        torneo = next((t for t in torneos if t.id_torneo == id_torneo), None)
        
        if torneo:
            FormularioTorneo(self.root, self.gestor, torneo, self.actualizar_lista_torneos)
        else:
            messagebox.showerror("Error", "No se pudo encontrar el torneo")
    
    def eliminar_torneo_seleccionado(self):
        """Elimina el torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un torneo para eliminar")
            return
            
        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item['values'][0]
        nombre_torneo = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el torneo '{nombre_torneo}'?"):
            if self.gestor.eliminar_torneo(id_torneo):
                messagebox.showinfo("Éxito", "Torneo eliminado correctamente")
                self.actualizar_lista_torneos()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el torneo")
    
    def gestionar_equipos_torneo(self):
        """Gestiona los equipos del torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un torneo para gestionar equipos")
            return
            
        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item['values'][0]
        
        # Buscar el torneo
        torneos = self.gestor.obtener_todos_torneos()
        torneo = next((t for t in torneos if t.id_torneo == id_torneo), None)
        
        if torneo:
            GestorEquipos(self.root, self.gestor, torneo)
        else:
            messagebox.showerror("Error", "No se pudo encontrar el torneo")
    
    def reporte_cliente(self):
        """Genera reporte de reservas por cliente"""
        try:
            datos = self.reportes.generar_reporte_reservas_cliente()
            if "error" in datos:
                messagebox.showerror("Error", f"Error al generar reporte: {datos['error']}")
            elif not datos["datos"]:
                messagebox.showinfo("Información", datos.get("mensaje", "No hay datos disponibles"))
            else:
                abrir_reporte_moderno(self.root, "reservas_cliente", datos, "Reservas por Cliente")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
    
    def reporte_cancha(self):
        """Genera reporte de reservas por cancha"""
        try:
            datos = self.reportes.generar_reporte_reservas_cancha()
            if "error" in datos:
                messagebox.showerror("Error", f"Error al generar reporte: {datos['error']}")
            elif not datos["datos"]:
                messagebox.showinfo("Información", datos.get("mensaje", "No hay datos disponibles"))
            else:
                abrir_reporte_moderno(self.root, "reservas_cancha", datos, "Reservas por Cancha")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
    
    def reporte_utilizacion(self):
        """Genera reporte de canchas más utilizadas"""
        try:
            datos = self.reportes.generar_reporte_canchas_mas_utilizadas()
            if "error" in datos:
                messagebox.showerror("Error", f"Error al generar reporte: {datos['error']}")
            elif not datos["datos"]:
                messagebox.showinfo("Información", datos.get("mensaje", "No hay datos disponibles"))
            else:
                abrir_reporte_moderno(self.root, "utilizacion", datos, "Canchas Más Utilizadas")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
    
    def reporte_mensual(self):
        """Genera reporte de estadísticas mensuales"""
        try:
            datos = self.reportes.generar_estadisticas_mensuales()
            if "error" in datos:
                messagebox.showerror("Error", f"Error al generar reporte: {datos['error']}")
            elif not datos["datos"]:
                messagebox.showinfo("Información", "No hay datos disponibles para este mes")
            else:
                titulo = f"Estadísticas Mensuales - {datos.get('periodo', 'Noviembre 2025')}"
                abrir_reporte_moderno(self.root, "mensuales", datos, titulo)
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar estadísticas: {str(e)}")

    def _configurar_app_windows(self):
        """Configuración específica para Windows para mejorar integración con barra de tareas"""
        try:
            import sys
            if sys.platform.startswith('win'):
                import ctypes
                
                # Configurar AppUserModelID para Windows 7+
                # Esto ayuda a que Windows identifique la aplicación correctamente
                try:
                    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                        "SistemaReservasCanchas.App.1.0"
                    )
                except Exception as e:
                    print(f"Error configurando AppUserModelID: {e}")
                
                # Configurar DPI awareness para mejor visualización
                try:
                    ctypes.windll.shcore.SetProcessDpiAwareness(1)
                except Exception as e:
                    print(f"Error configurando DPI awareness: {e}")
                    
        except Exception as e:
            print(f"Error en configuración de Windows: {e}")

    def abrir_formulario_edicion_reserva(self, reserva):
        """Abre un formulario para editar una reserva existente"""
        # Crear ventana de edición
        ventana_edicion = tk.Toplevel(self.root)
        ventana_edicion.title("Editar Reserva")
        ventana_edicion.geometry("700x600")
        ventana_edicion.transient(self.root)
        ventana_edicion.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(ventana_edicion)
        
        # Crear frame principal
        frame_principal = ttk.Frame(ventana_edicion, padding="20")
        frame_principal.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = ttk.Label(frame_principal, text="Modificar Reserva", 
                          style="Heading.TLabel", font=("Arial", 16, "bold"))
        titulo.pack(pady=(0, 20))
        
        # Información de la cancha (solo lectura)
        cancha = self.gestor.obtener_cancha(reserva.id_cancha)
        ttk.Label(frame_principal, text=f"Cancha: {cancha.nombre}", 
                 font=("Arial", 10, "bold")).pack(pady=5, anchor="w")
        
        cliente = self.gestor.obtener_cliente(reserva.dni_cliente)
        ttk.Label(frame_principal, text=f"Cliente: {cliente.nombre} {cliente.apellido}", 
                 font=("Arial", 10, "bold")).pack(pady=5, anchor="w")
        
        # Frame para la fecha
        frame_fecha = ttk.Frame(frame_principal)
        frame_fecha.pack(fill=tk.X, pady=10)
        
        ttk.Label(frame_fecha, text="Nueva Fecha:").pack(side=tk.LEFT)
        fecha_var = tk.StringVar(value=reserva.fecha.strftime("%Y-%m-%d"))
        entry_fecha = ttk.Entry(frame_fecha, textvariable=fecha_var, width=15)
        entry_fecha.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(frame_fecha, text="(YYYY-MM-DD)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))
        
        # Frame para horarios
        frame_horarios = ttk.LabelFrame(frame_principal, text="Horarios", padding="10")
        frame_horarios.pack(fill=tk.X, pady=10)
        
        # Hora inicio
        frame_inicio = ttk.Frame(frame_horarios)
        frame_inicio.pack(fill=tk.X, pady=5)
        ttk.Label(frame_inicio, text="Hora inicio:").pack(side=tk.LEFT)
        
        hora_inicio_var = tk.StringVar(value=str(reserva.hora_inicio.hour).zfill(2))
        min_inicio_var = tk.StringVar(value=str(reserva.hora_inicio.minute).zfill(2))
        
        ttk.Spinbox(frame_inicio, from_=8, to=23, textvariable=hora_inicio_var, 
                   width=3, format="%02.0f").pack(side=tk.LEFT, padx=(10, 2))
        ttk.Label(frame_inicio, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(frame_inicio, values=("00", "30"), textvariable=min_inicio_var, 
                   width=3).pack(side=tk.LEFT, padx=(2, 0))
        
        # Hora fin
        frame_fin = ttk.Frame(frame_horarios)
        frame_fin.pack(fill=tk.X, pady=5)
        ttk.Label(frame_fin, text="Hora fin:").pack(side=tk.LEFT, padx=(18, 0))
        
        hora_fin_var = tk.StringVar(value=str(reserva.hora_fin.hour).zfill(2))
        min_fin_var = tk.StringVar(value=str(reserva.hora_fin.minute).zfill(2))
        
        ttk.Spinbox(frame_fin, from_=9, to=24, textvariable=hora_fin_var, 
                   width=3, format="%02.0f").pack(side=tk.LEFT, padx=(10, 2))
        ttk.Label(frame_fin, text=":").pack(side=tk.LEFT)
        ttk.Spinbox(frame_fin, values=("00", "30"), textvariable=min_fin_var, 
                   width=3).pack(side=tk.LEFT, padx=(2, 0))
        
        # Precio
        frame_precio = ttk.Frame(frame_principal)
        frame_precio.pack(fill=tk.X, pady=10)
        
        ttk.Label(frame_precio, text="Precio Total: $").pack(side=tk.LEFT)
        precio_var = tk.StringVar(value=str(int(reserva.precio_total)))
        entry_precio = ttk.Entry(frame_precio, textvariable=precio_var, width=10)
        entry_precio.pack(side=tk.LEFT, padx=(5, 0))
        
        def calcular_precio():
            """Calcula el precio automáticamente"""
            try:
                horas = int(hora_fin_var.get()) - int(hora_inicio_var.get())
                if int(min_fin_var.get()) > int(min_inicio_var.get()):
                    horas += 0.5
                elif int(min_fin_var.get()) < int(min_inicio_var.get()):
                    horas -= 0.5
                precio_total = horas * cancha.precio_hora
                precio_var.set(str(int(precio_total)))
            except:
                pass
        
        ttk.Button(frame_precio, text="Calcular", command=calcular_precio).pack(side=tk.LEFT, padx=(10, 0))
        
        # Frame para información de pago
        estado_pago_actual = getattr(reserva, 'estado_pago', 'Pendiente')
        frame_pago = ttk.LabelFrame(frame_principal, text="Información de Pago", padding="10")
        frame_pago.pack(fill=tk.X, pady=10)
        
        # Estado de pago actual
        ttk.Label(frame_pago, text=f"Estado actual: {estado_pago_actual}", 
                 font=("Arial", 10, "bold"),
                 foreground="red" if estado_pago_actual == "Pendiente" else "green").pack(pady=5, anchor="w")
        
        # Método de pago
        frame_metodo = ttk.Frame(frame_pago)
        frame_metodo.pack(fill=tk.X, pady=5)
        ttk.Label(frame_metodo, text="Método de pago:").pack(side=tk.LEFT)
        metodo_pago_var = tk.StringVar(value=reserva.metodo_pago)
        metodo_combo = ttk.Combobox(frame_metodo, textvariable=metodo_pago_var,
                                   values=["Efectivo", "Tarjeta Crédito", "Tarjeta Débito", "Transferencia", "MercadoPago"],
                                   state="readonly", width=15)
        metodo_combo.pack(side=tk.LEFT, padx=(10, 0))
        
        # Botones de pago (solo si está pendiente)
        if estado_pago_actual == "Pendiente":
            frame_botones_pago = ttk.Frame(frame_pago)
            frame_botones_pago.pack(fill=tk.X, pady=(10, 0))
            
            def procesar_pago_efectivo():
                """Procesa pago en efectivo o transferencia"""
                try:
                    metodo = metodo_pago_var.get()
                    if metodo in ["Efectivo", "Transferencia"]:
                        respuesta = messagebox.askyesno("Confirmar Pago", 
                                                      f"¿Confirmar que se recibió el pago de ${reserva.precio_total:,.0f} en {metodo}?")
                        if respuesta:
                            if self.gestor.actualizar_estado_pago(reserva.id_reserva, "Pagado", metodo):
                                messagebox.showinfo("Éxito", "Pago confirmado correctamente")
                                ventana_edicion.destroy()
                                self.actualizar_lista_reservas()
                            else:
                                messagebox.showerror("Error", "No se pudo confirmar el pago")
                    else:
                        messagebox.showwarning("Advertencia", "Use 'Pagar con MercadoPago' para pagos con tarjeta")
                except Exception as e:
                    messagebox.showerror("Error", f"Error al procesar pago: {str(e)}")
            
            def pagar_con_mercadopago():
                """Genera link de MercadoPago y muestra código QR"""
                try:
                    # Verificar que MercadoPago esté disponible
                    if not MP_DISPONIBLE or not MP_ENABLED:
                        messagebox.showerror("Error", "MercadoPago no está configurado.\\nVerifique el archivo config_mp.py")
                        return
                    
                    # Obtener datos de la reserva para el pago
                    cancha = self.gestor.obtener_cancha(reserva.id_cancha)
                    cliente = self.gestor.obtener_cliente(reserva.dni_cliente)
                    
                    # Preparar datos para MercadoPago
                    reserva_data = {
                        "titulo": f"Reserva Cancha {cancha.nombre}",
                        "descripcion": f"Reserva para {cliente.nombre} {cliente.apellido} - {reserva.fecha.strftime('%d/%m/%Y')} {reserva.hora_inicio.strftime('%H:%M')}",
                        "precio": float(reserva.precio_total),
                        "cantidad": 1,
                        "id_reserva": reserva.id_reserva
                    }
                    
                    # Crear handler de MercadoPago
                    mp_handler = MercadoPagoHandler(MP_ACCESS_TOKEN)
                    
                    # Crear preferencia de pago
                    resultado = mp_handler.crear_preferencia_pago(reserva_data)
                    
                    if resultado["success"]:
                        # Actualizar método de pago a MercadoPago
                        self.gestor.actualizar_estado_pago(reserva.id_reserva, "Pendiente", "MercadoPago")
                        
                        # Mostrar ventana con código QR
                        self.mostrar_qr_pago(resultado["init_point"], reserva, mp_handler)
                        
                        # Cerrar ventana de edición
                        ventana_edicion.destroy()
                        self.actualizar_lista_reservas()
                        
                    else:
                        messagebox.showerror("Error MercadoPago", 
                                           f"No se pudo crear el link de pago:\\n{resultado['error']}")
                        
                except Exception as e:
                    messagebox.showerror("Error", f"Error al procesar con MercadoPago: {str(e)}")
            
            def verificar_pago_mercadopago():
                """Permite verificar manualmente el estado del pago"""
                try:
                    respuesta = messagebox.askyesno("Verificar Pago", 
                                                  "¿El pago fue completado exitosamente en MercadoPago?")
                    if respuesta:
                        if self.gestor.actualizar_estado_pago(reserva.id_reserva, "Pagado", "MercadoPago"):
                            messagebox.showinfo("Éxito", "Pago confirmado correctamente")
                            ventana_edicion.destroy()
                            self.actualizar_lista_reservas()
                        else:
                            messagebox.showerror("Error", "No se pudo confirmar el pago")
                except Exception as e:
                    messagebox.showerror("Error", f"Error al verificar pago: {str(e)}")
            
            # Botones de pago
            ttk.Button(frame_botones_pago, text="💰 Confirmar Pago Manual", 
                      command=procesar_pago_efectivo,
                      style="info.TButton", width=20).pack(side=tk.LEFT, padx=(0, 5))
            
            if MP_DISPONIBLE and MP_ENABLED:
                ttk.Button(frame_botones_pago, text="💳 Pagar con MercadoPago", 
                          command=pagar_con_mercadopago,
                          style="success.TButton", width=20).pack(side=tk.LEFT, padx=5)
                
                if reserva.metodo_pago == "MercadoPago":
                    ttk.Button(frame_botones_pago, text="✅ Verificar Pago", 
                              command=verificar_pago_mercadopago,
                              style="warning.TButton", width=15).pack(side=tk.LEFT, padx=(5, 0))
        
        # Frame para botones
        frame_botones = ttk.Frame(frame_principal)
        frame_botones.pack(fill=tk.X, pady=(20, 0))
        
        def guardar_cambios():
            try:
                # Validar fecha
                nueva_fecha = datetime.strptime(fecha_var.get(), "%Y-%m-%d").date()
                if nueva_fecha < date.today():
                    messagebox.showerror("Error", "La fecha no puede ser anterior a hoy")
                    return
                
                # Validar horarios
                nueva_hora_inicio = time(int(hora_inicio_var.get()), int(min_inicio_var.get()))
                nueva_hora_fin = time(int(hora_fin_var.get()), int(min_fin_var.get()))
                
                if nueva_hora_inicio >= nueva_hora_fin:
                    messagebox.showerror("Error", "La hora de inicio debe ser anterior a la hora de fin")
                    return
                
                # Validar precio
                nuevo_precio = float(precio_var.get())
                if nuevo_precio <= 0:
                    messagebox.showerror("Error", "El precio debe ser mayor a 0")
                    return
                
                # Modificar la reserva
                if self.gestor.modificar_reserva(reserva.id_reserva, nueva_fecha, nueva_hora_inicio, nueva_hora_fin, nuevo_precio):
                    messagebox.showinfo("Éxito", "Reserva modificada correctamente")
                    self.actualizar_lista_reservas()
                    ventana_edicion.destroy()
                else:
                    messagebox.showerror("Error", "No se pudo modificar la reserva. Verifique la disponibilidad.")
                    
            except ValueError as e:
                messagebox.showerror("Error", f"Error en los datos ingresados: {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"Error inesperado: {str(e)}")
        
        def cancelar():
            ventana_edicion.destroy()
        
        ttk.Button(frame_botones, text="Guardar Cambios", command=guardar_cambios,
                  style="success.TButton").pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(frame_botones, text="Cancelar", command=cancelar).pack(side=tk.RIGHT)

    def ejecutar(self):
        """Ejecuta la aplicación"""
        # Mostrar la ventana primero
        self.root.deiconify()
        
        # Asegurar que el icono se configure correctamente después de mostrar la ventana
        self.root.after(100, self._configurar_icono_final)
        
        self.root.mainloop()

    def mostrar_qr_pago(self, url_pago, reserva, mp_handler):
        """Muestra una ventana con el código QR para el pago"""
        # Crear ventana del QR
        ventana_qr = tk.Toplevel(self.root)
        ventana_qr.title("💳 Código QR - Pago MercadoPago")
        ventana_qr.geometry("500x700")
        ventana_qr.transient(self.root)
        ventana_qr.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(ventana_qr)
        
        # Frame principal
        frame_principal = ttk.Frame(ventana_qr, padding="20")
        frame_principal.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = ttk.Label(frame_principal, text="💳 Pago con MercadoPago", 
                          font=("Arial", 18, "bold"), foreground="#009ee3")
        titulo.pack(pady=(0, 10))
        
        # Información de la reserva
        info_frame = ttk.LabelFrame(frame_principal, text="Información del Pago", padding="15")
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        cancha = self.gestor.obtener_cancha(reserva.id_cancha)
        cliente = self.gestor.obtener_cliente(reserva.dni_cliente)
        
        ttk.Label(info_frame, text=f"Cliente: {cliente.nombre} {cliente.apellido}", 
                 font=("Arial", 10, "bold")).pack(anchor="w", pady=2)
        ttk.Label(info_frame, text=f"Cancha: {cancha.nombre}", 
                 font=("Arial", 10, "bold")).pack(anchor="w", pady=2)
        ttk.Label(info_frame, text=f"Fecha: {reserva.fecha.strftime('%d/%m/%Y')}", 
                 font=("Arial", 10, "bold")).pack(anchor="w", pady=2)
        ttk.Label(info_frame, text=f"Horario: {reserva.hora_inicio.strftime('%H:%M')} - {reserva.hora_fin.strftime('%H:%M')}", 
                 font=("Arial", 10, "bold")).pack(anchor="w", pady=2)
        ttk.Label(info_frame, text=f"Total: ${reserva.precio_total:,.0f}", 
                 font=("Arial", 12, "bold"), foreground="#28a745").pack(anchor="w", pady=5)
        
        # Instrucciones
        instrucciones = ttk.Label(frame_principal, 
                                text="📱 Escanea el código QR con tu celular para pagar:",
                                font=("Arial", 12, "bold"), foreground="#007bff")
        instrucciones.pack(pady=(0, 15))
        
        # Frame para el QR
        qr_frame = ttk.Frame(frame_principal)
        qr_frame.pack(pady=10)
        
        try:
            # Generar y mostrar QR
            qr_image = mp_handler.generar_qr_para_tkinter(url_pago, (350, 350))
            if qr_image:
                qr_label = ttk.Label(qr_frame, image=qr_image)
                qr_label.image = qr_image  # Mantener referencia
                qr_label.pack()
            else:
                ttk.Label(qr_frame, text="❌ Error al generar código QR", 
                         foreground="red").pack()
        except Exception as e:
            ttk.Label(qr_frame, text=f"❌ Error al mostrar QR: {str(e)}", 
                     foreground="red").pack()
        
        # Instrucciones adicionales
        instrucciones2 = ttk.Label(frame_principal, 
                                 text="1️⃣ Abre la app de tu banco o billetera digital\\n2️⃣ Busca la opción 'Escanear QR'\\n3️⃣ Apunta la cámara al código QR\\n4️⃣ Confirma el pago en tu celular",
                                 font=("Arial", 10), justify=tk.CENTER)
        instrucciones2.pack(pady=15)
        
        # Botones
        frame_botones = ttk.Frame(frame_principal)
        frame_botones.pack(fill=tk.X, pady=(20, 0))
        
        def verificar_pago():
            """Verifica si el pago fue completado"""
            respuesta = messagebox.askyesno("Verificar Pago", 
                                          "¿El cliente completó el pago exitosamente?")
            if respuesta:
                if self.gestor.actualizar_estado_pago(reserva.id_reserva, "Pagado", "MercadoPago"):
                    messagebox.showinfo("✅ Pago Confirmado", "El pago ha sido registrado correctamente")
                    ventana_qr.destroy()
                    self.actualizar_lista_reservas()
                else:
                    messagebox.showerror("Error", "No se pudo confirmar el pago")
        
        def abrir_en_navegador():
            """Opción alternativa para abrir en navegador"""
            import webbrowser
            webbrowser.open(url_pago)
            messagebox.showinfo("Navegador", "Se abrió el link de pago en el navegador")
        
        def cerrar_ventana():
            """Cierra la ventana del QR"""
            ventana_qr.destroy()
        
        ttk.Button(frame_botones, text="✅ Verificar Pago", command=verificar_pago,
                  style="success.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(frame_botones, text="🌐 Abrir en Navegador", command=abrir_en_navegador,
                  style="info.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(frame_botones, text="❌ Cerrar", command=cerrar_ventana,
                  style="secondary.TButton").pack(side=tk.RIGHT)
    
    def _configurar_icono_final(self):
        """Configuración final del icono para asegurar que aparezca en la barra de tareas"""
        try:
            # Re-configurar el icono después de que la ventana esté completamente visible
            configurar_icono_ventana(self.root)
            
            # Forzar actualización de la barra de tareas en Windows
            self.root.update_idletasks()
            self.root.lift()  # Traer la ventana al frente
            self.root.attributes('-topmost', True)
            self.root.after(10, lambda: self.root.attributes('-topmost', False))
        except Exception as e:
            print(f"Error en configuración final del icono: {e}")


if __name__ == "__main__":
    app = VentanaPrincipal()
    app.ejecutar()