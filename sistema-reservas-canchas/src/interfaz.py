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
    from config_mp import MP_ACCESS_TOKEN, MP_ENABLED

    MP_DISPONIBLE = True
except ImportError:
    MP_DISPONIBLE = False
    MP_ENABLED = False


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
        self.gestor = GestorReservas()
        self.reportes = GeneradorReportes()

        # Configurar el tema moderno
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Crear ventana principal con ttkbootstrap
        self.root = ttkb.Window(themename="superhero")  # Tema moderno con gradientes
        self.root.title("⚽ Sistema de Reservas de Canchas Deportivas")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Configurar el grid para que se expanda
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.crear_interfaz_moderna()

    def crear_interfaz_moderna(self):
        """Crea la interfaz principal con diseño moderno y gradientes."""
        
        # Frame principal con gradiente
        main_frame = ttkb.Frame(self.root, bootstyle="dark")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        # Header moderno con gradiente
        self.crear_header_moderno(main_frame)
        
        # Notebook con pestañas modernas
        self.crear_notebook_moderno(main_frame)

    def crear_header_moderno(self, parent):
        """Crea un header moderno con gradiente y efectos visuales."""
        header_frame = ttkb.Frame(parent, bootstyle="primary")
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Ícono y título con gradiente
        title_frame = ttkb.Frame(header_frame, bootstyle="primary")
        title_frame.grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        # Título principal con efectos
        title_label = ttkb.Label(
            title_frame,
            text="⚽ Sistema de Reservas de Canchas",
            font=("Segoe UI", 28, "bold"),
            bootstyle="primary-inverse"
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        # Subtítulo moderno
        subtitle_label = ttkb.Label(
            title_frame,
            text="Gestión Profesional de Instalaciones Deportivas",
            font=("Segoe UI", 12),
            bootstyle="light"
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Panel de información rápida
        info_frame = ttkb.Frame(header_frame, bootstyle="secondary")
        info_frame.grid(row=0, column=1, sticky="e", padx=20, pady=10)
        
        # Estadísticas rápidas
        self.crear_stats_rapidas(info_frame)

    def crear_stats_rapidas(self, parent):
        """Crea un panel de estadísticas rápidas moderno."""
        stats_frame = ttkb.Frame(parent, bootstyle="secondary")
        stats_frame.pack(fill="both", expand=True)
        
        # Total clientes
        clientes_count = len(self.gestor.obtener_todos_clientes())
        client_card = self.crear_stat_card(stats_frame, "👥", str(clientes_count), "Clientes", "success")
        client_card.grid(row=0, column=0, padx=5)
        
        # Total canchas
        canchas_count = len(self.gestor.obtener_todas_canchas())
        cancha_card = self.crear_stat_card(stats_frame, "🏟️", str(canchas_count), "Canchas", "info")
        cancha_card.grid(row=0, column=1, padx=5)
        
        # Reservas hoy
        reservas_hoy = len([r for r in self.gestor.obtener_todas_reservas() if r.fecha == date.today()])
        reserva_card = self.crear_stat_card(stats_frame, "📅", str(reservas_hoy), "Hoy", "warning")
        reserva_card.grid(row=0, column=2, padx=5)

    def crear_stat_card(self, parent, icono, valor, texto, estilo):
        """Crea una tarjeta de estadística moderna."""
        card = ttkb.Frame(parent, bootstyle=f"{estilo}")
        card.configure(relief="flat", borderwidth=2)
        
        # Ícono
        icon_label = ttkb.Label(
            card, 
            text=icono, 
            font=("Segoe UI", 20),
            bootstyle=f"{estilo}-inverse"
        )
        icon_label.grid(row=0, column=0, padx=10, pady=5, rowspan=2)
        
        # Valor
        value_label = ttkb.Label(
            card, 
            text=valor, 
            font=("Segoe UI", 18, "bold"),
            bootstyle=f"{estilo}-inverse"
        )
        value_label.grid(row=0, column=1, sticky="w", padx=(0, 10), pady=(5, 0))
        
        # Texto
        text_label = ttkb.Label(
            card, 
            text=texto, 
            font=("Segoe UI", 10),
            bootstyle=f"{estilo}-inverse"
        )
        text_label.grid(row=1, column=1, sticky="w", padx=(0, 10), pady=(0, 5))
        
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
        header_frame = self.crear_header_seccion(tab_clientes, "Gestión de Clientes", "Administra la base de datos de clientes")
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
        
        # Subtítulo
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
        card = ttkb.Frame(parent, bootstyle="light", relief="flat", borderwidth=2)
        
        button_frame = ttkb.Frame(card, bootstyle="light")
        button_frame.pack(fill="x", padx=20, pady=15)
        
        for i, (texto, comando, estilo) in enumerate(botones):
            btn = ttkb.Button(
                button_frame,
                text=texto,
                command=comando,
                bootstyle=f"{estilo}-outline",
                width=15
            )
            btn.grid(row=0, column=i, padx=8)
            
        return card

    def crear_tabla_moderna(self, parent, titulo, columnas, headers, widths):
        """Crea una tabla moderna con efectos visuales."""
        card = ttkb.Frame(parent, bootstyle="light", relief="flat", borderwidth=2)
        card.grid_rowconfigure(2, weight=1)
        card.grid_columnconfigure(0, weight=1)
        
        # Header de la tabla
        header_frame = ttkb.Frame(card, bootstyle="secondary")
        header_frame.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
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
        
        # Tabla con scrollbar
        tree = ttkb.Treeview(
            table_frame,
            columns=columnas,
            show="headings",
            bootstyle="primary"
        )
        
        # Configurar columnas
        for i, (col, header, width) in enumerate(zip(columnas, headers, widths)):
            tree.heading(col, text=header)
            tree.column(col, width=width, minwidth=50)
        
        # Scrollbar moderna
        scrollbar = ttkb.Scrollbar(table_frame, orient="vertical", command=tree.yview, bootstyle="primary-round")
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Guardar referencia al tree
        card.tree = tree
        return card

        ttk.Button(
            btn_frame, text="➕ Nuevo Cliente", command=self.nuevo_cliente, width=20
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            btn_frame,
            text="🔄 Actualizar",
            command=self.actualizar_lista_clientes,
            width=15,
        ).pack(side=tk.LEFT, padx=5)

        # Card para la lista de clientes
        lista_frame = ttk.Frame(
            tab_clientes,
            style="Card.TFrame",
            padding=(15, 15),
        )
        lista_frame.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=(0, 10)
        )
        lista_frame.grid_rowconfigure(1, weight=1)
        lista_frame.grid_columnconfigure(0, weight=1)

        # Título de la sección
        ttk.Label(lista_frame, text="Lista de Clientes", style="Subtitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(0, 10)
        )

        # Crear Treeview con scrollbar
        scrollbar = ttk.Scrollbar(lista_frame)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S), padx=(0, 5), pady=(0, 5))

        self.tree_clientes = ttk.Treeview(
            lista_frame,
            columns=("dni", "nombre", "apellido", "telefono", "email"),
            show="headings",
            yscrollcommand=scrollbar.set,
        )
        scrollbar.config(command=self.tree_clientes.yview)

        # Configurar columnas
        self.tree_clientes.heading("dni", text="DNI")
        self.tree_clientes.heading("nombre", text="Nombre")
        self.tree_clientes.heading("apellido", text="Apellido")
        self.tree_clientes.heading("telefono", text="Teléfono")
        self.tree_clientes.heading("email", text="Email")

        self.tree_clientes.column("dni", width=100)
        self.tree_clientes.column("nombre", width=150)
        self.tree_clientes.column("apellido", width=150)
        self.tree_clientes.column("telefono", width=120)
        self.tree_clientes.column("email", width=200)

        self.tree_clientes.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5)
        )

        # Card para acciones
        accion_frame = ttk.Frame(
            tab_clientes,
            style="Card.TFrame",
            padding=(15, 10),
        )
        accion_frame.grid(
            row=2, column=0, sticky=(tk.W, tk.E), padx=10, pady=(0, 10)
        )

        inner_accion = ttk.Frame(accion_frame, style="TFrame")
        inner_accion.pack(fill=tk.X)

        ttk.Button(
            inner_accion,
            text="✏️ Editar",
            command=self.editar_cliente_seleccionado,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_accion,
            text="🗑️ Eliminar",
            command=self.eliminar_cliente_seleccionado,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        # Cargar datos iniciales
        self.actualizar_lista_clientes()

    def crear_tab_canchas_moderno(self):
        """Crea la pestaña de Canchas con diseño moderno."""
        tab_canchas = ttkb.Frame(self.notebook, bootstyle="light")
        self.notebook.add(tab_canchas, text="🏀  Canchas")
        
        tab_canchas.grid_rowconfigure(1, weight=1)
        tab_canchas.grid_columnconfigure(0, weight=1)

        # Header
        header_frame = self.crear_header_seccion(tab_canchas, "Gestión de Canchas", "Administra las instalaciones deportivas")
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

    def crear_tab_reservas(self):
        """Crea la pestaña de Reservas con lista y CRUD"""
        tab_reservas = ttk.Frame(self.notebook)
        self.notebook.add(tab_reservas, text="📅 Reservas")
        tab_reservas.configure(style="TFrame")

        tab_reservas.grid_rowconfigure(1, weight=1)
        tab_reservas.grid_columnconfigure(0, weight=1)

        # Card de botones superiores
        btn_frame = ttk.Frame(
            tab_reservas,
            style="Card.TFrame",
            padding=(15, 10),
        )
        btn_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)

        inner_btn_frame = ttk.Frame(btn_frame, style="TFrame")
        inner_btn_frame.pack(fill=tk.X)

        ttk.Button(
            inner_btn_frame,
            text="➕ Nueva Reserva",
            command=self.nueva_reserva,
            style="Accent.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_btn_frame,
            text="🔄 Actualizar",
            command=self.actualizar_lista_reservas,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        # Card tabla
        tabla_frame = ttk.Frame(
            tab_reservas,
            style="Card.TFrame",
            padding=(15, 15),
        )
        tabla_frame.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=(0, 10)
        )
        tabla_frame.grid_rowconfigure(1, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(tabla_frame, text="Lista de Reservas", style="Subtitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(0, 10)
        )

        scrollbar = ttk.Scrollbar(tabla_frame)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S), padx=(0, 5), pady=(0, 5))

        self.tree_reservas = ttk.Treeview(
            tabla_frame,
            columns=("id", "cliente", "cancha", "fecha", "horario", "precio", "estado"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=15,
        )
        scrollbar.config(command=self.tree_reservas.yview)

        self.tree_reservas.heading("id", text="ID")
        self.tree_reservas.heading("cliente", text="Cliente")
        self.tree_reservas.heading("cancha", text="Cancha")
        self.tree_reservas.heading("fecha", text="Fecha")
        self.tree_reservas.heading("horario", text="Horario")
        self.tree_reservas.heading("precio", text="Precio")
        self.tree_reservas.heading("estado", text="Estado")

        self.tree_reservas.column("id", width=50)
        self.tree_reservas.column("cliente", width=150)
        self.tree_reservas.column("cancha", width=150)
        self.tree_reservas.column("fecha", width=100)
        self.tree_reservas.column("horario", width=120)
        self.tree_reservas.column("precio", width=100)
        self.tree_reservas.column("estado", width=100)

        self.tree_reservas.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5)
        )

        # Card de acciones
        accion_frame = ttk.Frame(
            tab_reservas,
            style="Card.TFrame",
            padding=(15, 10),
        )
        accion_frame.grid(
            row=2, column=0, sticky=(tk.W, tk.E), padx=10, pady=(0, 10)
        )

        inner_accion = ttk.Frame(accion_frame, style="TFrame")
        inner_accion.pack(fill=tk.X)

        ttk.Button(
            inner_accion,
            text="✏️ Editar",
            command=self.editar_reserva_seleccionada,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_accion,
            text="❌ Cancelar",
            command=self.cancelar_reserva_seleccionada,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_accion,
            text="🗑️ Eliminar",
            command=self.eliminar_reserva_seleccionada,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        self.actualizar_lista_reservas()

    def crear_tab_torneos(self):
        """Crea la pestaña de Torneos con lista y CRUD"""
        tab_torneos = ttk.Frame(self.notebook)
        self.notebook.add(tab_torneos, text="🏆 Torneos")
        tab_torneos.configure(style="TFrame")

        tab_torneos.grid_rowconfigure(1, weight=1)
        tab_torneos.grid_columnconfigure(0, weight=1)

        # Card de botones
        btn_frame = ttk.Frame(
            tab_torneos,
            style="Card.TFrame",
            padding=(15, 10),
        )
        btn_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)

        inner_btn_frame = ttk.Frame(btn_frame, style="TFrame")
        inner_btn_frame.pack(fill=tk.X)

        ttk.Button(
            inner_btn_frame,
            text="➕ Nuevo Torneo",
            command=self.nuevo_torneo,
            style="Accent.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_btn_frame,
            text="🔄 Actualizar",
            command=self.actualizar_lista_torneos,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        # Card tabla
        tabla_frame = ttk.Frame(
            tab_torneos,
            style="Card.TFrame",
            padding=(15, 15),
        )
        tabla_frame.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=(0, 10)
        )
        tabla_frame.grid_rowconfigure(1, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)

        ttk.Label(tabla_frame, text="Lista de Torneos", style="Subtitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(0, 10)
        )

        scrollbar = ttk.Scrollbar(tabla_frame)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S), padx=(0, 5), pady=(0, 5))

        self.tree_torneos = ttk.Treeview(
            tabla_frame,
            columns=("id", "nombre", "deporte", "fecha_inicio", "equipos", "estado"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=15,
        )
        scrollbar.config(command=self.tree_torneos.yview)

        self.tree_torneos.heading("id", text="ID")
        self.tree_torneos.heading("nombre", text="Nombre")
        self.tree_torneos.heading("deporte", text="Deporte")
        self.tree_torneos.heading("fecha_inicio", text="Fecha Inicio")
        self.tree_torneos.heading("equipos", text="N° Equipos")
        self.tree_torneos.heading("estado", text="Estado")

        self.tree_torneos.column("id", width=50)
        self.tree_torneos.column("nombre", width=200)
        self.tree_torneos.column("deporte", width=120)
        self.tree_torneos.column("fecha_inicio", width=100)
        self.tree_torneos.column("equipos", width=100)
        self.tree_torneos.column("estado", width=120)

        self.tree_torneos.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5)
        )

        # Card de acciones
        accion_frame = ttk.Frame(
            tab_torneos,
            style="Card.TFrame",
            padding=(15, 10),
        )
        accion_frame.grid(
            row=2, column=0, sticky=(tk.W, tk.E), padx=10, pady=(0, 10)
        )

        inner_accion = ttk.Frame(accion_frame, style="TFrame")
        inner_accion.pack(fill=tk.X)

        ttk.Button(
            inner_accion,
            text="✏️ Editar",
            command=self.editar_torneo_seleccionado,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_accion,
            text="👥 Equipos",
            command=self.gestionar_equipos_torneo,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            inner_accion,
            text="🗑️ Eliminar",
            command=self.eliminar_torneo_seleccionado,
            style="Primary.TButton",
        ).pack(side=tk.LEFT, padx=5)

        self.actualizar_lista_torneos()

    def crear_tab_reportes(self):
        """Crea la pestaña de Reportes"""
        tab_reportes = ttk.Frame(self.notebook)
        self.notebook.add(tab_reportes, text="📊 Reportes")
        tab_reportes.configure(style="TFrame")

        tab_reportes.grid_rowconfigure(1, weight=1)
        tab_reportes.grid_columnconfigure(0, weight=1)

        # Card header
        header_frame = ttk.Frame(
            tab_reportes,
            style="Card.TFrame",
            padding=(20, 15),
        )
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)

        ttk.Label(
            header_frame, text="Reportes y Estadísticas", style="Subtitle.TLabel"
        ).pack(anchor=tk.W)

        # Card botones
        btn_card = ttk.Frame(
            tab_reportes,
            style="Card.TFrame",
            padding=(20, 20),
        )
        btn_card.grid(
            row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=(0, 10)
        )

        btn_frame = ttk.Frame(btn_card, style="TFrame")
        btn_frame.pack(pady=10, padx=10, fill=tk.X)

        ttk.Button(
            btn_frame,
            text="📋 Reservas por Cliente",
            command=self.reporte_cliente,
            style="Primary.TButton",
        ).pack(pady=8, fill=tk.X)

        ttk.Button(
            btn_frame,
            text="🏟️ Reservas por Cancha",
            command=self.reporte_cancha,
            style="Primary.TButton",
        ).pack(pady=8, fill=tk.X)

        ttk.Button(
            btn_frame,
            text="⭐ Canchas Más Utilizadas",
            command=self.reporte_utilizacion,
            style="Primary.TButton",
        ).pack(pady=8, fill=tk.X)

        ttk.Button(
            btn_frame,
            text="📈 Estadísticas Mensuales",
            command=self.reporte_mensual,
            style="Primary.TButton",
        ).pack(pady=8, fill=tk.X)

    def actualizar_lista_clientes(self):
        """Actualiza la lista de clientes en el Treeview"""
        # Limpiar tabla
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)

        # Obtener y mostrar clientes
        clientes = self.gestor.obtener_todos_clientes()
        for cliente in clientes:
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
            )

    def editar_cliente_seleccionado(self):
        """Edita el cliente seleccionado en la lista"""
        seleccion = self.tree_clientes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un cliente")
            return

        # Obtener DNI del cliente seleccionado
        item = self.tree_clientes.item(seleccion[0])
        dni = item["values"][0]

        # Obtener cliente completo
        cliente = self.gestor.obtener_cliente(dni)
        if cliente:
            VentanaCliente(
                self.root, self.gestor, cliente, callback=self.actualizar_lista_clientes
            )

    def eliminar_cliente_seleccionado(self):
        """Elimina el cliente seleccionado"""
        seleccion = self.tree_clientes.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un cliente")
            return

        # Obtener DNI del cliente seleccionado
        item = self.tree_clientes.item(seleccion[0])
        dni = item["values"][0]
        nombre = item["values"][1]
        apellido = item["values"][2]

        # Confirmar eliminación
        if messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Está seguro que desea eliminar a {nombre} {apellido}?",
        ):
            # Intentar eliminación normal
            if self.gestor.eliminar_cliente(dni, forzar=False):
                messagebox.showinfo("Éxito", "Cliente eliminado correctamente")
                self.actualizar_lista_clientes()
            else:
                # Si falla, preguntar si desea eliminación forzada
                if messagebox.askyesno(
                    "Cliente con Reservas",
                    f"{nombre} {apellido} tiene reservas activas.\n\n"
                    "¿Desea eliminar el cliente junto con TODAS sus reservas?\n\n"
                    "⚠️ ADVERTENCIA: Esta acción no se puede deshacer.",
                ):
                    if self.gestor.eliminar_cliente(dni, forzar=True):
                        messagebox.showinfo(
                            "Éxito", "Cliente y sus reservas eliminados correctamente"
                        )
                        self.actualizar_lista_clientes()
                    else:
                        messagebox.showerror("Error", "No se pudo eliminar el cliente")

    def nuevo_cliente(self):
        VentanaCliente(self.root, self.gestor, callback=self.actualizar_lista_clientes)

    def actualizar_lista_canchas(self):
        """Actualiza la lista de canchas en el Treeview"""
        for item in self.tree_canchas.get_children():
            self.tree_canchas.delete(item)

        canchas = self.gestor.obtener_todas_canchas()
        for cancha in canchas:
            self.tree_canchas.insert(
                "",
                "end",
                values=(
                    cancha.id_cancha,
                    cancha.nombre,
                    cancha.tipo_deporte,
                    f"${cancha.precio_hora:,.2f}",
                ),
            )

    def nueva_cancha(self):
        VentanaCancha(self.root, self.gestor, callback=self.actualizar_lista_canchas)

    def editar_cancha_seleccionada(self):
        """Edita la cancha seleccionada en la lista"""
        seleccion = self.tree_canchas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione una cancha")
            return

        item = self.tree_canchas.item(seleccion[0])
        id_cancha = item["values"][0]

        cancha = self.gestor.obtener_cancha(id_cancha)
        if cancha:
            VentanaCancha(
                self.root, self.gestor, cancha, callback=self.actualizar_lista_canchas
            )

    def eliminar_cancha_seleccionada(self):
        """Elimina la cancha seleccionada"""
        seleccion = self.tree_canchas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione una cancha")
            return

        item = self.tree_canchas.item(seleccion[0])
        id_cancha = item["values"][0]
        nombre = item["values"][1]

        if messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Está seguro que desea eliminar la cancha '{nombre}'?",
        ):
            if self.gestor.eliminar_cancha(id_cancha):
                messagebox.showinfo("Éxito", "Cancha eliminada correctamente")
                self.actualizar_lista_canchas()
            else:
                messagebox.showerror(
                    "Error",
                    "No se pudo eliminar la cancha. Verifique que no tenga reservas activas.",
                )

    def actualizar_lista_reservas(self):
        """Actualiza la lista de reservas en el Treeview"""
        for item in self.tree_reservas.get_children():
            self.tree_reservas.delete(item)

        # Obtener todas las reservas recientes (últimos 30 días y futuras)
        from base_datos import BaseDatos

        bd = BaseDatos()
        with bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT r.id_reserva, c.nombre || ' ' || c.apellido as cliente,
                       ca.nombre as cancha, r.fecha, r.hora_inicio, r.hora_fin,
                       r.precio_total, r.estado
                FROM reservas r
                JOIN clientes c ON r.dni_cliente = c.dni
                JOIN canchas ca ON r.id_cancha = ca.id_cancha
                WHERE r.fecha >= date('now', '-30 days')
                ORDER BY r.fecha DESC, r.hora_inicio DESC
            """
            )

            for row in cursor.fetchall():
                (
                    id_reserva,
                    cliente,
                    cancha,
                    fecha,
                    hora_inicio,
                    hora_fin,
                    precio,
                    estado,
                ) = row
                horario = f"{hora_inicio}-{hora_fin}"
                self.tree_reservas.insert(
                    "",
                    "end",
                    values=(
                        id_reserva,
                        cliente,
                        cancha,
                        fecha,
                        horario,
                        f"${precio:,.2f}",
                        estado,
                    ),
                )

    def nueva_reserva(self):
        VentanaReserva(self.root, self.gestor, callback=self.actualizar_lista_reservas)

    def editar_reserva_seleccionada(self):
        """Edita la reserva seleccionada"""
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione una reserva")
            return

        item = self.tree_reservas.item(seleccion[0])
        id_reserva = item["values"][0]
        messagebox.showinfo("Información", "Funcionalidad de edición en desarrollo")

    def cancelar_reserva_seleccionada(self):
        """Cancela la reserva seleccionada"""
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione una reserva")
            return

        item = self.tree_reservas.item(seleccion[0])
        id_reserva = item["values"][0]
        cliente = item["values"][1]

        if messagebox.askyesno(
            "Confirmar Cancelación",
            f"¿Está seguro que desea cancelar la reserva de {cliente}?",
        ):
            if self.gestor.cancelar_reserva(id_reserva):
                messagebox.showinfo("Éxito", "Reserva cancelada correctamente")
                self.actualizar_lista_reservas()
            else:
                messagebox.showerror("Error", "No se pudo cancelar la reserva")

    def eliminar_reserva_seleccionada(self):
        """Elimina la reserva seleccionada"""
        seleccion = self.tree_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione una reserva")
            return

        item = self.tree_reservas.item(seleccion[0])
        id_reserva = item["values"][0]

        if messagebox.askyesno(
            "Confirmar Eliminación",
            "¿Está seguro que desea eliminar esta reserva?\nEsta acción no se puede deshacer.",
        ):
            from base_datos import BaseDatos

            bd = BaseDatos()
            try:
                with bd.obtener_conexion() as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "DELETE FROM reservas WHERE id_reserva = ?", (id_reserva,)
                    )
                    conn.commit()
                messagebox.showinfo("Éxito", "Reserva eliminada correctamente")
                self.actualizar_lista_reservas()
            except Exception as e:
                messagebox.showerror(
                    "Error", f"No se pudo eliminar la reserva: {str(e)}"
                )

    def actualizar_lista_torneos(self):
        """Actualiza la lista de torneos en el Treeview"""
        for item in self.tree_torneos.get_children():
            self.tree_torneos.delete(item)

        from base_datos import BaseDatos

        bd = BaseDatos()
        with bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id_torneo, nombre, tipo_deporte, fecha_inicio, 
                       cantidad_equipos, estado
                FROM torneos
                ORDER BY fecha_inicio DESC
            """
            )

            for row in cursor.fetchall():
                self.tree_torneos.insert("", "end", values=row)

    def nuevo_torneo(self):
        VentanaCrearTorneo(
            self.root, self.gestor, callback=self.actualizar_lista_torneos
        )

    def editar_torneo_seleccionado(self):
        """Edita el torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un torneo")
            return

        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item["values"][0]
        messagebox.showinfo("Información", "Funcionalidad de edición en desarrollo")

    def gestionar_equipos_torneo(self):
        """Gestiona los equipos del torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un torneo")
            return

        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item["values"][0]
        VentanaEquiposTorneo(self.root, self.gestor, id_torneo)

    def eliminar_torneo_seleccionado(self):
        """Elimina el torneo seleccionado"""
        seleccion = self.tree_torneos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un torneo")
            return

        item = self.tree_torneos.item(seleccion[0])
        id_torneo = item["values"][0]
        nombre = item["values"][1]

        if messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Está seguro que desea eliminar el torneo '{nombre}'?\nSe eliminarán también todos los equipos y partidos.",
        ):
            from base_datos import BaseDatos

            bd = BaseDatos()
            try:
                with bd.obtener_conexion() as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "DELETE FROM partidos WHERE id_torneo = ?", (id_torneo,)
                    )
                    cursor.execute(
                        "DELETE FROM equipos WHERE id_torneo = ?", (id_torneo,)
                    )
                    cursor.execute(
                        "DELETE FROM torneos WHERE id_torneo = ?", (id_torneo,)
                    )
                    conn.commit()
                messagebox.showinfo("Éxito", "Torneo eliminado correctamente")
                self.actualizar_lista_torneos()
            except Exception as e:
                messagebox.showerror(
                    "Error", f"No se pudo eliminar el torneo: {str(e)}"
                )

    def buscar_reservas(self):
        VentanaBuscarReservas(self.root, self.gestor)

    def reporte_cliente(self):
        dni = simpledialog.askstring("Reporte Cliente", "Ingrese DNI del cliente:")
        if dni:
            VentanaReporteCliente(self.root, self.reportes, dni)

    def reporte_cancha(self):
        VentanaReporteCancha(self.root, self.reportes, self.gestor)

    def reporte_utilizacion(self):
        VentanaReporteUtilizacion(self.root, self.reportes)

    def reporte_mensual(self):
        año = simpledialog.askinteger(
            "Estadísticas Anuales", "Ingrese el año:", initialvalue=date.today().year
        )
        if año:
            VentanaReporteMensual(self.root, self.reportes, año)

    def gestionar_torneos(self):
        VentanaGestionTorneos(self.root, self.gestor)

    def ejecutar(self):
        self.root.mainloop()


