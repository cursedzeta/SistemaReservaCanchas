@echo off
echo ============================================================
echo INSTALACION DE DEPENDENCIAS
echo Sistema de Reservas de Canchas con Mercado Pago
echo ============================================================
echo.

echo Instalando dependencias de Python...
pip install mercadopago requests matplotlib

echo.
echo ============================================================
echo CONFIGURACION DE MERCADO PAGO
echo ============================================================
echo.

if not exist config_mp.py (
    echo Creando archivo de configuracion...
    copy config_mp.example.py config_mp.py
    echo.
    echo [IMPORTANTE] Edita el archivo config_mp.py con tu Access Token
    echo 1. Ve a: https://www.mercadopago.com.ar/developers/panel
    echo 2. Crea una app y copia tu Access Token de TEST
    echo 3. Edita config_mp.py y pega tu token
    echo.
) else (
    echo Ya existe config_mp.py - manteniendolo...
)

echo.
echo ============================================================
echo INSTALACION COMPLETADA
echo ============================================================
echo.
echo Para ejecutar el sistema:
echo   python main.py
echo.
echo Para configurar Mercado Pago:
echo   1. Edita config_mp.py
echo   2. Lee README_MERCADOPAGO.md
echo.
pause
