#!/usr/bin/env python3
"""
Sistema de Reservas de Canchas Deportivas
Curso: DAO - 4K3

Aplicación de gestión completa que incluye:
- Interfaz de usuario desktop con Tkinter
- Base de datos relacional SQLite
- Operaciones CRUD completas
- Validaciones de datos y consistencia
- Transacciones de reservas
- Generación de reportes y estadísticas
"""

import sys
import os

# Agregar las carpetas al path para que Python pueda encontrar los módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "config"))

from interfaz_moderna import VentanaPrincipal
from base_datos import BaseDatos
from gestor_reservas import GestorReservas
import tkinter as tk
from tkinter import messagebox


def inicializar_aplicacion():
    """Inicializa la base de datos y verifica que todo esté funcionando correctamente"""
    try:
        print("Inicializando sistema...")

        # Crear instancia de base de datos
        bd = BaseDatos()
        print("✓ Base de datos inicializada correctamente")

        # Verificar conexión
        with bd.obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM canchas")
            num_canchas = cursor.fetchone()[0]
            print(f"✓ Canchas disponibles: {num_canchas}")

            cursor.execute("SELECT COUNT(*) FROM clientes")
            num_clientes = cursor.fetchone()[0]
            print(f"✓ Clientes registrados: {num_clientes}")

        print("✓ Sistema listo para usar")
        return True

    except Exception as e:
        print(f"✗ Error al inicializar la aplicación: {e}")
        return False


def main():
    """Función principal de la aplicación"""
    print("=" * 60)
    print("SISTEMA DE RESERVAS DE CANCHAS DEPORTIVAS")
    print("=" * 60)

    # Inicializar aplicación
    if not inicializar_aplicacion():
        input("\nPresione Enter para salir...")
        return

    print("\nIniciando interfaz gráfica...")

    try:
        # Crear ventana principal
        app = VentanaPrincipal()

        # Ejecutar aplicación
        app.ejecutar()

    except Exception as e:
        print(f"Error al ejecutar la aplicación: {e}")
        messagebox.showerror("Error Fatal", f"Error al ejecutar la aplicación:\n{e}")

    print("\nAplicación cerrada correctamente")


if __name__ == "__main__":
    main()