class VentanaCliente:
    # Colores para ventanas modales
    COLOR_PRIMARIO = "#1E3A8A"
    COLOR_ACENTO = "#F97316"
    COLOR_FONDO = "#F8FAFC"

    def __init__(self, parent, gestor, cliente=None, callback=None):
        self.gestor = gestor
        self.cliente = cliente
        self.es_edicion = cliente is not None
        self.callback = callback  # Callback para actualizar lista después de guardar

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Editar Cliente" if self.es_edicion else "Nuevo Cliente")
        self.ventana.geometry("650x550")
        self.ventana.configure(bg=self.COLOR_FONDO)
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)

        self.crear_formulario()

        if self.es_edicion:
            self.cargar_datos()

    def crear_formulario(self):
        # Header con título
        header = tk.Frame(self.ventana, bg=self.COLOR_PRIMARIO, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        ttk.Label(
            header,
            text="✏️ Editar Cliente" if self.es_edicion else "➕ Nuevo Cliente",
            font=("Segoe UI", 16, "bold"),
            foreground="white",
            background=self.COLOR_PRIMARIO,
        ).pack(pady=25)

        # Frame principal con card style
        main_frame = tk.Frame(self.ventana, bg="white", relief="solid", borderwidth=1)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        frame = tk.Frame(main_frame, bg="white")
        frame.pack(padx=30, pady=20)

        # DNI
        tk.Label(
            frame,
            text="DNI:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_dni = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_dni.grid(row=0, column=1, pady=8, ipady=5)
        if self.es_edicion:
            self.entry_dni.config(state="readonly")

        # Nombre
        tk.Label(
            frame,
            text="Nombre:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=1, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_nombre = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_nombre.grid(row=1, column=1, pady=8, ipady=5)

        # Apellido
        tk.Label(
            frame,
            text="Apellido:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=2, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_apellido = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_apellido.grid(row=2, column=1, pady=8, ipady=5)

        # Teléfono
        tk.Label(
            frame,
            text="Teléfono:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=3, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_telefono = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_telefono.grid(row=3, column=1, pady=8, ipady=5)

        # Email
        tk.Label(
            frame,
            text="Email:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=4, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_email = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_email.grid(row=4, column=1, pady=8, ipady=5)

        # Botones
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=25)

        ttk.Button(
            btn_frame, text="💾 Guardar", command=self.guardar, style="Accent.TButton"
        ).grid(row=0, column=0, padx=8)
        ttk.Button(
            btn_frame,
            text="✖️ Cancelar",
            command=self.ventana.destroy,
            style="Primary.TButton",
        ).grid(row=0, column=1, padx=8)

        if self.es_edicion:
            ttk.Button(
                btn_frame,
                text="🗑️ Eliminar",
                command=self.eliminar,
                style="Primary.TButton",
            ).grid(row=0, column=2, padx=8)

    def cargar_datos(self):
        self.entry_dni.insert(0, self.cliente.dni)
        self.entry_nombre.insert(0, self.cliente.nombre)
        self.entry_apellido.insert(0, self.cliente.apellido)
        self.entry_telefono.insert(0, self.cliente.telefono)
        self.entry_email.insert(0, self.cliente.email)

    def guardar(self):
        # Validaciones básicas
        if not all(
            [
                self.entry_dni.get(),
                self.entry_nombre.get(),
                self.entry_apellido.get(),
                self.entry_telefono.get(),
                self.entry_email.get(),
            ]
        ):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        # Validación de DNI
        dni = self.entry_dni.get().strip()
        if not validar_dni(dni):
            messagebox.showerror(
                "Error de Validación",
                "El DNI debe contener entre 7 y 8 dígitos.\nEjemplo: 45243489",
            )
            return

        # Validación de teléfono
        telefono = self.entry_telefono.get().strip()
        if not validar_telefono(telefono):
            messagebox.showerror(
                "Error de Validación",
                "El teléfono debe contener 10 dígitos.\nEjemplo: 351 235 6478 o 3512356478",
            )
            return

        # Validación de email
        email = self.entry_email.get().strip()
        if not validar_email(email):
            messagebox.showerror(
                "Error de Validación",
                "El email debe tener un formato válido.\nEjemplo: usuario@mail.com",
            )
            return

        cliente = Cliente(
            dni,
            self.entry_nombre.get().strip(),
            self.entry_apellido.get().strip(),
            telefono,
            email,
        )

        try:
            if self.es_edicion:
                if self.gestor.actualizar_cliente(cliente):
                    messagebox.showinfo("Éxito", "Cliente actualizado correctamente")
                    if self.callback:
                        self.callback()
                    self.ventana.destroy()
                else:
                    messagebox.showerror("Error", "No se pudo actualizar el cliente")
            else:
                # Verificar duplicados antes de agregar
                cliente_existente = self.gestor.obtener_cliente(dni)
                if cliente_existente:
                    messagebox.showerror(
                        "Error - DNI Duplicado",
                        f"Ya existe un cliente con el DNI {dni}.\nNo se pueden tener dos clientes con el mismo DNI.",
                    )
                    return

                if self.gestor.agregar_cliente(cliente):
                    messagebox.showinfo("Éxito", "Cliente agregado correctamente")
                    if self.callback:
                        self.callback()
                    self.ventana.destroy()
                else:
                    messagebox.showerror(
                        "Error - Email Duplicado",
                        f"Ya existe un cliente con el email {email}.\nNo se pueden tener dos clientes con el mismo email.",
                    )
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar cliente: {str(e)}")

    def eliminar(self):
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este cliente?"):
            if self.gestor.eliminar_cliente(self.cliente.dni):
                messagebox.showinfo("Éxito", "Cliente eliminado correctamente")
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror(
                    "Error",
                    "No se pudo eliminar el cliente. Puede tener reservas asociadas.",
                )


class VentanaListaClientes:
    def __init__(self, parent, gestor):
        self.gestor = gestor

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Lista de Clientes")
        self.ventana.geometry("900x500")
        self.ventana.transient(parent)
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        configurar_icono_ventana(self.ventana)

        self.crear_lista()

    def crear_lista(self):
        frame = ttk.Frame(self.ventana, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Treeview para mostrar clientes
        columns = ("DNI", "Nombre", "Apellido", "Teléfono", "Email")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="Editar", command=self.editar_cliente).grid(
            row=0, column=0, padx=5
        )
        ttk.Button(btn_frame, text="Nuevo", command=self.nuevo_cliente).grid(
            row=0, column=1, padx=5
        )
        ttk.Button(btn_frame, text="Actualizar", command=self.cargar_clientes).grid(
            row=0, column=2, padx=5
        )

        self.cargar_clientes()

        # Doble clic para editar
        self.tree.bind("<Double-1>", lambda e: self.editar_cliente())

    def cargar_clientes(self):
        # Limpiar tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Cargar clientes
        clientes = self.gestor.obtener_todos_clientes()
        for cliente in clientes:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    cliente.dni,
                    cliente.nombre,
                    cliente.apellido,
                    cliente.telefono,
                    cliente.email,
                ),
            )

    def editar_cliente(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un cliente para editar")
            return

        item = self.tree.item(selection[0])
        dni = item["values"][0]
        cliente = self.gestor.obtener_cliente(dni)

        if cliente:
            VentanaCliente(self.ventana, self.gestor, cliente)

    def nuevo_cliente(self):
        VentanaCliente(self.ventana, self.gestor)


class VentanaCancha:
    # Colores
    COLOR_PRIMARIO = "#1E3A8A"
    COLOR_ACENTO = "#F97316"
    COLOR_FONDO = "#F8FAFC"

    def __init__(self, parent, gestor, cancha=None, callback=None):
        self.gestor = gestor
        self.cancha = cancha
        self.es_edicion = cancha is not None
        self.callback = callback

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Editar Cancha" if self.es_edicion else "Nueva Cancha")
        self.ventana.geometry("650x500")
        self.ventana.configure(bg=self.COLOR_FONDO)
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)

        self.crear_formulario()

        if self.es_edicion:
            self.cargar_datos()

    def crear_formulario(self):
        # Header
        header = tk.Frame(self.ventana, bg=self.COLOR_PRIMARIO, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        ttk.Label(
            header,
            text="✏️ Editar Cancha" if self.es_edicion else "➕ Nueva Cancha",
            font=("Segoe UI", 16, "bold"),
            foreground="white",
            background=self.COLOR_PRIMARIO,
        ).pack(pady=25)

        # Frame principal
        main_frame = tk.Frame(self.ventana, bg="white", relief="solid", borderwidth=1)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        frame = tk.Frame(main_frame, bg="white")
        frame.pack(padx=30, pady=20)

        # Nombre
        tk.Label(
            frame,
            text="Nombre:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_nombre = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_nombre.grid(row=0, column=1, pady=8, ipady=5)

        # Tipo de deporte
        tk.Label(
            frame,
            text="Deporte:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=1, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.combo_deporte = ttk.Combobox(
            frame,
            values=["Fútbol", "Tenis", "Básquet", "Paddle", "Volleyball"],
            width=27,
            font=("Segoe UI", 10),
            state="readonly",
        )
        self.combo_deporte.grid(row=1, column=1, pady=8, ipady=3)

        # Precio por hora
        tk.Label(
            frame,
            text="Precio Base/Hora:",
            bg="white",
            fg=self.COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=2, column=0, sticky=tk.W, pady=8, padx=(0, 10))
        self.entry_precio = ttk.Entry(frame, width=30, font=("Segoe UI", 10))
        self.entry_precio.grid(row=2, column=1, pady=8, ipady=5)

        tk.Label(
            frame,
            text="(Los servicios se agregan al precio)",
            font=("Segoe UI", 8, "italic"),
            bg="white",
            fg="#64748B",
        ).grid(row=3, column=1, sticky=tk.W, pady=(0, 10))

        # Botones
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(
            btn_frame, text="💾 Guardar", command=self.guardar, style="Accent.TButton"
        ).grid(row=0, column=0, padx=8)
        ttk.Button(
            btn_frame,
            text="✖️ Cancelar",
            command=self.ventana.destroy,
            style="Primary.TButton",
        ).grid(row=0, column=1, padx=8)

        if self.es_edicion:
            ttk.Button(
                btn_frame,
                text="🗑️ Eliminar",
                command=self.eliminar,
                style="Primary.TButton",
            ).grid(row=0, column=2, padx=8)

    def cargar_datos(self):
        self.entry_nombre.insert(0, self.cancha.nombre)
        self.combo_deporte.set(self.cancha.tipo_deporte)
        self.entry_precio.insert(0, str(self.cancha.precio_hora))

    def guardar(self):
        if not all(
            [self.entry_nombre.get(), self.combo_deporte.get(), self.entry_precio.get()]
        ):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        try:
            precio = float(self.entry_precio.get())
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número válido")
            return

        if self.es_edicion:
            cancha = Cancha(
                self.cancha.id_cancha,
                self.entry_nombre.get(),
                self.combo_deporte.get(),
                precio,
                False,  # Iluminación ahora es un servicio adicional
            )
            if self.gestor.actualizar_cancha(cancha):
                messagebox.showinfo("Éxito", "Cancha actualizada correctamente")
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo actualizar la cancha")
        else:
            cancha = Cancha(
                0,
                self.entry_nombre.get(),
                self.combo_deporte.get(),
                precio,
                False,  # Iluminación ahora es un servicio adicional
            )
            if self.gestor.agregar_cancha(cancha):
                messagebox.showinfo("Éxito", "Cancha agregada correctamente")
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo agregar la cancha")

    def eliminar(self):
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta cancha?"):
            if self.gestor.eliminar_cancha(self.cancha.id_cancha):
                messagebox.showinfo("Éxito", "Cancha eliminada correctamente")
                self.ventana.destroy()
            else:
                messagebox.showerror(
                    "Error",
                    "No se pudo eliminar la cancha. Puede tener reservas asociadas.",
                )


class VentanaListaCanchas:
    def __init__(self, parent, gestor):
        self.gestor = gestor

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Lista de Canchas")
        self.ventana.geometry("800x400")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_lista()
        self.crear_lista()

    def crear_lista(self):
        frame = ttk.Frame(self.ventana, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        columns = ("ID", "Nombre", "Deporte", "Precio/Hora", "Iluminación")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="Editar", command=self.editar_cancha).grid(
            row=0, column=0, padx=5
        )
        ttk.Button(btn_frame, text="Nueva", command=self.nueva_cancha).grid(
            row=0, column=1, padx=5
        )
        ttk.Button(btn_frame, text="Actualizar", command=self.cargar_canchas).grid(
            row=0, column=2, padx=5
        )

        self.cargar_canchas()
        self.tree.bind("<Double-1>", lambda e: self.editar_cancha())

    def cargar_canchas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        canchas = self.gestor.obtener_todas_canchas()
        for cancha in canchas:
            iluminacion = "Sí" if cancha.tiene_iluminacion else "No"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    cancha.id_cancha,
                    cancha.nombre,
                    cancha.tipo_deporte,
                    f"${cancha.precio_hora:,.2f}",
                    iluminacion,
                ),
            )

    def editar_cancha(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione una cancha para editar")
            return

        item = self.tree.item(selection[0])
        id_cancha = item["values"][0]
        cancha = self.gestor.obtener_cancha(id_cancha)

        if cancha:
            VentanaCancha(self.ventana, self.gestor, cancha)

    def nueva_cancha(self):
        VentanaCancha(self.ventana, self.gestor)


class VentanaReserva:
    def __init__(self, parent, gestor, callback=None):
        self.gestor = gestor
        self.servicios_seleccionados = {}  # {id_servicio: cantidad}
        self.callback = callback

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Nueva Reserva")
        self.ventana.geometry("800x700")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()

        self.crear_formulario()

    def crear_formulario(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Cliente
        ttk.Label(frame, text="DNI Cliente:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_dni = ttk.Entry(frame, width=20)
        self.entry_dni.grid(row=0, column=1, pady=5)
        ttk.Button(frame, text="Buscar", command=self.buscar_cliente).grid(
            row=0, column=2, padx=5
        )

        self.label_cliente = ttk.Label(frame, text="", foreground="green")
        self.label_cliente.grid(row=1, column=0, columnspan=3, sticky=tk.W)

        # Cancha
        ttk.Label(frame, text="Cancha:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.combo_cancha = ttk.Combobox(frame, width=30, state="readonly")
        self.combo_cancha.grid(row=2, column=1, columnspan=2, pady=5)
        self.combo_cancha.bind("<<ComboboxSelected>>", self.actualizar_precio)

        # Fecha
        ttk.Label(frame, text="Fecha:").grid(row=3, column=0, sticky=tk.W, pady=5)
        fecha_frame = ttk.Frame(frame)
        fecha_frame.grid(row=3, column=1, columnspan=2, sticky=tk.W, pady=5)

        hoy = date.today()
        self.entry_dia = ttk.Entry(fecha_frame, width=3)
        self.entry_dia.insert(0, str(hoy.day))
        self.entry_dia.grid(row=0, column=0)
        ttk.Label(fecha_frame, text="/").grid(row=0, column=1)

        self.entry_mes = ttk.Entry(fecha_frame, width=3)
        self.entry_mes.insert(0, str(hoy.month))
        self.entry_mes.grid(row=0, column=2)
        ttk.Label(fecha_frame, text="/").grid(row=0, column=3)

        self.entry_año = ttk.Entry(fecha_frame, width=5)
        self.entry_año.insert(0, str(hoy.year))
        self.entry_año.grid(row=0, column=4)

        # Horarios
        ttk.Label(frame, text="Hora inicio:").grid(row=4, column=0, sticky=tk.W, pady=5)
        hora_frame = ttk.Frame(frame)
        hora_frame.grid(row=4, column=1, columnspan=2, sticky=tk.W, pady=5)

        self.combo_hora_inicio = ttk.Combobox(
            hora_frame,
            values=[f"{h:02d}:00" for h in range(8, 22)],
            width=8,
            state="readonly",
        )
        self.combo_hora_inicio.grid(row=0, column=0)
        self.combo_hora_inicio.bind("<<ComboboxSelected>>", self.actualizar_precio)

        ttk.Label(hora_frame, text=" hasta ").grid(row=0, column=1)

        self.combo_hora_fin = ttk.Combobox(
            hora_frame,
            values=[f"{h:02d}:00" for h in range(9, 23)],
            width=8,
            state="readonly",
        )
        self.combo_hora_fin.grid(row=0, column=2)
        self.combo_hora_fin.bind("<<ComboboxSelected>>", self.actualizar_precio)

        # Método de Pago
        ttk.Label(frame, text="Método de Pago:").grid(
            row=5, column=0, sticky=tk.W, pady=5
        )
        self.combo_metodo_pago = ttk.Combobox(
            frame,
            values=["Efectivo", "Tarjeta Crédito", "Tarjeta Débito", "Transferencia"],
            width=28,
            state="readonly",
        )
        self.combo_metodo_pago.set("Efectivo")
        self.combo_metodo_pago.grid(row=5, column=1, columnspan=2, pady=5)
        
        # Bind para mostrar/ocultar botón de MercadoPago según método de pago
        self.combo_metodo_pago.bind("<<ComboboxSelected>>", self.on_metodo_pago_changed)

        # Servicios Adicionales
        ttk.Label(frame, text="Servicios Extras:").grid(
            row=6, column=0, sticky=tk.W, pady=5
        )
        ttk.Button(
            frame, text="Seleccionar Servicios", command=self.abrir_ventana_servicios
        ).grid(row=6, column=1, columnspan=2, sticky=tk.W, pady=5)

        self.label_servicios = ttk.Label(
            frame, text="Ningún servicio seleccionado", foreground="gray"
        )
        self.label_servicios.grid(
            row=7, column=0, columnspan=3, sticky=tk.W, padx=(20, 0)
        )

        # Precio
        ttk.Label(frame, text="Precio cancha:").grid(
            row=8, column=0, sticky=tk.W, pady=5
        )
        self.label_precio_cancha = ttk.Label(frame, text="$0.00", foreground="blue")
        self.label_precio_cancha.grid(
            row=8, column=1, columnspan=2, sticky=tk.W, pady=5
        )

        ttk.Label(frame, text="Precio servicios:").grid(
            row=9, column=0, sticky=tk.W, pady=5
        )
        self.label_precio_servicios = ttk.Label(frame, text="$0.00", foreground="blue")
        self.label_precio_servicios.grid(
            row=9, column=1, columnspan=2, sticky=tk.W, pady=5
        )

        ttk.Label(frame, text="TOTAL:").grid(row=10, column=0, sticky=tk.W, pady=5)
        self.label_precio = ttk.Label(
            frame, text="$0.00", foreground="green", font=("Arial", 14, "bold")
        )
        self.label_precio.grid(row=10, column=1, columnspan=2, sticky=tk.W, pady=5)

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=11, column=0, columnspan=3, pady=20)

        ttk.Button(
            btn_frame,
            text="Verificar Disponibilidad",
            command=self.verificar_disponibilidad,
        ).grid(row=0, column=0, padx=10)

        # Botón de Mercado Pago (solo visible para método de pago "Tarjeta")
        self.btn_mercadopago = ttk.Button(
            btn_frame,
            text="💳 Pagar con Mercado Pago",
            command=self.procesar_pago_con_qr,
        )
        # Inicialmente oculto
        
        ttk.Button(btn_frame, text="Guardar Sin Pagar", command=self.guardar).grid(
            row=0, column=2, padx=10
        )

        ttk.Button(btn_frame, text="Cancelar", command=self.ventana.destroy).grid(
            row=0, column=3, padx=10
        )

        self.cargar_canchas()

        # Inicializar estado del botón de MercadoPago
        self.on_metodo_pago_changed()

        # Bind para actualizar horarios cuando cambia la cancha o fecha
        self.combo_cancha.bind(
            "<<ComboboxSelected>>", self.actualizar_horarios_disponibles
        )
        self.entry_dia.bind(
            "<KeyRelease>", lambda e: self.actualizar_horarios_disponibles()
        )
        self.entry_mes.bind(
            "<KeyRelease>", lambda e: self.actualizar_horarios_disponibles()
        )
        self.entry_año.bind(
            "<KeyRelease>", lambda e: self.actualizar_horarios_disponibles()
        )

    def cargar_canchas(self):
        canchas = self.gestor.obtener_todas_canchas()
        valores = [f"{c.id_cancha} - {c.nombre} ({c.tipo_deporte})" for c in canchas]
        self.combo_cancha["values"] = valores

    def actualizar_horarios_disponibles(self, event=None):
        """Actualiza los horarios disponibles según la cancha y fecha seleccionadas"""
        if not self.combo_cancha.get():
            return

        try:
            # Obtener cancha y fecha seleccionadas
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )

            # Obtener horarios ocupados
            horarios_ocupados = self.gestor.obtener_horarios_ocupados(id_cancha, fecha)

            # Generar todos los horarios posibles (de 8:00 a 22:00)
            horarios_inicio_disponibles = []
            horarios_fin_disponibles = []

            # Calcular hora mínima si es hoy
            hora_minima = 8
            if fecha == date.today():
                # Para hoy, la hora mínima es la hora actual + 30 minutos, redondeada a la siguiente hora
                hora_actual_mas_margen = datetime.now() + timedelta(minutes=30)
                hora_minima = max(8, hora_actual_mas_margen.hour + (1 if hora_actual_mas_margen.minute > 0 else 0))

            for hora in range(hora_minima, 23):
                hora_actual = time(hora, 0)

                # Verificar si esta hora está ocupada
                ocupada = False
                for inicio_ocupado, fin_ocupado in horarios_ocupados:
                    # Si la hora actual está dentro de un horario ocupado, no mostrarla
                    if inicio_ocupado <= hora_actual < fin_ocupado:
                        ocupada = True
                        break

                if not ocupada:
                    horarios_inicio_disponibles.append(f"{hora:02d}:00")

                # Para hora fin, incluir una hora más
                if hora < 23:
                    horarios_fin_disponibles.append(f"{hora:02d}:00")

            # Para horarios de fin, comenzar desde hora_minima + 1
            horarios_fin_disponibles = []
            for hora in range(hora_minima + 1, 24):
                horarios_fin_disponibles.append(f"{hora:02d}:00")

            # Si no hay horarios disponibles, mostrar mensaje apropiado
            if not horarios_inicio_disponibles:
                if fecha == date.today():
                    horarios_inicio_disponibles = ["No hay horarios disponibles hoy"]
                    horarios_fin_disponibles = ["No hay horarios disponibles hoy"]
                else:
                    horarios_inicio_disponibles = [f"{h:02d}:00" for h in range(8, 23)]
                    horarios_fin_disponibles = [f"{h:02d}:00" for h in range(9, 24)]

            # Actualizar los combos
            self.combo_hora_inicio["values"] = horarios_inicio_disponibles
            self.combo_hora_fin["values"] = horarios_fin_disponibles

            # Mostrar mensaje informativo
            if horarios_ocupados:
                cantidad_ocupados = len(horarios_ocupados)
                # Usar label_cliente para mostrar info temporal sobre disponibilidad
                texto_anterior = self.label_cliente.cget("text")
                if (
                    "Cliente:" in texto_anterior
                    or texto_anterior == "Seleccione un DNI"
                ):
                    # No sobrescribir si ya hay info de cliente
                    pass
                else:
                    self.label_cliente.config(
                        text=f"⚠ {cantidad_ocupados} horario(s) ocupado(s) en esta fecha",
                        foreground="orange",
                    )
        except (ValueError, IndexError):
            # Si hay error en los datos, mostrar todos los horarios
            self.combo_hora_inicio["values"] = [f"{h:02d}:00" for h in range(8, 23)]
            self.combo_hora_fin["values"] = [f"{h:02d}:00" for h in range(9, 24)]

    def buscar_cliente(self):
        dni = self.entry_dni.get()
        if dni:
            cliente = self.gestor.obtener_cliente(dni)
            if cliente:
                self.label_cliente.config(
                    text=f"Cliente: {cliente.nombre} {cliente.apellido}"
                )
            else:
                self.label_cliente.config(
                    text="Cliente no encontrado", foreground="red"
                )

    def on_metodo_pago_changed(self, event=None):
        """Muestra u oculta el botón de MercadoPago según el método de pago seleccionado"""
        metodo_pago = self.combo_metodo_pago.get()
        
        # Mostrar botón de MercadoPago solo para tarjetas
        if metodo_pago in ["Tarjeta Crédito", "Tarjeta Débito"]:
            self.btn_mercadopago.grid(row=0, column=1, padx=10)
        else:
            self.btn_mercadopago.grid_remove()

    def actualizar_precio(self, event=None):
        if (
            self.combo_cancha.get()
            and self.combo_hora_inicio.get()
            and self.combo_hora_fin.get()
        ):

            id_cancha = int(self.combo_cancha.get().split(" - ")[0])
            cancha = self.gestor.obtener_cancha(id_cancha)

            if cancha:
                hora_inicio = datetime.strptime(
                    self.combo_hora_inicio.get(), "%H:%M"
                ).time()
                hora_fin = datetime.strptime(self.combo_hora_fin.get(), "%H:%M").time()

                inicio_minutos = hora_inicio.hour * 60 + hora_inicio.minute
                fin_minutos = hora_fin.hour * 60 + hora_fin.minute
                horas = (fin_minutos - inicio_minutos) / 60

                if horas > 0:
                    precio_cancha = cancha.precio_hora * horas
                    precio_servicios = self.calcular_precio_servicios()
                    precio_total = precio_cancha + precio_servicios

                    self.label_precio_cancha.config(text=f"${precio_cancha:,.2f}")
                    self.label_precio_servicios.config(text=f"${precio_servicios:,.2f}")
                    self.label_precio.config(text=f"${precio_total:,.2f}")
                else:
                    self.label_precio_cancha.config(text="Horario inválido")
                    self.label_precio.config(text="Horario inválido")

    def calcular_precio_servicios(self):
        """Calcula el precio total de los servicios seleccionados"""
        total = 0
        for id_servicio, cantidad in self.servicios_seleccionados.items():
            # Buscar el servicio en el gestor para obtener su precio
            servicios = self.gestor.obtener_servicios_por_deporte()
            for servicio in servicios:
                if servicio.id_servicio == id_servicio:
                    total += servicio.precio * cantidad
                    break
        return total

    def abrir_ventana_servicios(self):
        """Abre una ventana para seleccionar servicios adicionales"""
        if not self.combo_cancha.get():
            messagebox.showwarning("Advertencia", "Primero seleccione una cancha")
            return

        # Obtener tipo de deporte de la cancha seleccionada
        id_cancha = int(self.combo_cancha.get().split(" - ")[0])
        cancha = self.gestor.obtener_cancha(id_cancha)

        VentanaServiciosAdicionales(
            self.ventana,
            self.gestor,
            cancha.tipo_deporte,
            self.servicios_seleccionados,
            self.actualizar_servicios_callback,
        )

    def actualizar_servicios_callback(self, servicios_seleccionados):
        """Callback para actualizar los servicios seleccionados"""
        self.servicios_seleccionados = servicios_seleccionados

        # Actualizar label de servicios
        if servicios_seleccionados:
            cantidad_total = sum(servicios_seleccionados.values())
            self.label_servicios.config(
                text=f"{cantidad_total} servicio(s) seleccionado(s)", foreground="green"
            )
        else:
            self.label_servicios.config(
                text="Ningún servicio seleccionado", foreground="gray"
            )

        # Actualizar precios
        self.actualizar_precio()

    def verificar_disponibilidad(self):
        if not self.validar_datos():
            return

        try:
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )
            hora_inicio = datetime.strptime(
                self.combo_hora_inicio.get(), "%H:%M"
            ).time()
            hora_fin = datetime.strptime(self.combo_hora_fin.get(), "%H:%M").time()
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])

            if self.gestor.validar_disponibilidad(
                id_cancha, fecha, hora_inicio, hora_fin
            ):
                messagebox.showinfo(
                    "Disponibilidad",
                    "La cancha está disponible en el horario seleccionado",
                )
            else:
                messagebox.showwarning(
                    "No disponible",
                    "La cancha no está disponible en el horario seleccionado",
                )
        except ValueError as e:
            messagebox.showerror("Error", f"Error en los datos: {e}")

    def validar_datos(self):
        if not self.entry_dni.get():
            messagebox.showerror("Error", "Debe ingresar el DNI del cliente")
            return False

        cliente = self.gestor.obtener_cliente(self.entry_dni.get())
        if not cliente:
            messagebox.showerror("Error", "Cliente no encontrado")
            return False

        if not all(
            [
                self.combo_cancha.get(),
                self.combo_hora_inicio.get(),
                self.combo_hora_fin.get(),
            ]
        ):
            messagebox.showerror("Error", "Debe completar todos los campos")
            return False

        try:
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )
            
            # Validar que la fecha no sea anterior a hoy
            if fecha < date.today():
                messagebox.showerror("Error", "La fecha no puede ser anterior a hoy")
                return False
            
            # Si es hoy, validar que la hora no sea anterior a la hora actual
            if fecha == date.today():
                hora_inicio = datetime.strptime(self.combo_hora_inicio.get(), "%H:%M").time()
                hora_actual = datetime.now().time()
                
                # Comparar con la hora actual más un margen de 30 minutos
                hora_limite = (datetime.now() + timedelta(minutes=30)).time()
                
                if hora_inicio < hora_limite:
                    messagebox.showerror("Error", 
                                       f"Para reservas de hoy, la hora de inicio debe ser al menos 30 minutos después de la hora actual.\\n"
                                       f"Hora actual: {datetime.now().strftime('%H:%M')}\\n"
                                       f"Hora mínima permitida: {hora_limite.strftime('%H:%M')}")
                    return False
                    
        except ValueError:
            messagebox.showerror("Error", "Fecha inválida")
            return False

        return True

    def guardar(self):
        if not self.validar_datos():
            return

        try:
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )
            hora_inicio = datetime.strptime(
                self.combo_hora_inicio.get(), "%H:%M"
            ).time()
            hora_fin = datetime.strptime(self.combo_hora_fin.get(), "%H:%M").time()
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])

            cancha = self.gestor.obtener_cancha(id_cancha)
            inicio_minutos = hora_inicio.hour * 60 + hora_inicio.minute
            fin_minutos = hora_fin.hour * 60 + hora_fin.minute
            horas = (fin_minutos - inicio_minutos) / 60
            precio_cancha = cancha.precio_hora * horas
            precio_servicios = self.calcular_precio_servicios()
            precio_total = precio_cancha + precio_servicios

            # Obtener método de pago seleccionado
            metodo_pago = self.combo_metodo_pago.get()

            # Si es pago con tarjeta, mostrar QR directamente
            if metodo_pago in ["Tarjeta Crédito", "Tarjeta Débito"]:
                self.procesar_pago_con_qr()
                return

            reserva = Reserva(
                0,
                self.entry_dni.get(),
                id_cancha,
                fecha,
                hora_inicio,
                hora_fin,
                precio_total,
                "Confirmada",
                metodo_pago,
                "Pagado" if metodo_pago in ["Efectivo", "Transferencia"] else "Pendiente"
            )

            # Crear reserva con servicios
            id_reserva = self.gestor.crear_reserva(
                reserva, self.servicios_seleccionados
            )

            if id_reserva:
                mensaje = f"Reserva creada correctamente\n"
                mensaje += f"Método de pago: {metodo_pago}\n"
                mensaje += f"Precio cancha: ${precio_cancha:,.2f}\n"
                if precio_servicios > 0:
                    mensaje += f"Precio servicios: ${precio_servicios:,.2f}\n"
                mensaje += f"TOTAL: ${precio_total:,.2f}"

                messagebox.showinfo("Éxito", mensaje)
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror(
                    "Error", "No se pudo crear la reserva. Verifique disponibilidad."
                )
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear reserva: {e}")

    def pagar_mercadopago(self):
        """Procesa el pago a través de Mercado Pago"""
        if not MP_ENABLED:
            respuesta = messagebox.askquestion(
                "Mercado Pago no configurado",
                "Para usar pagos con Mercado Pago necesitas configurar tu Access Token.\n\n"
                "Pasos rápidos:\n"
                "1. Ve a: https://www.mercadopago.com.ar/developers/panel\n"
                "2. Crea una app y copia tu Access Token de TEST\n"
                "3. Edita el archivo config_mp.py y pega tu token\n\n"
                "¿Quieres abrir la guía completa en el navegador?",
                icon="question",
            )
            if respuesta == "yes":
                import webbrowser

                webbrowser.open("https://www.mercadopago.com.ar/developers/panel")
            return

        if not self.validar_datos():
            return

        try:
            # Calcular datos de la reserva
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )
            hora_inicio = datetime.strptime(
                self.combo_hora_inicio.get(), "%H:%M"
            ).time()
            hora_fin = datetime.strptime(self.combo_hora_fin.get(), "%H:%M").time()
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])

            cancha = self.gestor.obtener_cancha(id_cancha)
            cliente = self.gestor.obtener_cliente(self.entry_dni.get())

            inicio_minutos = hora_inicio.hour * 60 + hora_inicio.minute
            fin_minutos = hora_fin.hour * 60 + hora_fin.minute
            horas = (fin_minutos - inicio_minutos) / 60
            precio_cancha = cancha.precio_hora * horas
            precio_servicios = self.calcular_precio_servicios()
            precio_total = precio_cancha + precio_servicios

            # Crear reserva pendiente de pago
            reserva = Reserva(
                0,
                self.entry_dni.get(),
                id_cancha,
                fecha,
                hora_inicio,
                hora_fin,
                precio_total,
                "Pendiente",  # Estado pendiente hasta confirmar pago
                "Mercado Pago",
                "Pendiente"  # Estado de pago pendiente
            )

            # Guardar reserva
            id_reserva = self.gestor.crear_reserva(
                reserva, self.servicios_seleccionados
            )

            if not id_reserva:
                messagebox.showerror(
                    "Error", "No se pudo crear la reserva. Verifique disponibilidad."
                )
                return

            # Preparar datos para Mercado Pago
            reserva_data = {
                "titulo": f"Reserva Cancha {cancha.nombre}",
                "descripcion": f'Reserva para {cliente.nombre} {cliente.apellido} - {fecha.strftime("%d/%m/%Y")} {hora_inicio.strftime("%H:%M")}-{hora_fin.strftime("%H:%M")}',
                "precio": precio_total,
                "cantidad": 1,
                "id_reserva": id_reserva,
            }

            # Abrir ventana de pago
            VentanaPagoMP(
                self.ventana, self.gestor, reserva_data, id_reserva, self.ventana
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar el pago: {e}")

    def procesar_pago_con_qr(self):
        """Procesa el pago con tarjeta mostrando código QR directamente"""
        if not MP_ENABLED:
            messagebox.showerror("Error", "MercadoPago no está configurado.\\nVerifique el archivo config_mp.py")
            return

        if not self.validar_datos():
            return

        try:
            # Calcular datos de la reserva
            fecha = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )
            hora_inicio = datetime.strptime(
                self.combo_hora_inicio.get(), "%H:%M"
            ).time()
            hora_fin = datetime.strptime(self.combo_hora_fin.get(), "%H:%M").time()
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])

            cancha = self.gestor.obtener_cancha(id_cancha)
            cliente = self.gestor.obtener_cliente(self.entry_dni.get())

            inicio_minutos = hora_inicio.hour * 60 + hora_inicio.minute
            fin_minutos = hora_fin.hour * 60 + hora_fin.minute
            horas = (fin_minutos - inicio_minutos) / 60
            precio_cancha = cancha.precio_hora * horas
            precio_servicios = self.calcular_precio_servicios()
            precio_total = precio_cancha + precio_servicios

            # Crear reserva pendiente de pago
            reserva = Reserva(
                0,
                self.entry_dni.get(),
                id_cancha,
                fecha,
                hora_inicio,
                hora_fin,
                precio_total,
                "Confirmada",
                "MercadoPago",
                "Pendiente"
            )

            # Guardar reserva
            id_reserva = self.gestor.crear_reserva(
                reserva, self.servicios_seleccionados
            )

            if not id_reserva:
                messagebox.showerror(
                    "Error", "No se pudo crear la reserva. Verifique disponibilidad."
                )
                return

            # Preparar datos para MercadoPago
            reserva_data = {
                "titulo": f"Reserva Cancha {cancha.nombre}",
                "descripcion": f"Reserva para {cliente.nombre} {cliente.apellido} - {fecha.strftime('%d/%m/%Y')} {hora_inicio.strftime('%H:%M')}",
                "precio": float(precio_total),
                "cantidad": 1,
                "id_reserva": id_reserva
            }
            
            # Crear handler de MercadoPago
            mp_handler = MercadoPagoHandler(MP_ACCESS_TOKEN)
            
            # Crear preferencia de pago
            resultado = mp_handler.crear_preferencia_pago(reserva_data)
            
            if resultado["success"]:
                # Obtener la reserva creada para pasarla al QR
                reserva_creada = self.gestor.obtener_reserva_por_id(id_reserva)
                
                # Mostrar ventana con código QR
                self.mostrar_qr_pago_nueva_reserva(resultado["init_point"], reserva_creada, mp_handler)
                
            else:
                messagebox.showerror("Error MercadoPago", 
                                   f"No se pudo crear el link de pago:\\n{resultado['error']}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar con MercadoPago: {str(e)}")

    def mostrar_qr_pago_nueva_reserva(self, url_pago, reserva, mp_handler):
        """Muestra ventana con código QR para nueva reserva"""
        # Crear ventana del QR
        ventana_qr = tk.Toplevel(self.ventana)
        ventana_qr.title("💳 Código QR - Pago MercadoPago")
        ventana_qr.geometry("500x700")
        ventana_qr.transient(self.ventana)
        ventana_qr.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(ventana_qr)
        
        # Frame principal
        frame_principal = tk.Frame(ventana_qr, bg="white")
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        titulo = tk.Label(frame_principal, text="💳 Pago con MercadoPago", 
                         font=("Arial", 18, "bold"), fg="#009ee3", bg="white")
        titulo.pack(pady=(0, 10))
        
        # Información de la reserva
        info_frame = tk.LabelFrame(frame_principal, text="Información del Pago", 
                                  font=("Arial", 10, "bold"), bg="white")
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        cancha = self.gestor.obtener_cancha(reserva.id_cancha)
        cliente = self.gestor.obtener_cliente(reserva.dni_cliente)
        
        tk.Label(info_frame, text=f"Cliente: {cliente.nombre} {cliente.apellido}", 
                font=("Arial", 10, "bold"), bg="white").pack(anchor="w", pady=2, padx=10)
        tk.Label(info_frame, text=f"Cancha: {cancha.nombre}", 
                font=("Arial", 10, "bold"), bg="white").pack(anchor="w", pady=2, padx=10)
        tk.Label(info_frame, text=f"Fecha: {reserva.fecha.strftime('%d/%m/%Y')}", 
                font=("Arial", 10, "bold"), bg="white").pack(anchor="w", pady=2, padx=10)
        tk.Label(info_frame, text=f"Horario: {reserva.hora_inicio.strftime('%H:%M')} - {reserva.hora_fin.strftime('%H:%M')}", 
                font=("Arial", 10, "bold"), bg="white").pack(anchor="w", pady=2, padx=10)
        tk.Label(info_frame, text=f"Total: ${reserva.precio_total:,.0f}", 
                font=("Arial", 12, "bold"), fg="#28a745", bg="white").pack(anchor="w", pady=5, padx=10)
        
        # Instrucciones
        instrucciones = tk.Label(frame_principal, 
                               text="📱 Escanea el código QR con tu celular para pagar:",
                               font=("Arial", 12, "bold"), fg="#007bff", bg="white")
        instrucciones.pack(pady=(0, 15))
        
        # Frame para el QR
        qr_frame = tk.Frame(frame_principal, bg="white")
        qr_frame.pack(pady=10)
        
        try:
            # Generar y mostrar QR
            qr_image = mp_handler.generar_qr_para_tkinter(url_pago, (350, 350))
            if qr_image:
                qr_label = tk.Label(qr_frame, image=qr_image, bg="white")
                qr_label.image = qr_image  # Mantener referencia
                qr_label.pack()
            else:
                tk.Label(qr_frame, text="❌ Error al generar código QR", 
                        fg="red", bg="white").pack()
        except Exception as e:
            tk.Label(qr_frame, text=f"❌ Error al mostrar QR: {str(e)}", 
                    fg="red", bg="white").pack()
        
        # Instrucciones adicionales
        instrucciones2 = tk.Label(frame_principal, 
                                text="1️⃣ Abre la app de tu banco o billetera digital\\n2️⃣ Busca la opción 'Escanear QR'\\n3️⃣ Apunta la cámara al código QR\\n4️⃣ Confirma el pago en tu celular",
                                font=("Arial", 10), bg="white", justify=tk.CENTER)
        instrucciones2.pack(pady=15)
        
        # Botones
        frame_botones = tk.Frame(frame_principal, bg="white")
        frame_botones.pack(fill=tk.X, pady=(20, 0))
        
        def verificar_pago():
            """Verifica si el pago fue completado"""
            respuesta = messagebox.askyesno("Verificar Pago", 
                                          "¿El cliente completó el pago exitosamente?")
            if respuesta:
                if self.gestor.actualizar_estado_pago(reserva.id_reserva, "Pagado", "MercadoPago"):
                    messagebox.showinfo("✅ Pago Confirmado", "El pago ha sido registrado correctamente")
                    ventana_qr.destroy()
                    if self.callback:
                        self.callback()
                    self.ventana.destroy()
                else:
                    messagebox.showerror("Error", "No se pudo confirmar el pago")
        
        def abrir_en_navegador():
            """Opción alternativa para abrir en navegador"""
            import webbrowser
            webbrowser.open(url_pago)
            messagebox.showinfo("Navegador", "Se abrió el link de pago en el navegador")
        
        def cerrar_ventana():
            """Cierra la ventana del QR"""
            respuesta = messagebox.askyesno("Cerrar", "¿Está seguro? La reserva quedará pendiente de pago.")
            if respuesta:
                ventana_qr.destroy()
        
        tk.Button(frame_botones, text="✅ Verificar Pago", command=verificar_pago,
                 bg="#28a745", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(frame_botones, text="🌐 Abrir en Navegador", command=abrir_en_navegador,
                 bg="#17a2b8", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(frame_botones, text="❌ Cerrar", command=cerrar_ventana,
                 bg="#6c757d", fg="white", font=("Arial", 10, "bold")).pack(side=tk.RIGHT)


class VentanaServiciosAdicionales:
    """Ventana para seleccionar servicios adicionales para una reserva"""

    def __init__(
        self, parent, gestor, tipo_deporte, servicios_preseleccionados, callback
    ):
        self.gestor = gestor
        self.tipo_deporte = tipo_deporte
        self.servicios_seleccionados = servicios_preseleccionados.copy()
        self.callback = callback
        self.entries = {}  # Para guardar los entry widgets

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Servicios Adicionales")
        self.ventana.geometry("750x600")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()

        self.crear_interfaz()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(
            frame,
            text=f"Servicios adicionales para {self.tipo_deporte}",
            font=("Arial", 12, "bold"),
        ).grid(row=0, column=0, columnspan=4, pady=(0, 10))

        # Headers
        ttk.Label(frame, text="Servicio", font=("Arial", 10, "bold")).grid(
            row=1, column=0, sticky=tk.W, padx=5
        )
        ttk.Label(frame, text="Precio", font=("Arial", 10, "bold")).grid(
            row=1, column=1, padx=5
        )
        ttk.Label(frame, text="Seleccionar", font=("Arial", 10, "bold")).grid(
            row=1, column=2, padx=5
        )
        ttk.Label(frame, text="Subtotal", font=("Arial", 10, "bold")).grid(
            row=1, column=3, padx=5
        )

        ttk.Separator(frame, orient=tk.HORIZONTAL).grid(
            row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5
        )

        # Obtener servicios disponibles
        servicios = self.gestor.obtener_servicios_por_deporte(self.tipo_deporte)

        # Crear controles para cada servicio
        row = 3
        for servicio in servicios:
            # Nombre del servicio
            ttk.Label(frame, text=servicio.nombre).grid(
                row=row, column=0, sticky=tk.W, padx=5, pady=3
            )

            # Precio
            ttk.Label(frame, text=f"${servicio.precio:,.2f}").grid(
                row=row, column=1, padx=5, pady=3
            )

            # Checkbox para selección (en lugar de cantidad)
            seleccionado_var = tk.BooleanVar(
                value=self.servicios_seleccionados.get(servicio.id_servicio, 0) > 0
            )
            checkbox = ttk.Checkbutton(
                frame,
                variable=seleccionado_var,
                command=lambda s=servicio, v=seleccionado_var: self.actualizar_subtotal(
                    s, v
                ),
            )
            checkbox.grid(row=row, column=2, padx=5, pady=3)

            # Subtotal
            subtotal_label = ttk.Label(frame, text="$0.00")
            subtotal_label.grid(row=row, column=3, padx=5, pady=3)

            # Guardar referencias
            self.entries[servicio.id_servicio] = {
                "var": seleccionado_var,
                "subtotal_label": subtotal_label,
                "precio": servicio.precio,
            }

            # Actualizar subtotal inicial
            self.actualizar_subtotal(servicio, seleccionado_var)

            row += 1

        # Separador
        ttk.Separator(frame, orient=tk.HORIZONTAL).grid(
            row=row, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=10
        )
        row += 1

        # Total
        ttk.Label(frame, text="TOTAL SERVICIOS:", font=("Arial", 11, "bold")).grid(
            row=row, column=0, columnspan=2, sticky=tk.E, padx=5
        )
        self.label_total = ttk.Label(
            frame, text="$0.00", font=("Arial", 11, "bold"), foreground="green"
        )
        self.label_total.grid(row=row, column=2, columnspan=2, sticky=tk.W, padx=5)

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=row + 1, column=0, columnspan=4, pady=20)

        ttk.Button(btn_frame, text="Aceptar", command=self.aceptar).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Cancelar", command=self.ventana.destroy).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Limpiar Todo", command=self.limpiar_todo).pack(
            side=tk.LEFT, padx=5
        )

        # Actualizar total inicial
        self.actualizar_total()

    def actualizar_subtotal(self, servicio, seleccionado_var):
        """Actualiza el subtotal de un servicio específico"""
        try:
            seleccionado = seleccionado_var.get()
            subtotal = servicio.precio if seleccionado else 0
            self.entries[servicio.id_servicio]["subtotal_label"].config(
                text=f"${subtotal:,.2f}"
            )
            self.actualizar_total()
        except:
            pass

    def actualizar_total(self):
        """Actualiza el total de todos los servicios"""
        total = 0
        for id_servicio, entry_data in self.entries.items():
            try:
                seleccionado = entry_data["var"].get()
                if seleccionado:
                    total += entry_data["precio"]
            except:
                pass

        self.label_total.config(text=f"${total:,.2f}")

    def limpiar_todo(self):
        """Limpia todas las selecciones"""
        for entry_data in self.entries.values():
            entry_data["var"].set(False)
            entry_data["subtotal_label"].config(text="$0.00")
        self.actualizar_total()

    def aceptar(self):
        """Guarda las selecciones y cierra la ventana"""
        self.servicios_seleccionados = {}

        for id_servicio, entry_data in self.entries.items():
            seleccionado = entry_data["var"].get()
            if seleccionado:
                self.servicios_seleccionados[id_servicio] = 1  # Cantidad 1 para servicios seleccionados

        # Llamar al callback
        self.callback(self.servicios_seleccionados)
        self.ventana.destroy()


