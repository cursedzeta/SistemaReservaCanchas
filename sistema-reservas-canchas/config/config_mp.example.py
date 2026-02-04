"""
Configuración de Mercado Pago - EJEMPLO
COPIA ESTE ARCHIVO A config_mp.py Y CONFIGURA TUS CREDENCIALES
"""

# Para obtener tu Access Token:
# 1. Ingresa a https://www.mercadopago.com.ar/developers/panel
# 2. Crea una aplicación o selecciona una existente
# 3. Ve a "Credenciales" y copia tu Access Token
# 4. Para pruebas usa el Access Token de TEST
# 5. Para producción usa el Access Token de PRODUCTION

# REEMPLAZA ESTE VALOR CON TU ACCESS TOKEN
MP_ACCESS_TOKEN = "TEST-tu-access-token-aqui"

# Si el token está vacío o es el de ejemplo, la integración con MP estará deshabilitada
MP_ENABLED = (
    MP_ACCESS_TOKEN != "TEST-tu-access-token-aqui" and MP_ACCESS_TOKEN.strip() != ""
)
