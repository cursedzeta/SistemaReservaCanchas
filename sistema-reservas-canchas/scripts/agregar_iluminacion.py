"""
Script para agregar el servicio de Iluminación a la base de datos.
Este servicio reemplaza la característica de iluminación que antes estaba en las canchas.
"""

import sqlite3
import os


def agregar_servicio_iluminacion():
    """Agrega el servicio de Iluminación a la tabla servicios_adicionales"""
    ruta_bd = os.path.join(os.path.dirname(__file__), "reservas_canchas.db")
    
    with sqlite3.connect(ruta_bd) as conn:
        cursor = conn.cursor()
        
        # Verificar si el servicio ya existe
        cursor.execute(
            "SELECT COUNT(*) FROM servicios_adicionales WHERE nombre = 'Iluminación'"
        )
        
        if cursor.fetchone()[0] == 0:
            # Insertar el servicio de iluminación
            cursor.execute(
                """
                INSERT INTO servicios_adicionales (nombre, descripcion, precio, tipo_deporte)
                VALUES (?, ?, ?, ?)
                """,
                (
                    "Iluminación",
                    "Iluminación nocturna de la cancha para horarios de 18:00 en adelante",
                    1500.0,  # Precio por hora de iluminación
                    None  # Aplica para todos los deportes
                )
            )
            conn.commit()
            print("✅ Servicio de Iluminación agregado exitosamente")
            print("   - Nombre: Iluminación")
            print("   - Descripción: Iluminación nocturna de la cancha")
            print("   - Precio: $1500.00 por hora")
            print("   - Tipo: Aplica a todos los deportes")
        else:
            print("⚠️  El servicio de Iluminación ya existe en la base de datos")
        
        # Mostrar todos los servicios actuales
        print("\n📋 Servicios adicionales disponibles:")
        cursor.execute(
            """
            SELECT id_servicio, nombre, descripcion, precio, 
                   COALESCE(tipo_deporte, 'Todos los deportes') as tipo
            FROM servicios_adicionales
            ORDER BY tipo_deporte, nombre
            """
        )
        
        for servicio in cursor.fetchall():
            print(f"   [{servicio[0]}] {servicio[1]} - ${servicio[3]:.2f} ({servicio[4]})")


if __name__ == "__main__":
    print("🔧 Actualizando base de datos...")
    print("=" * 60)
    agregar_servicio_iluminacion()
    print("=" * 60)
    print("✅ Actualización completada")
    print("\nAhora puedes ejecutar el sistema con: python main.py")