class VentanaPagoMP:
    """Ventana para gestionar el pago con Mercado Pago"""

    def __init__(self, parent, gestor, reserva_data, id_reserva, ventana_reserva):
        self.gestor = gestor
        self.reserva_data = reserva_data
        self.id_reserva = id_reserva
        self.ventana_reserva = ventana_reserva
        self.mp_handler = MercadoPagoHandler(MP_ACCESS_TOKEN)

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Pago con Mercado Pago")
        self.ventana.geometry("650x500")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()

        self.crear_interfaz()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        # Título
        ttk.Label(
            frame, text="💳 Pago con Mercado Pago", font=("Arial", 16, "bold")
        ).pack(pady=10)

        # Resumen de la reserva
        resumen_frame = ttk.LabelFrame(
            frame, text="Resumen de la Reserva", padding="15"
        )
        resumen_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        ttk.Label(
            resumen_frame, text=self.reserva_data["titulo"], font=("Arial", 12, "bold")
        ).pack(pady=5)

        ttk.Label(
            resumen_frame, text=self.reserva_data["descripcion"], wraplength=400
        ).pack(pady=5)

        ttk.Label(
            resumen_frame,
            text=f"Precio Total: ${self.reserva_data['precio']:,.2f}",
            font=("Arial", 14, "bold"),
            foreground="green",
        ).pack(pady=10)

        # Estado
        self.label_estado = ttk.Label(
            frame,
            text="Presione el botón para generar el link de pago",
            foreground="blue",
        )
        self.label_estado.pack(pady=10)

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=20)

        self.btn_generar = ttk.Button(
            btn_frame, text="Generar Link de Pago", command=self.generar_link_pago
        )
        self.btn_generar.pack(side=tk.LEFT, padx=10)

        ttk.Button(btn_frame, text="Cancelar", command=self.cancelar).pack(
            side=tk.LEFT, padx=10
        )

    def generar_link_pago(self):
        """Genera la preferencia de pago y abre el navegador"""
        self.label_estado.config(text="Generando link de pago...", foreground="orange")
        self.btn_generar.config(state="disabled")
        self.ventana.update()

        try:
            # Crear preferencia de pago
            resultado = self.mp_handler.crear_preferencia_pago(self.reserva_data)

            if resultado["success"]:
                init_point = resultado.get(
                    "sandbox_init_point", resultado["init_point"]
                )

                self.label_estado.config(
                    text="✓ Link generado. Abriendo navegador...\nComplete el pago en la ventana del navegador",
                    foreground="green",
                )

                # Abrir navegador con el link de pago
                self.mp_handler.abrir_pago_navegador(init_point)

                # Cambiar botón a "Confirmar Pago"
                self.btn_generar.config(
                    text="He completado el pago",
                    command=self.confirmar_pago,
                    state="normal",
                )

                # Mostrar instrucciones
                messagebox.showinfo(
                    "Pago Generado",
                    "Se abrió el navegador con Mercado Pago.\n\n"
                    "Complete el pago y luego presione 'He completado el pago'.\n\n"
                    "Tarjetas de prueba:\n"
                    "• Aprobada: 5031 7557 3453 0604\n"
                    "• Rechazada: 5031 4332 1540 6351\n"
                    "CVV: 123 | Vencimiento: 11/25",
                )
            else:
                error_msg = resultado.get("error", "Error desconocido")
                self.label_estado.config(
                    text=f"✗ Error al generar pago: {error_msg}", foreground="red"
                )
                self.btn_generar.config(state="normal")
                messagebox.showerror(
                    "Error", f"No se pudo generar el pago:\n{error_msg}"
                )

        except Exception as e:
            self.label_estado.config(text=f"✗ Error: {str(e)}", foreground="red")
            self.btn_generar.config(state="normal")
            messagebox.showerror("Error", f"Error al procesar el pago:\n{str(e)}")

    def confirmar_pago(self):
        """Confirma que el usuario completó el pago"""
        respuesta = messagebox.askyesno(
            "Confirmar Pago", "¿Completó el pago exitosamente en Mercado Pago?"
        )

        if respuesta:
            # Actualizar estado de la reserva a "Confirmada"
            try:
                # Obtener la reserva actual
                from base_datos import BaseDatos

                bd = BaseDatos()
                bd.cursor.execute(
                    "UPDATE reservas SET estado = 'Confirmada' WHERE id_reserva = ?",
                    (self.id_reserva,),
                )
                bd.conexion.commit()
                bd.cerrar()

                messagebox.showinfo(
                    "Pago Confirmado",
                    f"¡Pago confirmado!\n\n"
                    f"Reserva #{self.id_reserva}\n"
                    f"Total pagado: ${self.reserva_data['precio']:,.2f}\n\n"
                    f"Recibirá un correo de confirmación de Mercado Pago.",
                )

                # Cerrar ambas ventanas
                self.ventana.destroy()
                self.ventana_reserva.destroy()

            except Exception as e:
                messagebox.showerror("Error", f"Error al confirmar pago: {str(e)}")
        else:
            self.label_estado.config(
                text="Esperando confirmación de pago...", foreground="orange"
            )

    def cancelar(self):
        """Cancela el proceso de pago"""
        respuesta = messagebox.askyesno(
            "Cancelar Pago",
            "¿Desea cancelar el proceso de pago?\n\n"
            "La reserva quedará como 'Pendiente' y puede completar el pago más tarde.",
        )

        if respuesta:
            self.ventana.destroy()


