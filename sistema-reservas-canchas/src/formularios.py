import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
from datetime import date, time, datetime, timedelta
from typing import Optional, List
from modelos import Cliente, Cancha, Reserva, Torneo, Equipo, ServicioAdicional
import os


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


class FormularioCliente:
    """Formulario moderno para gestionar clientes"""
    
    def __init__(self, parent, gestor, cliente=None, callback=None):
        self.gestor = gestor
        self.cliente = cliente
        self.callback = callback
        self.es_edicion = cliente is not None
        
        # Crear ventana modal
        self.ventana = ttkb.Toplevel(parent)
        self.ventana.title("✏️ Editar Cliente" if self.es_edicion else "➕ Nuevo Cliente")
        self.ventana.geometry("650x500")
        self.ventana.resizable(False, False)
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        # Centrar la ventana
        self.centrar_ventana()
        
        self.crear_formulario()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho = self.ventana.winfo_width()
        alto = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def crear_formulario(self):
        """Crea el formulario de cliente"""
        # Frame principal
        main_frame = ttkb.Frame(self.ventana, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Título
        titulo = "Editar Cliente" if self.es_edicion else "Registrar Nuevo Cliente"
        title_label = ttkb.Label(
            main_frame,
            text=titulo,
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Formulario
        form_frame = ttkb.Frame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # DNI
        ttkb.Label(form_frame, text="DNI *", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.dni_var = tk.StringVar()
        dni_entry = ttkb.Entry(form_frame, textvariable=self.dni_var, width=40)
        dni_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)
        if self.es_edicion:
            dni_entry.config(state="disabled")
        
        # Nombre
        ttkb.Label(form_frame, text="Nombre *", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.nombre_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.nombre_var, width=40).grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Apellido
        ttkb.Label(form_frame, text="Apellido *", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.apellido_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.apellido_var, width=40).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Teléfono
        ttkb.Label(form_frame, text="Teléfono *", font=("Segoe UI", 10, "bold")).grid(row=3, column=0, sticky="w", pady=5)
        self.telefono_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.telefono_var, width=40).grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Email
        ttkb.Label(form_frame, text="Email *", font=("Segoe UI", 10, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.email_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.email_var, width=40).grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Configurar grid
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Si es edición, cargar datos
        if self.es_edicion and self.cliente:
            self.dni_var.set(self.cliente.dni)
            self.nombre_var.set(self.cliente.nombre)
            self.apellido_var.set(self.cliente.apellido)
            self.telefono_var.set(self.cliente.telefono)
            self.email_var.set(self.cliente.email)
        
        # Botones
        button_frame = ttkb.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        ttkb.Button(
            button_frame,
            text="Cancelar",
            command=self.cancelar,
            bootstyle="secondary-outline",
            width=12
        ).pack(side="right", padx=(5, 0))
        
        ttkb.Button(
            button_frame,
            text="Guardar",
            command=self.guardar,
            bootstyle="success",
            width=12
        ).pack(side="right")
        
    def guardar(self):
        """Guarda el cliente"""
        # Validar datos
        if not all([
            self.dni_var.get().strip(),
            self.nombre_var.get().strip(),
            self.apellido_var.get().strip(),
            self.telefono_var.get().strip(),
            self.email_var.get().strip()
        ]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
            
        # Validar formato DNI
        dni = self.dni_var.get().strip()
        if not dni.isdigit() or not (7 <= len(dni) <= 8):
            messagebox.showerror("Error", "El DNI debe tener entre 7 y 8 dígitos")
            return
            
        # Validar email
        email = self.email_var.get().strip()
        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "El email no tiene un formato válido")
            return
            
        # Crear objeto cliente
        cliente = Cliente(
            dni=dni,
            nombre=self.nombre_var.get().strip(),
            apellido=self.apellido_var.get().strip(),
            telefono=self.telefono_var.get().strip(),
            email=email
        )
        
        try:
            if self.es_edicion:
                exito = self.gestor.actualizar_cliente(cliente)
                mensaje = "Cliente actualizado correctamente"
            else:
                exito = self.gestor.agregar_cliente(cliente)
                mensaje = "Cliente registrado correctamente"
                
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar el cliente")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
            
    def cancelar(self):
        """Cancela la operación"""
        self.ventana.destroy()


class FormularioCancha:
    """Formulario moderno para gestionar canchas"""
    
    def __init__(self, parent, gestor, cancha=None, callback=None):
        self.gestor = gestor
        self.cancha = cancha
        self.callback = callback
        self.es_edicion = cancha is not None
        
        # Crear ventana modal
        self.ventana = ttkb.Toplevel(parent)
        self.ventana.title("✏️ Editar Cancha" if self.es_edicion else "➕ Nueva Cancha")
        self.ventana.geometry("650x450")
        self.ventana.resizable(False, False)
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        self.centrar_ventana()
        self.crear_formulario()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho = self.ventana.winfo_width()
        alto = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def crear_formulario(self):
        """Crea el formulario de cancha"""
        # Frame principal
        main_frame = ttkb.Frame(self.ventana, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Título
        titulo = "Editar Cancha" if self.es_edicion else "Registrar Nueva Cancha"
        title_label = ttkb.Label(
            main_frame,
            text=titulo,
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Formulario
        form_frame = ttkb.Frame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # Nombre
        ttkb.Label(form_frame, text="Nombre *", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.nombre_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.nombre_var, width=40).grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Tipo de deporte
        ttkb.Label(form_frame, text="Deporte *", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.deporte_var = tk.StringVar()
        deporte_combo = ttkb.Combobox(
            form_frame, 
            textvariable=self.deporte_var,
            values=["Fútbol", "Básquet", "Tenis", "Paddle", "Volley"],
            state="readonly",
            width=37
        )
        deporte_combo.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Precio por hora
        ttkb.Label(form_frame, text="Precio/Hora *", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.precio_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.precio_var, width=40).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Iluminación
        self.iluminacion_var = tk.BooleanVar()
        ttkb.Checkbutton(
            form_frame,
            text="Tiene iluminación",
            variable=self.iluminacion_var,
            bootstyle="success-round-toggle"
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=10)
        
        # Configurar grid
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Si es edición, cargar datos
        if self.es_edicion and self.cancha:
            self.nombre_var.set(self.cancha.nombre)
            self.deporte_var.set(self.cancha.tipo_deporte)
            self.precio_var.set(str(self.cancha.precio_hora))
            self.iluminacion_var.set(self.cancha.tiene_iluminacion)
        
        # Botones
        button_frame = ttkb.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        ttkb.Button(
            button_frame,
            text="Cancelar",
            command=self.cancelar,
            bootstyle="secondary-outline",
            width=12
        ).pack(side="right", padx=(5, 0))
        
        ttkb.Button(
            button_frame,
            text="Guardar",
            command=self.guardar,
            bootstyle="success",
            width=12
        ).pack(side="right")
        
    def guardar(self):
        """Guarda la cancha"""
        # Validar datos
        if not all([
            self.nombre_var.get().strip(),
            self.deporte_var.get().strip(),
            self.precio_var.get().strip()
        ]):
            messagebox.showerror("Error", "Todos los campos marcados con * son obligatorios")
            return
            
        # Validar precio
        try:
            precio = float(self.precio_var.get().strip())
            if precio <= 0:
                messagebox.showerror("Error", "El precio debe ser mayor a 0")
                return
        except ValueError:
            messagebox.showerror("Error", "El precio debe ser un número válido")
            return
            
        try:
            if self.es_edicion:
                # Actualizar cancha existente
                self.cancha.nombre = self.nombre_var.get().strip()
                self.cancha.tipo_deporte = self.deporte_var.get()
                self.cancha.precio_hora = precio
                self.cancha.tiene_iluminacion = self.iluminacion_var.get()
                exito = self.gestor.actualizar_cancha(self.cancha)
                mensaje = "Cancha actualizada correctamente"
            else:
                # Crear nueva cancha
                exito = self.gestor.agregar_cancha(
                    nombre=self.nombre_var.get().strip(),
                    tipo_deporte=self.deporte_var.get(),
                    precio_hora=precio,
                    tiene_iluminacion=self.iluminacion_var.get()
                )
                mensaje = "Cancha registrada correctamente"
                
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar la cancha")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
            
    def cancelar(self):
        """Cancela la operación"""
        self.ventana.destroy()


class FormularioTorneo:
    """Formulario moderno para gestionar torneos"""
    
    def __init__(self, parent, gestor, torneo=None, callback=None):
        self.gestor = gestor
        self.torneo = torneo
        self.callback = callback
        self.es_edicion = torneo is not None
        
        # Crear ventana modal
        self.ventana = ttkb.Toplevel(parent)
        self.ventana.title("✏️ Editar Torneo" if self.es_edicion else "🏆 Nuevo Torneo")
        self.ventana.geometry("700x550")
        self.ventana.resizable(False, False)
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        self.centrar_ventana()
        self.crear_formulario()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho = self.ventana.winfo_width()
        alto = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def crear_formulario(self):
        """Crea el formulario de torneo"""
        # Frame principal
        main_frame = ttkb.Frame(self.ventana, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Título
        titulo = "Editar Torneo" if self.es_edicion else "Crear Nuevo Torneo"
        title_label = ttkb.Label(
            main_frame,
            text=titulo,
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Formulario
        form_frame = ttkb.Frame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # Nombre
        ttkb.Label(form_frame, text="Nombre del Torneo *", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.nombre_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.nombre_var, width=40).grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Tipo de deporte
        ttkb.Label(form_frame, text="Deporte *", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.deporte_var = tk.StringVar()
        deporte_combo = ttkb.Combobox(
            form_frame, 
            textvariable=self.deporte_var,
            values=["Fútbol", "Básquet", "Tenis", "Paddle", "Volley"],
            state="readonly",
            width=37
        )
        deporte_combo.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Fecha de inicio
        ttkb.Label(form_frame, text="Fecha de Inicio *", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.fecha_inicio_var = tk.StringVar()
        fecha_entry = ttkb.Entry(form_frame, textvariable=self.fecha_inicio_var, width=40)
        fecha_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)
        ttkb.Label(form_frame, text="(Formato: DD/MM/YYYY)", font=("Segoe UI", 8), bootstyle="secondary").grid(row=3, column=1, sticky="w", padx=(10, 0))
        
        # Cantidad de equipos
        ttkb.Label(form_frame, text="Cantidad de Equipos *", font=("Segoe UI", 10, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.cantidad_equipos_var = tk.StringVar()
        equipos_combo = ttkb.Combobox(
            form_frame,
            textvariable=self.cantidad_equipos_var,
            values=["4", "8", "16", "32"],
            state="readonly",
            width=37
        )
        equipos_combo.grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Estado (solo en edición)
        if self.es_edicion:
            ttkb.Label(form_frame, text="Estado", font=("Segoe UI", 10, "bold")).grid(row=5, column=0, sticky="w", pady=5)
            self.estado_var = tk.StringVar()
            estado_combo = ttkb.Combobox(
                form_frame,
                textvariable=self.estado_var,
                values=["En Progreso", "Finalizado", "Cancelado"],
                state="readonly",
                width=37
            )
            estado_combo.grid(row=5, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Descripción
        row_desc = 6 if self.es_edicion else 5
        ttkb.Label(form_frame, text="Descripción", font=("Segoe UI", 10, "bold")).grid(row=row_desc, column=0, sticky="nw", pady=5)
        self.descripcion_text = tk.Text(form_frame, width=40, height=4, wrap=tk.WORD)
        self.descripcion_text.grid(row=row_desc, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Configurar grid
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Si es edición, cargar datos
        if self.es_edicion and self.torneo:
            self.nombre_var.set(self.torneo.nombre)
            self.deporte_var.set(self.torneo.tipo_deporte)
            self.fecha_inicio_var.set(self.torneo.fecha_inicio.strftime("%d/%m/%Y"))
            self.cantidad_equipos_var.set(str(self.torneo.cantidad_equipos))
            if hasattr(self, 'estado_var'):
                self.estado_var.set(self.torneo.estado)
            self.descripcion_text.insert("1.0", self.torneo.descripcion)
        
        # Botones
        button_frame = ttkb.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        ttkb.Button(
            button_frame,
            text="Cancelar",
            command=self.cancelar,
            bootstyle="secondary-outline",
            width=12
        ).pack(side="right", padx=(5, 0))
        
        ttkb.Button(
            button_frame,
            text="Guardar",
            command=self.guardar,
            bootstyle="success",
            width=12
        ).pack(side="right")
        
    def guardar(self):
        """Guarda el torneo"""
        # Validar datos
        if not all([
            self.nombre_var.get().strip(),
            self.deporte_var.get().strip(),
            self.fecha_inicio_var.get().strip(),
            self.cantidad_equipos_var.get().strip()
        ]):
            messagebox.showerror("Error", "Todos los campos marcados con * son obligatorios")
            return
            
        # Validar fecha
        try:
            fecha_str = self.fecha_inicio_var.get().strip()
            fecha_inicio = datetime.strptime(fecha_str, "%d/%m/%Y").date()
        except ValueError:
            messagebox.showerror("Error", "La fecha debe tener el formato DD/MM/YYYY")
            return
            
        # Obtener descripción
        descripcion = self.descripcion_text.get("1.0", tk.END).strip()
        
        try:
            if self.es_edicion:
                # Actualizar torneo existente
                self.torneo.nombre = self.nombre_var.get().strip()
                self.torneo.tipo_deporte = self.deporte_var.get()
                self.torneo.fecha_inicio = fecha_inicio
                self.torneo.cantidad_equipos = int(self.cantidad_equipos_var.get())
                self.torneo.estado = self.estado_var.get() if hasattr(self, 'estado_var') else "En Progreso"
                self.torneo.descripcion = descripcion
                exito = self.gestor.actualizar_torneo(self.torneo)
                mensaje = "Torneo actualizado correctamente"
            else:
                # Crear nuevo torneo
                torneo = Torneo(
                    id_torneo=0,  # Se asignará automáticamente
                    nombre=self.nombre_var.get().strip(),
                    tipo_deporte=self.deporte_var.get(),
                    fecha_inicio=fecha_inicio,
                    cantidad_equipos=int(self.cantidad_equipos_var.get()),
                    estado="En Progreso",
                    descripcion=descripcion
                )
                id_torneo = self.gestor.crear_torneo(torneo)
                exito = id_torneo is not None
                mensaje = "Torneo creado correctamente"
                
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar el torneo")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
            
    def cancelar(self):
        """Cancela la operación"""
        self.ventana.destroy()


class GestorEquipos:
    """Gestor de equipos para torneos"""
    
    def __init__(self, parent, gestor, torneo):
        self.gestor = gestor
        self.torneo = torneo
        
        # Crear ventana
        self.ventana = ttkb.Toplevel(parent)
        self.ventana.title(f"👥 Equipos - {torneo.nombre}")
        self.ventana.geometry("900x650")
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        self.centrar_ventana()
        self.crear_interfaz()
        self.actualizar_lista_equipos()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho = self.ventana.winfo_width()
        alto = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def crear_interfaz(self):
        """Crea la interfaz del gestor de equipos"""
        # Frame principal
        main_frame = ttkb.Frame(self.ventana, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttkb.Label(
            main_frame,
            text=f"Gestión de Equipos - {self.torneo.nombre}",
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Botones
        button_frame = ttkb.Frame(main_frame)
        button_frame.pack(fill="x", pady=(0, 15))
        
        ttkb.Button(
            button_frame,
            text="➕ Agregar Equipo",
            command=self.agregar_equipo,
            bootstyle="success"
        ).pack(side="left", padx=(0, 10))
        
        ttkb.Button(
            button_frame,
            text="✏️ Editar",
            command=self.editar_equipo,
            bootstyle="primary"
        ).pack(side="left", padx=(0, 10))
        
        ttkb.Button(
            button_frame,
            text="🗑️ Eliminar",
            command=self.eliminar_equipo,
            bootstyle="danger"
        ).pack(side="left", padx=(0, 10))
        
        # Lista de equipos
        list_frame = ttkb.Frame(main_frame)
        list_frame.pack(fill="both", expand=True)
        
        self.tree_equipos = ttkb.Treeview(
            list_frame,
            columns=("id", "nombre", "capitan", "contacto"),
            show="headings",
            bootstyle="primary"
        )
        
        self.tree_equipos.heading("id", text="ID")
        self.tree_equipos.heading("nombre", text="Nombre del Equipo")
        self.tree_equipos.heading("capitan", text="Capitán")
        self.tree_equipos.heading("contacto", text="Contacto")
        
        self.tree_equipos.column("id", width=50)
        self.tree_equipos.column("nombre", width=200)
        self.tree_equipos.column("capitan", width=150)
        self.tree_equipos.column("contacto", width=200)
        
        scrollbar = ttkb.Scrollbar(list_frame, orient="vertical", command=self.tree_equipos.yview)
        self.tree_equipos.configure(yscrollcommand=scrollbar.set)
        
        self.tree_equipos.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botón cerrar
        close_button = ttkb.Button(
            main_frame,
            text="Cerrar",
            command=self.ventana.destroy,
            bootstyle="secondary-outline",
            width=12
        )
        close_button.pack(pady=(15, 0))
        
    def actualizar_lista_equipos(self):
        """Actualiza la lista de equipos"""
        # Limpiar lista
        for item in self.tree_equipos.get_children():
            self.tree_equipos.delete(item)
            
        # Obtener equipos
        equipos = self.gestor.obtener_equipos_torneo(self.torneo.id_torneo)
        
        for equipo in equipos:
            self.tree_equipos.insert("", "end", values=(
                equipo.id_equipo,
                equipo.nombre,
                equipo.capitan,
                equipo.contacto
            ))
            
    def agregar_equipo(self):
        """Agrega un nuevo equipo"""
        FormularioEquipo(self.ventana, self.gestor, self.torneo, None, self.actualizar_lista_equipos)
        
    def editar_equipo(self):
        """Edita el equipo seleccionado"""
        seleccion = self.tree_equipos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un equipo para editar")
            return
            
        item = self.tree_equipos.item(seleccion[0])
        id_equipo = item['values'][0]
        
        # Buscar el equipo
        equipos = self.gestor.obtener_equipos_torneo(self.torneo.id_torneo)
        equipo = next((e for e in equipos if e.id_equipo == id_equipo), None)
        
        if equipo:
            FormularioEquipo(self.ventana, self.gestor, self.torneo, equipo, self.actualizar_lista_equipos)
            
    def eliminar_equipo(self):
        """Elimina el equipo seleccionado"""
        seleccion = self.tree_equipos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Debe seleccionar un equipo para eliminar")
            return
            
        item = self.tree_equipos.item(seleccion[0])
        id_equipo = item['values'][0]
        nombre_equipo = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el equipo '{nombre_equipo}'?"):
            if self.gestor.eliminar_equipo(id_equipo):
                messagebox.showinfo("Éxito", "Equipo eliminado correctamente")
                self.actualizar_lista_equipos()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el equipo")


class FormularioEquipo:
    """Formulario para agregar/editar equipos"""
    
    def __init__(self, parent, gestor, torneo, equipo=None, callback=None):
        self.gestor = gestor
        self.torneo = torneo
        self.equipo = equipo
        self.callback = callback
        self.es_edicion = equipo is not None
        
        # Crear ventana modal
        self.ventana = ttkb.Toplevel(parent)
        self.ventana.title("✏️ Editar Equipo" if self.es_edicion else "➕ Nuevo Equipo")
        self.ventana.geometry("600x400")
        self.ventana.resizable(False, False)
        self.ventana.transient(parent)
        self.ventana.grab_set()
        
        # Configurar icono
        configurar_icono_ventana(self.ventana)
        
        self.centrar_ventana()
        self.crear_formulario()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho = self.ventana.winfo_width()
        alto = self.ventana.winfo_height()
        x = (self.ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (alto // 2)
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def crear_formulario(self):
        """Crea el formulario de equipo"""
        # Frame principal
        main_frame = ttkb.Frame(self.ventana, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Título
        titulo = "Editar Equipo" if self.es_edicion else "Agregar Nuevo Equipo"
        title_label = ttkb.Label(
            main_frame,
            text=titulo,
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Formulario
        form_frame = ttkb.Frame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # Nombre del equipo
        ttkb.Label(form_frame, text="Nombre del Equipo *", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.nombre_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.nombre_var, width=35).grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Capitán
        ttkb.Label(form_frame, text="Capitán", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.capitan_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.capitan_var, width=35).grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Contacto
        ttkb.Label(form_frame, text="Contacto", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.contacto_var = tk.StringVar()
        ttkb.Entry(form_frame, textvariable=self.contacto_var, width=35).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=5)
        
        # Configurar grid
        form_frame.grid_columnconfigure(1, weight=1)
        
        # Si es edición, cargar datos
        if self.es_edicion and self.equipo:
            self.nombre_var.set(self.equipo.nombre)
            self.capitan_var.set(self.equipo.capitan)
            self.contacto_var.set(self.equipo.contacto)
        
        # Botones
        button_frame = ttkb.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        ttkb.Button(
            button_frame,
            text="Cancelar",
            command=self.cancelar,
            bootstyle="secondary-outline",
            width=12
        ).pack(side="right", padx=(5, 0))
        
        ttkb.Button(
            button_frame,
            text="Guardar",
            command=self.guardar,
            bootstyle="success",
            width=12
        ).pack(side="right")
        
    def guardar(self):
        """Guarda el equipo"""
        # Validar datos
        if not self.nombre_var.get().strip():
            messagebox.showerror("Error", "El nombre del equipo es obligatorio")
            return
            
        try:
            if self.es_edicion:
                # Actualizar equipo existente
                self.equipo.nombre = self.nombre_var.get().strip()
                self.equipo.capitan = self.capitan_var.get().strip()
                self.equipo.contacto = self.contacto_var.get().strip()
                exito = self.gestor.actualizar_equipo(self.equipo)
                mensaje = "Equipo actualizado correctamente"
            else:
                # Crear nuevo equipo
                equipo = Equipo(
                    id_equipo=0,  # Se asignará automáticamente
                    id_torneo=self.torneo.id_torneo,
                    nombre=self.nombre_var.get().strip(),
                    capitan=self.capitan_var.get().strip(),
                    contacto=self.contacto_var.get().strip()
                )
                id_equipo = self.gestor.agregar_equipo(equipo)
                exito = id_equipo is not None
                mensaje = "Equipo agregado correctamente"
                
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                if self.callback:
                    self.callback()
                self.ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar el equipo")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
            
    def cancelar(self):
        """Cancela la operación"""
        self.ventana.destroy()