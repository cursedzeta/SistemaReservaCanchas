# Sistema de Reservas de Canchas

Aplicación de escritorio para gestionar reservas de canchas, clientes y pagos (incluyendo integración con Mercado Pago).

## Requisitos previos

Asegúrate de tener instalado:

- Python 3.9 o superior  
- `pip` (gestor de paquetes de Python)  
- Git (solo si quieres clonar el proyecto desde GitHub)  

Opcional / recomendado:

- Entorno virtual de Python (`venv`) para aislar las dependencias.  
- Cuenta de Mercado Pago y credenciales configuradas en `config/config_mp.py` (puedes tomar como referencia `config/config_mp.example.py`).

## Instalación

1. **Clonar el repositorio**

   ```bash
   git clone https://github.com/<tu-usuario>/<tu-repo>.git
   cd <tu-repo>
   ```

   > Si ya tienes el proyecto en tu PC, solo ingresa a la carpeta donde está `main.py`.

2. **(Opcional) Crear y activar un entorno virtual**

   En Windows:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   En Linux / macOS:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Instalar dependencias**

   ```bash
   pip install -r requirements.txt
   ```

## Configuración (Mercado Pago)

Si vas a usar la integración con Mercado Pago:

1. Abre el archivo de ejemplo:

   - `config/config_mp.example.py`

2. Crea (o edita) el archivo:

   - `config/config_mp.py`

3. Completa las credenciales que te provee Mercado Pago (access token, public key, etc.), siguiendo el formato del archivo de ejemplo.

## Ejecución del proyecto

Desde la carpeta raíz del proyecto (donde está `main.py`), ejecuta:

```bash
python main.py
```

En algunos sistemas puede ser:

```bash
python3 main.py
```

Esto abrirá la interfaz gráfica del sistema de reservas.

## Estructura del proyecto

- `main.py`: Punto de entrada de la aplicación.
- `requirements.txt`: Lista de dependencias de Python.
- `config/`: Archivos de configuración (ej. integración con Mercado Pago).
- `scripts/`: Scripts auxiliares (por ejemplo, instalación o carga inicial de datos).
- `src/`:
  - `base_datos.py`: Manejo de la base de datos.
  - `modelos.py`: Modelos de datos (entidades del sistema).
  - `formularios.py`: Formularios de la interfaz.
  - `interfaz.py` / `interfaz_moderna.py`: Interfaz gráfica de usuario.
  - `gestor_reservas.py`: Lógica principal de gestión de reservas.
  - `mercadopago_handler.py`: Integración con Mercado Pago.
  - `reportes.py` / `reportes_modernos.py`: Generación de reportes.

## Tecnologías utilizadas

- **Lenguaje:** Python 3  
- **Gestor de paquetes:** pip  
- **Entorno recomendado:** Virtualenv (`venv`)  
- **Base de datos:** (definida en `src/base_datos.py`, usualmente SQLite u otra base soportada por Python)  
- **Integración de pagos:** API de Mercado Pago

## Notas

- Se recomienda ejecutar el proyecto en un entorno virtual para evitar conflictos de dependencias con otros proyectos.  
- Si tienes problemas al ejecutar `python main.py`, prueba con `python3 main.py` o verifica que Python 3 esté correctamente agregado al PATH del sistema.