# Ventanas de reportes completamente implementadas
class VentanaBuscarReservas:
    def __init__(self, parent, gestor):
        self.gestor = gestor

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Buscar Reservas")
        self.ventana.geometry("1100x700")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_interfaz()
        self.crear_interfaz()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Filtros
        filtros_frame = ttk.LabelFrame(frame, text="Filtros de Búsqueda", padding="10")
        filtros_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Primera fila de filtros
        # DNI Cliente
        ttk.Label(filtros_frame, text="DNI Cliente:").grid(
            row=0, column=0, sticky=tk.W, padx=(0, 5)
        )
        self.entry_dni = ttk.Entry(filtros_frame, width=15)
        self.entry_dni.grid(row=0, column=1, padx=(0, 10))

        # Estado
        ttk.Label(filtros_frame, text="Estado:").grid(
            row=0, column=2, sticky=tk.W, padx=(0, 5)
        )
        self.combo_estado = ttk.Combobox(
            filtros_frame,
            values=["Todos", "Confirmada", "Cancelada", "Completada"],
            width=12,
            state="readonly",
        )
        self.combo_estado.set("Todos")
        self.combo_estado.grid(row=0, column=3, padx=(0, 10))

        # Segunda fila de filtros - Fechas
        # Fecha desde
        ttk.Label(filtros_frame, text="Fecha desde:").grid(
            row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0)
        )
        self.entry_fecha_desde = ttk.Entry(filtros_frame, width=15)
        self.entry_fecha_desde.grid(row=1, column=1, padx=(0, 10), pady=(5, 0))
        # Valor por defecto: hace 30 días
        fecha_desde = date.today() - timedelta(days=30)
        self.entry_fecha_desde.insert(0, fecha_desde.strftime("%d/%m/%Y"))

        # Fecha hasta
        ttk.Label(filtros_frame, text="Fecha hasta:").grid(
            row=1, column=2, sticky=tk.W, padx=(0, 5), pady=(5, 0)
        )
        self.entry_fecha_hasta = ttk.Entry(filtros_frame, width=15)
        self.entry_fecha_hasta.grid(row=1, column=3, padx=(0, 10), pady=(5, 0))
        # Valor por defecto: hoy
        self.entry_fecha_hasta.insert(0, date.today().strftime("%d/%m/%Y"))

        # Tercera fila de filtros - Horarios
        # Hora desde
        ttk.Label(filtros_frame, text="Hora desde:").grid(
            row=2, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0)
        )
        self.combo_hora_desde = ttk.Combobox(
            filtros_frame,
            values=["Todas"] + [f"{h:02d}:00" for h in range(8, 23)],
            width=12,
            state="readonly",
        )
        self.combo_hora_desde.set("Todas")
        self.combo_hora_desde.grid(row=2, column=1, padx=(0, 10), pady=(5, 0))

        # Hora hasta
        ttk.Label(filtros_frame, text="Hora hasta:").grid(
            row=2, column=2, sticky=tk.W, padx=(0, 5), pady=(5, 0)
        )
        self.combo_hora_hasta = ttk.Combobox(
            filtros_frame,
            values=["Todas"] + [f"{h:02d}:00" for h in range(9, 24)],
            width=12,
            state="readonly",
        )
        self.combo_hora_hasta.set("Todas")
        self.combo_hora_hasta.grid(row=2, column=3, padx=(0, 10), pady=(5, 0))

        # Botones
        btn_filtros = ttk.Frame(filtros_frame)
        btn_filtros.grid(row=3, column=0, columnspan=4, pady=(10, 0))

        ttk.Button(btn_filtros, text="Buscar", command=self.buscar_reservas).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(
            btn_filtros, text="Limpiar Filtros", command=self.limpiar_filtros
        ).pack(side=tk.LEFT, padx=5)

        # Tabla de resultados
        columns = ("ID", "Cliente", "Cancha", "Fecha", "Hora", "Estado", "Precio")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))

        # Botones de acción
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(
            btn_frame, text="Cancelar Reserva", command=self.cancelar_reserva
        ).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Actualizar", command=self.buscar_reservas).grid(
            row=0, column=1, padx=5
        )

        # Cargar datos iniciales
        self.buscar_reservas()

    def buscar_reservas(self):
        # Limpiar tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            filtros = {}

            if self.entry_dni.get():
                filtros["nombre_cliente"] = self.entry_dni.get()

            if self.combo_estado.get() != "Todos":
                filtros["estado"] = self.combo_estado.get()

            # Filtro de fecha desde
            if self.entry_fecha_desde.get():
                try:
                    fecha_desde = datetime.strptime(
                        self.entry_fecha_desde.get(), "%d/%m/%Y"
                    ).date()
                    filtros["fecha_desde"] = fecha_desde
                except ValueError:
                    messagebox.showerror(
                        "Error", "Formato de fecha desde inválido. Use DD/MM/YYYY"
                    )
                    return

            # Filtro de fecha hasta
            if self.entry_fecha_hasta.get():
                try:
                    fecha_hasta = datetime.strptime(
                        self.entry_fecha_hasta.get(), "%d/%m/%Y"
                    ).date()
                    filtros["fecha_hasta"] = fecha_hasta
                except ValueError:
                    messagebox.showerror(
                        "Error", "Formato de fecha hasta inválido. Use DD/MM/YYYY"
                    )
                    return

            # Filtro de hora desde
            if self.combo_hora_desde.get() != "Todas":
                filtros["hora_desde"] = self.combo_hora_desde.get()

            # Filtro de hora hasta
            if self.combo_hora_hasta.get() != "Todas":
                filtros["hora_hasta"] = self.combo_hora_hasta.get()

            # Usar el generador de reportes para búsqueda avanzada
            from reportes import GeneradorReportes

            reportes = GeneradorReportes()
            resultados = reportes.buscar_reservas_avanzada(filtros)

            for fila in resultados:
                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        fila[0],
                        f"{fila[9]} {fila[10]}",
                        fila[7],
                        fila[3],
                        f"{fila[4]}-{fila[5]}",
                        fila[7],
                        f"${fila[6]:,.2f}",
                    ),
                )

        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar reservas: {e}")

    def limpiar_filtros(self):
        """Limpia todos los filtros y resetea a valores por defecto"""
        self.entry_dni.delete(0, tk.END)
        self.combo_estado.set("Todos")

        # Resetear fechas
        fecha_desde = date.today() - timedelta(days=30)
        self.entry_fecha_desde.delete(0, tk.END)
        self.entry_fecha_desde.insert(0, fecha_desde.strftime("%d/%m/%Y"))

        self.entry_fecha_hasta.delete(0, tk.END)
        self.entry_fecha_hasta.insert(0, date.today().strftime("%d/%m/%Y"))

        # Resetear horas
        self.combo_hora_desde.set("Todas")
        self.combo_hora_hasta.set("Todas")

        # Buscar con filtros limpios
        self.buscar_reservas()

    def cancelar_reserva(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione una reserva para cancelar")
            return

        item = self.tree.item(selection[0])
        id_reserva = item["values"][0]

        if messagebox.askyesno("Confirmar", "¿Está seguro de cancelar esta reserva?"):
            if self.gestor.cancelar_reserva(id_reserva):
                messagebox.showinfo("Éxito", "Reserva cancelada correctamente")
                self.buscar_reservas()
            else:
                messagebox.showerror("Error", "No se pudo cancelar la reserva")


class VentanaReporteCliente:
    def __init__(self, parent, reportes, dni):
        self.reportes = reportes

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Reporte de Cliente")
        self.ventana.geometry("800x600")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_reporte(dni)
        self.crear_reporte(dni)

    def crear_reporte(self, dni):
        frame = ttk.Frame(self.ventana, padding="15")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Obtener datos del reporte
        datos = self.reportes.reporte_reservas_por_cliente(dni)

        if "error" in datos:
            ttk.Label(
                frame, text=datos["error"], foreground="red", font=("Arial", 12, "bold")
            ).grid(row=0, column=0, pady=20)
            return

        cliente = datos["cliente"]
        estadisticas = datos["estadisticas"]
        reservas = datos["reservas"]

        # Información del cliente
        info_frame = ttk.LabelFrame(frame, text="Información del Cliente", padding="10")
        info_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15)
        )

        ttk.Label(
            info_frame,
            text=f"Nombre: {cliente.nombre} {cliente.apellido}",
            font=("Arial", 11, "bold"),
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(info_frame, text=f"DNI: {cliente.dni}").grid(
            row=1, column=0, sticky=tk.W
        )
        ttk.Label(info_frame, text=f"Email: {cliente.email}").grid(
            row=0, column=1, sticky=tk.W, padx=(50, 0)
        )
        ttk.Label(info_frame, text=f"Teléfono: {cliente.telefono}").grid(
            row=1, column=1, sticky=tk.W, padx=(50, 0)
        )

        # Estadísticas
        stats_frame = ttk.LabelFrame(frame, text="Estadísticas", padding="10")
        stats_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15)
        )

        ttk.Label(
            stats_frame,
            text=f"Total de reservas: {estadisticas['total_reservas']}",
            font=("Arial", 10, "bold"),
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stats_frame, text=f"Confirmadas: {estadisticas['confirmadas']}").grid(
            row=0, column=1, sticky=tk.W, padx=(30, 0)
        )
        ttk.Label(stats_frame, text=f"Canceladas: {estadisticas['canceladas']}").grid(
            row=0, column=2, sticky=tk.W, padx=(30, 0)
        )
        ttk.Label(
            stats_frame,
            text=f"Total gastado: ${estadisticas['total_gastado']:,.2f}",
            font=("Arial", 10, "bold"),
            foreground="green",
        ).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))

        # Lista de reservas
        reservas_frame = ttk.LabelFrame(
            frame, text="Historial de Reservas", padding="10"
        )
        reservas_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15)
        )

        columns = ("Fecha", "Cancha", "Horario", "Estado", "Precio")
        tree = ttk.Treeview(reservas_frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        scrollbar = ttk.Scrollbar(
            reservas_frame, orient=tk.VERTICAL, command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Cargar reservas
        for reserva in reservas:
            cancha = self.reportes.gestor.obtener_cancha(reserva.id_cancha)
            cancha_nombre = cancha.nombre if cancha else "Cancha no encontrada"

            tree.insert(
                "",
                tk.END,
                values=(
                    reserva.fecha.strftime("%d/%m/%Y"),
                    cancha_nombre,
                    f"{reserva.hora_inicio.strftime('%H:%M')}-{reserva.hora_fin.strftime('%H:%M')}",
                    reserva.estado,
                    f"${reserva.precio_total:,.2f}",
                ),
            )

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="Cerrar", command=self.ventana.destroy).grid(
            row=0, column=0, padx=10
        )


class VentanaReporteCancha:
    def __init__(self, parent, reportes, gestor):
        self.reportes = reportes
        self.gestor = gestor

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Reporte de Cancha")
        self.ventana.geometry("600x400")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()

        self.crear_formulario()

    def crear_formulario(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(
            frame, text="Reporte de Reservas por Cancha", font=("Arial", 14, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Selección de cancha
        ttk.Label(frame, text="Cancha:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_cancha = ttk.Combobox(frame, width=40, state="readonly")
        self.combo_cancha.grid(row=1, column=1, pady=5, sticky=(tk.W, tk.E))

        # Período
        ttk.Label(frame, text="Fecha desde:").grid(row=2, column=0, sticky=tk.W, pady=5)
        fecha_desde_frame = ttk.Frame(frame)
        fecha_desde_frame.grid(row=2, column=1, sticky=tk.W, pady=5)

        hoy = date.today()
        primer_dia_mes = hoy.replace(day=1)

        self.entry_dia_desde = ttk.Entry(fecha_desde_frame, width=3)
        self.entry_dia_desde.insert(0, str(primer_dia_mes.day))
        self.entry_dia_desde.grid(row=0, column=0)
        ttk.Label(fecha_desde_frame, text="/").grid(row=0, column=1)
        self.entry_mes_desde = ttk.Entry(fecha_desde_frame, width=3)
        self.entry_mes_desde.insert(0, str(primer_dia_mes.month))
        self.entry_mes_desde.grid(row=0, column=2)
        ttk.Label(fecha_desde_frame, text="/").grid(row=0, column=3)
        self.entry_año_desde = ttk.Entry(fecha_desde_frame, width=5)
        self.entry_año_desde.insert(0, str(primer_dia_mes.year))
        self.entry_año_desde.grid(row=0, column=4)

        ttk.Label(frame, text="Fecha hasta:").grid(row=3, column=0, sticky=tk.W, pady=5)
        fecha_hasta_frame = ttk.Frame(frame)
        fecha_hasta_frame.grid(row=3, column=1, sticky=tk.W, pady=5)

        self.entry_dia_hasta = ttk.Entry(fecha_hasta_frame, width=3)
        self.entry_dia_hasta.insert(0, str(hoy.day))
        self.entry_dia_hasta.grid(row=0, column=0)
        ttk.Label(fecha_hasta_frame, text="/").grid(row=0, column=1)
        self.entry_mes_hasta = ttk.Entry(fecha_hasta_frame, width=3)
        self.entry_mes_hasta.insert(0, str(hoy.month))
        self.entry_mes_hasta.grid(row=0, column=2)
        ttk.Label(fecha_hasta_frame, text="/").grid(row=0, column=3)
        self.entry_año_hasta = ttk.Entry(fecha_hasta_frame, width=5)
        self.entry_año_hasta.insert(0, str(hoy.year))
        self.entry_año_hasta.grid(row=0, column=4)

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        ttk.Button(
            btn_frame, text="Generar Reporte", command=self.generar_reporte
        ).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Cancelar", command=self.ventana.destroy).grid(
            row=0, column=1, padx=10
        )

        self.cargar_canchas()

    def cargar_canchas(self):
        canchas = self.gestor.obtener_todas_canchas()
        valores = [f"{c.id_cancha} - {c.nombre} ({c.tipo_deporte})" for c in canchas]
        self.combo_cancha["values"] = valores
        if valores:
            self.combo_cancha.set(valores[0])

    def generar_reporte(self):
        if not self.combo_cancha.get():
            messagebox.showerror("Error", "Debe seleccionar una cancha")
            return

        try:
            id_cancha = int(self.combo_cancha.get().split(" - ")[0])
            fecha_desde = date(
                int(self.entry_año_desde.get()),
                int(self.entry_mes_desde.get()),
                int(self.entry_dia_desde.get()),
            )
            fecha_hasta = date(
                int(self.entry_año_hasta.get()),
                int(self.entry_mes_hasta.get()),
                int(self.entry_dia_hasta.get()),
            )

            VentanaMostrarReporteCancha(
                self.ventana, self.reportes, id_cancha, fecha_desde, fecha_hasta
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error en los datos: {e}")


class VentanaMostrarReporteCancha:
    def __init__(self, parent, reportes, id_cancha, fecha_desde, fecha_hasta):
        self.reportes = reportes

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Reporte de Cancha - Resultados")
        self.ventana.geometry("900x700")
        self.ventana.transient(parent)

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        self.mostrar_reporte(id_cancha, fecha_desde, fecha_hasta)

    def mostrar_reporte(self, id_cancha, fecha_desde, fecha_hasta):
        frame = ttk.Frame(self.ventana, padding="15")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Obtener datos del reporte
        datos = self.reportes.reporte_reservas_por_cancha(
            id_cancha, fecha_desde, fecha_hasta
        )

        if "error" in datos:
            ttk.Label(
                frame, text=datos["error"], foreground="red", font=("Arial", 12, "bold")
            ).grid(row=0, column=0, pady=20)
            return

        cancha = datos["cancha"]
        periodo = datos["periodo"]
        estadisticas = datos["estadisticas"]
        reservas = datos["reservas"]

        # Información de la cancha
        info_frame = ttk.LabelFrame(
            frame, text="Información de la Cancha", padding="10"
        )
        info_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15)
        )

        ttk.Label(
            info_frame, text=f"Cancha: {cancha.nombre}", font=("Arial", 12, "bold")
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(info_frame, text=f"Deporte: {cancha.tipo_deporte}").grid(
            row=1, column=0, sticky=tk.W
        )
        ttk.Label(info_frame, text=f"Precio por hora: ${cancha.precio_hora:,.2f}").grid(
            row=0, column=1, sticky=tk.W, padx=(50, 0)
        )
        ilum = "Sí" if cancha.tiene_iluminacion else "No"
        ttk.Label(info_frame, text=f"Iluminación: {ilum}").grid(
            row=1, column=1, sticky=tk.W, padx=(50, 0)
        )

        # Estadísticas
        stats_frame = ttk.LabelFrame(
            frame, text="Estadísticas del Período", padding="10"
        )
        stats_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15)
        )

        ttk.Label(
            stats_frame,
            text=f"Total reservas: {estadisticas['total_reservas']}",
            font=("Arial", 10, "bold"),
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stats_frame, text=f"Confirmadas: {estadisticas['confirmadas']}").grid(
            row=0, column=1, sticky=tk.W, padx=(30, 0)
        )
        ttk.Label(
            stats_frame, text=f"Total horas: {estadisticas['total_horas']:.1f}"
        ).grid(row=1, column=0, sticky=tk.W)
        ttk.Label(
            stats_frame,
            text=f"Ingresos: ${estadisticas['total_ingresos']:,.2f}",
            foreground="green",
            font=("Arial", 10, "bold"),
        ).grid(row=1, column=1, sticky=tk.W, padx=(30, 0))

        # Lista de reservas
        reservas_frame = ttk.LabelFrame(frame, text="Detalle de Reservas", padding="10")
        reservas_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        columns = ("Fecha", "Cliente", "Horario", "Estado", "Precio")
        tree = ttk.Treeview(reservas_frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(
            reservas_frame, orient=tk.VERTICAL, command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Cargar reservas
        for reserva in reservas:
            cliente = self.reportes.gestor.obtener_cliente(reserva.dni_cliente)
            cliente_nombre = (
                f"{cliente.nombre} {cliente.apellido}"
                if cliente
                else "Cliente no encontrado"
            )

            tree.insert(
                "",
                tk.END,
                values=(
                    reserva.fecha.strftime("%d/%m/%Y"),
                    cliente_nombre,
                    f"{reserva.hora_inicio.strftime('%H:%M')}-{reserva.hora_fin.strftime('%H:%M')}",
                    reserva.estado,
                    f"${reserva.precio_total:,.2f}",
                ),
            )

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)

        ttk.Button(btn_frame, text="Cerrar", command=self.ventana.destroy).grid(
            row=0, column=0, padx=10
        )


class VentanaReporteUtilizacion:
    def __init__(self, parent, reportes):
        self.reportes = reportes

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Canchas Más Utilizadas")
        self.ventana.geometry("900x600")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_reporte()
        self.crear_reporte()

    def crear_reporte(self):
        frame = ttk.Frame(self.ventana, padding="15")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título y controles de período
        titulo_frame = ttk.Frame(frame)
        titulo_frame.grid(
            row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15)
        )

        ttk.Label(
            titulo_frame,
            text="Reporte de Canchas Más Utilizadas",
            font=("Arial", 14, "bold"),
        ).grid(row=0, column=0, columnspan=4, pady=(0, 10))

        # Controles de período
        ttk.Label(titulo_frame, text="Período - Desde:").grid(
            row=1, column=0, sticky=tk.W
        )

        # Fecha desde (último mes por defecto)
        hoy = date.today()
        primer_dia_mes = hoy.replace(day=1)

        fecha_desde_frame = ttk.Frame(titulo_frame)
        fecha_desde_frame.grid(row=1, column=1, sticky=tk.W, padx=5)

        self.entry_dia_desde = ttk.Entry(fecha_desde_frame, width=3)
        self.entry_dia_desde.insert(0, str(primer_dia_mes.day))
        self.entry_dia_desde.grid(row=0, column=0)
        ttk.Label(fecha_desde_frame, text="/").grid(row=0, column=1)
        self.entry_mes_desde = ttk.Entry(fecha_desde_frame, width=3)
        self.entry_mes_desde.insert(0, str(primer_dia_mes.month))
        self.entry_mes_desde.grid(row=0, column=2)
        ttk.Label(fecha_desde_frame, text="/").grid(row=0, column=3)
        self.entry_año_desde = ttk.Entry(fecha_desde_frame, width=5)
        self.entry_año_desde.insert(0, str(primer_dia_mes.year))
        self.entry_año_desde.grid(row=0, column=4)

        ttk.Label(titulo_frame, text="Hasta:").grid(
            row=1, column=2, sticky=tk.W, padx=(20, 5)
        )

        fecha_hasta_frame = ttk.Frame(titulo_frame)
        fecha_hasta_frame.grid(row=1, column=3, sticky=tk.W)

        self.entry_dia_hasta = ttk.Entry(fecha_hasta_frame, width=3)
        self.entry_dia_hasta.insert(0, str(hoy.day))
        self.entry_dia_hasta.grid(row=0, column=0)
        ttk.Label(fecha_hasta_frame, text="/").grid(row=0, column=1)
        self.entry_mes_hasta = ttk.Entry(fecha_hasta_frame, width=3)
        self.entry_mes_hasta.insert(0, str(hoy.month))
        self.entry_mes_hasta.grid(row=0, column=2)
        ttk.Label(fecha_hasta_frame, text="/").grid(row=0, column=3)
        self.entry_año_hasta = ttk.Entry(fecha_hasta_frame, width=5)
        self.entry_año_hasta.insert(0, str(hoy.year))
        self.entry_año_hasta.grid(row=0, column=4)

        # Botón actualizar
        ttk.Button(
            titulo_frame, text="Actualizar", command=self.actualizar_reporte
        ).grid(row=1, column=4, padx=(20, 0))

        # Tabla de resultados
        resultados_frame = ttk.LabelFrame(
            frame, text="Ranking de Utilización", padding="10"
        )
        resultados_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        columns = ("Posición", "Cancha", "Deporte", "Reservas", "Horas", "Ingresos")
        self.tree = ttk.Treeview(
            resultados_frame, columns=columns, show="headings", height=20
        )

        # Configurar columnas
        self.tree.column("Posición", width=80)
        self.tree.column("Cancha", width=200)
        self.tree.column("Deporte", width=120)
        self.tree.column("Reservas", width=80)
        self.tree.column("Horas", width=80)
        self.tree.column("Ingresos", width=120)

        for col in columns:
            self.tree.heading(col, text=col)

        scrollbar = ttk.Scrollbar(
            resultados_frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Cargar datos iniciales
        self.actualizar_reporte()

    def actualizar_reporte(self):
        try:
            fecha_desde = date(
                int(self.entry_año_desde.get()),
                int(self.entry_mes_desde.get()),
                int(self.entry_dia_desde.get()),
            )
            fecha_hasta = date(
                int(self.entry_año_hasta.get()),
                int(self.entry_mes_hasta.get()),
                int(self.entry_dia_hasta.get()),
            )

            # Limpiar tree
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Obtener datos
            canchas_utilizadas = self.reportes.reporte_canchas_mas_utilizadas(
                fecha_desde, fecha_hasta
            )

            # Cargar datos en la tabla
            for i, cancha in enumerate(canchas_utilizadas, 1):
                # Agregar color de fondo según posición
                tag = "top3" if i <= 3 else "normal"

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        f"#{i}",
                        cancha["nombre"],
                        cancha["tipo_deporte"],
                        cancha["total_reservas"],
                        f"{cancha['total_horas']:.1f}h",
                        f"${cancha['total_ingresos']:,.2f}",
                    ),
                    tags=(tag,),
                )

            # Configurar colores
            self.tree.tag_configure("top3", background="#e8f5e8")
            self.tree.tag_configure("normal", background="white")

        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {e}")


class VentanaReporteMensual:
    def __init__(self, parent, reportes, año):
        self.reportes = reportes
        self.año = año

        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Estadísticas Mensuales - {año}")
        self.ventana.geometry("1000x700")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_reporte()
        self.crear_reporte()

    def crear_reporte(self):
        frame = ttk.Frame(self.ventana, padding="15")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(
            frame,
            text=f"Estadísticas de Utilización - Año {self.año}",
            font=("Arial", 16, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Obtener datos
        datos = self.reportes.estadisticas_utilizacion_mensual(self.año)
        estadisticas_mes = datos["estadisticas_por_mes"]
        total_año = datos["total_año"]

        # Resumen anual
        resumen_frame = ttk.LabelFrame(frame, text="Resumen Anual", padding="15")
        resumen_frame.grid(
            row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20)
        )

        ttk.Label(
            resumen_frame,
            text=f"Total de reservas del año: {total_año['reservas']}",
            font=("Arial", 12, "bold"),
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(
            resumen_frame,
            text=f"Total de horas reservadas: {total_año['horas']:.1f}",
            font=("Arial", 12),
        ).grid(row=1, column=0, sticky=tk.W)
        ttk.Label(
            resumen_frame,
            text=f"Ingresos totales: ${total_año['ingresos']:,.2f}",
            font=("Arial", 12, "bold"),
            foreground="green",
        ).grid(row=2, column=0, sticky=tk.W)

        # Tabla mensual
        mensual_frame = ttk.LabelFrame(frame, text="Estadísticas por Mes", padding="10")
        mensual_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S)
        )

        columns = ("Mes", "Reservas", "Horas", "Ingresos", "Promedio/Día")
        tree = ttk.Treeview(mensual_frame, columns=columns, show="headings", height=15)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(mensual_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Cargar datos mensuales
        for mes_num in range(1, 13):
            if mes_num in estadisticas_mes:
                datos_mes = estadisticas_mes[mes_num]
                # Calcular días del mes para promedio
                import calendar

                dias_mes = calendar.monthrange(self.año, mes_num)[1]
                promedio_dia = (
                    datos_mes["total_reservas"] / dias_mes if dias_mes > 0 else 0
                )

                tree.insert(
                    "",
                    tk.END,
                    values=(
                        datos_mes["mes"],
                        datos_mes["total_reservas"],
                        f"{datos_mes['total_horas']:.1f}h",
                        f"${datos_mes['total_ingresos']:,.2f}",
                        f"{promedio_dia:.1f}",
                    ),
                )

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)

        ttk.Button(
            btn_frame, text="Generar Gráfico", command=self.generar_grafico
        ).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Cerrar", command=self.ventana.destroy).grid(
            row=0, column=1, padx=10
        )

    def generar_grafico(self):
        if not MATPLOTLIB_DISPONIBLE:
            messagebox.showwarning(
                "Dependencia faltante",
                "Para generar gráficos necesita instalar matplotlib:\n\npip install matplotlib",
            )
            return

        try:
            # Obtener datos
            datos = self.reportes.estadisticas_utilizacion_mensual(self.año)
            estadisticas_mes = datos["estadisticas_por_mes"]

            # Preparar datos para el gráfico
            meses = []
            reservas = []
            ingresos = []

            nombres_meses = [
                "Ene",
                "Feb",
                "Mar",
                "Abr",
                "May",
                "Jun",
                "Jul",
                "Ago",
                "Sep",
                "Oct",
                "Nov",
                "Dic",
            ]

            for mes_num in range(1, 13):
                meses.append(nombres_meses[mes_num - 1])
                if mes_num in estadisticas_mes:
                    reservas.append(estadisticas_mes[mes_num]["total_reservas"])
                    ingresos.append(estadisticas_mes[mes_num]["total_ingresos"])
                else:
                    reservas.append(0)
                    ingresos.append(0)

            # Crear gráfico con subplots
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
            fig.suptitle(
                f"Estadísticas de Utilización - Año {self.año}",
                fontsize=16,
                fontweight="bold",
            )

            # Gráfico de reservas
            bars1 = ax1.bar(meses, reservas, color="skyblue", alpha=0.7)
            ax1.set_title("Reservas por Mes", fontsize=14)
            ax1.set_ylabel("Cantidad de Reservas", fontsize=12)
            ax1.grid(True, alpha=0.3)

            # Agregar valores en las barras
            for bar, valor in zip(bars1, reservas):
                if valor > 0:
                    ax1.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max(reservas) * 0.01,
                        str(valor),
                        ha="center",
                        va="bottom",
                        fontweight="bold",
                    )

            # Gráfico de ingresos
            bars2 = ax2.bar(meses, ingresos, color="lightgreen", alpha=0.7)
            ax2.set_title("Ingresos por Mes", fontsize=14)
            ax2.set_ylabel("Ingresos ($)", fontsize=12)
            ax2.set_xlabel("Mes", fontsize=12)
            ax2.grid(True, alpha=0.3)

            # Formatear valores en las barras de ingresos
            for bar, valor in zip(bars2, ingresos):
                if valor > 0:
                    ax2.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max(ingresos) * 0.01,
                        f"${valor:,.0f}",
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        fontweight="bold",
                    )

            # Mejorar el diseño
            plt.tight_layout()

            # Configurar ventana del gráfico
            manager = plt.get_current_fig_manager()
            if hasattr(manager, "window"):
                manager.window.wm_title(f"Estadísticas de Utilización - Año {self.año}")

            plt.show()

        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfico: {e}")


class VentanaGestionTorneos:
    """Ventana principal de gestión de torneos"""

    def __init__(self, parent, gestor):
        self.gestor = gestor

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Gestión de Torneos")
        self.ventana.geometry("900x600")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_interfaz()
        self.crear_interfaz()
        self.cargar_torneos()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(frame, text="Gestión de Torneos", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=4, pady=(0, 20)
        )

        # Botones de acción
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=4, pady=(0, 10))

        ttk.Button(btn_frame, text="Nuevo Torneo", command=self.nuevo_torneo).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Ver Equipos", command=self.ver_equipos).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Ver Partidos", command=self.ver_partidos).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Actualizar", command=self.cargar_torneos).pack(
            side=tk.LEFT, padx=5
        )

        # Lista de torneos
        columns = ("ID", "Nombre", "Deporte", "Fecha Inicio", "Equipos", "Estado")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)

        for col in columns:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=50)
            elif col == "Equipos":
                self.tree.column(col, width=80)
            else:
                self.tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=2, column=3, sticky=(tk.N, tk.S))

    def cargar_torneos(self):
        """Carga la lista de torneos"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        torneos = self.gestor.obtener_torneos()
        for torneo in torneos:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    torneo.id_torneo,
                    torneo.nombre,
                    torneo.tipo_deporte,
                    torneo.fecha_inicio.strftime("%d/%m/%Y"),
                    torneo.cantidad_equipos,
                    torneo.estado,
                ),
            )

    def nuevo_torneo(self):
        """Abre ventana para crear un nuevo torneo"""
        VentanaCrearTorneo(self.ventana, self.gestor, self.cargar_torneos)

    def ver_equipos(self):
        """Muestra los equipos del torneo seleccionado"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un torneo")
            return

        item = self.tree.item(selection[0])
        id_torneo = item["values"][0]
        nombre_torneo = item["values"][1]

        VentanaEquiposTorneo(self.ventana, self.gestor, id_torneo, nombre_torneo)

    def ver_partidos(self):
        """Muestra los partidos del torneo seleccionado"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un torneo")
            return

        item = self.tree.item(selection[0])
        id_torneo = item["values"][0]
        nombre_torneo = item["values"][1]

        VentanaPartidosTorneo(self.ventana, self.gestor, id_torneo, nombre_torneo)


class VentanaCrearTorneo:
    """Ventana para crear un nuevo torneo"""

    def __init__(self, parent, gestor, callback):
        self.gestor = gestor
        self.callback = callback

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Nuevo Torneo")
        self.ventana.geometry("650x500")
        self.ventana.transient(parent)
        self.ventana.grab_set()

        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.ventana.grab_set()

        self.crear_formulario()

    def crear_formulario(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Nombre
        ttk.Label(frame, text="Nombre del Torneo:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        self.entry_nombre = ttk.Entry(frame, width=40)
        self.entry_nombre.grid(row=0, column=1, pady=5, columnspan=2)

        # Deporte
        ttk.Label(frame, text="Deporte:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_deporte = ttk.Combobox(
            frame,
            values=["Fútbol", "Básquet", "Tenis", "Volley", "Paddle"],
            width=37,
            state="readonly",
        )
        self.combo_deporte.grid(row=1, column=1, pady=5, columnspan=2)

        # Fecha de inicio
        ttk.Label(frame, text="Fecha de Inicio:").grid(
            row=2, column=0, sticky=tk.W, pady=5
        )
        fecha_frame = ttk.Frame(frame)
        fecha_frame.grid(row=2, column=1, columnspan=2, sticky=tk.W, pady=5)

        hoy = date.today()
        self.entry_dia = ttk.Entry(fecha_frame, width=3)
        self.entry_dia.insert(0, str(hoy.day))
        self.entry_dia.grid(row=0, column=0)
        ttk.Label(fecha_frame, text="/").grid(row=0, column=1)

        self.entry_mes = ttk.Entry(fecha_frame, width=3)
        self.entry_mes.insert(0, str(hoy.month))
        self.entry_mes.grid(row=0, column=2)
        ttk.Label(fecha_frame, text="/").grid(row=0, column=3)

        self.entry_año = ttk.Entry(fecha_frame, width=5)
        self.entry_año.insert(0, str(hoy.year))
        self.entry_año.grid(row=0, column=4)

        # Cantidad de equipos
        ttk.Label(frame, text="Cantidad de Equipos:").grid(
            row=3, column=0, sticky=tk.W, pady=5
        )
        self.spin_equipos = ttk.Spinbox(frame, from_=2, to=32, width=37)
        self.spin_equipos.set(4)
        self.spin_equipos.grid(row=3, column=1, pady=5, columnspan=2)

        # Descripción
        ttk.Label(frame, text="Descripción:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.text_descripcion = tk.Text(frame, width=40, height=5)
        self.text_descripcion.grid(row=4, column=1, pady=5, columnspan=2)

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=3, pady=20)

        ttk.Button(btn_frame, text="Guardar", command=self.guardar).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Cancelar", command=self.ventana.destroy).pack(
            side=tk.LEFT, padx=5
        )

    def guardar(self):
        """Guarda el nuevo torneo"""
        if not self.entry_nombre.get() or not self.combo_deporte.get():
            messagebox.showerror("Error", "Complete los campos obligatorios")
            return

        try:
            from modelos import Torneo

            fecha_inicio = date(
                int(self.entry_año.get()),
                int(self.entry_mes.get()),
                int(self.entry_dia.get()),
            )

            torneo = Torneo(
                0,
                self.entry_nombre.get(),
                self.combo_deporte.get(),
                fecha_inicio,
                int(self.spin_equipos.get()),
                None,
                "En Progreso",
                self.text_descripcion.get("1.0", tk.END).strip(),
            )

            id_torneo = self.gestor.crear_torneo(torneo)
            if id_torneo:
                messagebox.showinfo("Éxito", "Torneo creado correctamente")
                self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo crear el torneo")
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear torneo: {e}")


class VentanaEquiposTorneo:
    """Ventana para gestionar equipos de un torneo"""

    def __init__(self, parent, gestor, id_torneo, nombre_torneo):
        self.gestor = gestor
        self.id_torneo = id_torneo
        self.nombre_torneo = nombre_torneo

        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Equipos - {nombre_torneo}")
        self.ventana.geometry("800x650")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_interfaz()
        self.crear_interfaz()
        self.cargar_equipos()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(
            frame, text=f"Equipos - {self.nombre_torneo}", font=("Arial", 12, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=(0, 10))

        # Botón agregar equipo
        ttk.Button(frame, text="Agregar Equipo", command=self.agregar_equipo).grid(
            row=1, column=0, columnspan=3, pady=(0, 10)
        )

        # Lista de equipos
        columns = ("ID", "Nombre", "Capitán", "Contacto")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=50)
            else:
                self.tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=2, column=2, sticky=(tk.N, tk.S))

    def cargar_equipos(self):
        """Carga la lista de equipos"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        equipos = self.gestor.obtener_equipos_torneo(self.id_torneo)
        for equipo in equipos:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    equipo.id_equipo,
                    equipo.nombre,
                    equipo.capitan,
                    equipo.contacto,
                ),
            )

    def agregar_equipo(self):
        """Abre ventana para agregar un equipo"""
        from modelos import Equipo

        ventana = tk.Toplevel(self.ventana)
        ventana.title("Nuevo Equipo")
        ventana.geometry("550x350")
        ventana.transient(self.ventana)
        ventana.grab_set()

        frame = ttk.Frame(ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E))

        ttk.Label(frame, text="Nombre del Equipo:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        entry_nombre = ttk.Entry(frame, width=30)
        entry_nombre.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Capitán:").grid(row=1, column=0, sticky=tk.W, pady=5)
        entry_capitan = ttk.Entry(frame, width=30)
        entry_capitan.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Contacto:").grid(row=2, column=0, sticky=tk.W, pady=5)
        entry_contacto = ttk.Entry(frame, width=30)
        entry_contacto.grid(row=2, column=1, pady=5)

        def guardar():
            if not entry_nombre.get():
                messagebox.showerror("Error", "El nombre es obligatorio")
                return

            equipo = Equipo(
                0,
                self.id_torneo,
                entry_nombre.get(),
                entry_capitan.get(),
                entry_contacto.get(),
            )

            if self.gestor.agregar_equipo(equipo):
                messagebox.showinfo("Éxito", "Equipo agregado correctamente")
                self.cargar_equipos()
                ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo agregar el equipo")

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="Guardar", command=guardar).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(
            side=tk.LEFT, padx=5
        )


class VentanaPartidosTorneo:
    """Ventana para gestionar partidos de un torneo"""

    def __init__(self, parent, gestor, id_torneo, nombre_torneo):
        self.gestor = gestor
        self.id_torneo = id_torneo
        self.nombre_torneo = nombre_torneo

        self.ventana = tk.Toplevel(parent)
        self.ventana.title(f"Partidos - {nombre_torneo}")
        self.ventana.geometry("800x500")
        self.ventana.transient(parent)


        # Configurar icono
        configurar_icono_ventana(self.ventana)
        self.crear_interfaz()
        self.crear_interfaz()
        self.cargar_partidos()

    def crear_interfaz(self):
        frame = ttk.Frame(self.ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Título
        ttk.Label(
            frame, text=f"Partidos - {self.nombre_torneo}", font=("Arial", 12, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=(0, 10))

        # Botones
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=0, columnspan=3, pady=(0, 10))

        ttk.Button(btn_frame, text="Nuevo Partido", command=self.nuevo_partido).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(
            btn_frame, text="Registrar Resultado", command=self.registrar_resultado
        ).pack(side=tk.LEFT, padx=5)

        # Lista de partidos
        columns = ("ID", "Equipo 1", "Equipo 2", "Fecha", "Hora", "Resultado", "Estado")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=50)
            else:
                self.tree.column(col, width=120)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=2, column=2, sticky=(tk.N, tk.S))

    def cargar_partidos(self):
        """Carga la lista de partidos"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        partidos = self.gestor.obtener_partidos_torneo(self.id_torneo)
        equipos = self.gestor.obtener_equipos_torneo(self.id_torneo)

        # Crear diccionario de equipos para búsqueda rápida
        equipos_dict = {eq.id_equipo: eq.nombre for eq in equipos}

        for partido in partidos:
            eq1_nombre = equipos_dict.get(
                partido.id_equipo1, f"Equipo {partido.id_equipo1}"
            )
            eq2_nombre = equipos_dict.get(
                partido.id_equipo2, f"Equipo {partido.id_equipo2}"
            )

            fecha_str = (
                partido.fecha.strftime("%d/%m/%Y") if partido.fecha else "Por programar"
            )
            hora_str = partido.hora.strftime("%H:%M") if partido.hora else "-"

            if (
                partido.resultado_equipo1 is not None
                and partido.resultado_equipo2 is not None
            ):
                resultado = f"{partido.resultado_equipo1} - {partido.resultado_equipo2}"
            else:
                resultado = "-"

            self.tree.insert(
                "",
                tk.END,
                values=(
                    partido.id_partido,
                    eq1_nombre,
                    eq2_nombre,
                    fecha_str,
                    hora_str,
                    resultado,
                    partido.estado,
                ),
            )

    def nuevo_partido(self):
        """Abre ventana para crear un nuevo partido"""
        messagebox.showinfo(
            "Información",
            "Función de crear partido simplificada.\nSeleccione dos equipos diferentes.",
        )

    def registrar_resultado(self):
        """Registra el resultado de un partido"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Selección", "Seleccione un partido")
            return

        item = self.tree.item(selection[0])
        id_partido = item["values"][0]
        eq1_nombre = item["values"][1]
        eq2_nombre = item["values"][2]

        # Ventana para ingresar resultado
        ventana = tk.Toplevel(self.ventana)
        ventana.title("Registrar Resultado")
        ventana.geometry("350x200")
        ventana.transient(self.ventana)
        ventana.grab_set()

        frame = ttk.Frame(ventana, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E))

        ttk.Label(frame, text=f"{eq1_nombre}:", font=("Arial", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        spin_eq1 = ttk.Spinbox(frame, from_=0, to=100, width=10)
        spin_eq1.set(0)
        spin_eq1.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text=f"{eq2_nombre}:", font=("Arial", 10, "bold")).grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        spin_eq2 = ttk.Spinbox(frame, from_=0, to=100, width=10)
        spin_eq2.set(0)
        spin_eq2.grid(row=1, column=1, pady=5)

        def guardar():
            try:
                resultado_eq1 = int(spin_eq1.get())
                resultado_eq2 = int(spin_eq2.get())

                if self.gestor.actualizar_resultado_partido(
                    id_partido, resultado_eq1, resultado_eq2
                ):
                    messagebox.showinfo("Éxito", "Resultado registrado correctamente")
                    self.cargar_partidos()
                    ventana.destroy()
                else:
                    messagebox.showerror("Error", "No se pudo registrar el resultado")
            except ValueError:
                messagebox.showerror("Error", "Ingrese valores numéricos válidos")

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="Guardar", command=guardar).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(
            side=tk.LEFT, padx=5
        )
