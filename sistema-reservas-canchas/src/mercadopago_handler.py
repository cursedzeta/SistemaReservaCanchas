"""
Módulo para manejar la integración con Mercado Pago
"""

import mercadopago
import webbrowser
import time
from datetime import datetime
import qrcode
from PIL import Image, ImageTk
import io


class MercadoPagoHandler:
    def __init__(self, access_token):
        """
        Inicializa el handler de Mercado Pago

        Args:
            access_token: Token de acceso de Mercado Pago
        """
        self.sdk = mercadopago.SDK(access_token)

    def crear_preferencia_pago(self, reserva_data):
        """
        Crea una preferencia de pago en Mercado Pago

        Args:
            reserva_data: Diccionario con datos de la reserva
                {
                    'titulo': str,
                    'descripcion': str,
                    'precio': float,
                    'cantidad': int,
                    'id_reserva': int (opcional)
                }

        Returns:
            dict: Respuesta con init_point (URL de pago) y preference_id
        """
        preference_data = {
            "items": [
                {
                    "title": reserva_data["titulo"],
                    "description": reserva_data.get("descripcion", ""),
                    "quantity": reserva_data.get("cantidad", 1),
                    "currency_id": "ARS",
                    "unit_price": float(reserva_data["precio"]),
                }
            ],
            "external_reference": str(reserva_data.get("id_reserva", "")),
        }

        try:
            preference_response = self.sdk.preference().create(preference_data)

            # Verificar si la respuesta fue exitosa
            if preference_response["status"] not in [200, 201]:
                error_msg = preference_response.get("response", {}).get(
                    "message", "Error desconocido"
                )
                return {"success": False, "error": f"Error de API: {error_msg}"}

            preference = preference_response["response"]

            # Verificar que tenga init_point
            if "init_point" not in preference:
                return {
                    "success": False,
                    "error": f"Respuesta sin init_point. Keys disponibles: {list(preference.keys())}",
                }

            return {
                "success": True,
                "init_point": preference["init_point"],  # URL para abrir en navegador
                "preference_id": preference["id"],
                "sandbox_init_point": preference.get(
                    "sandbox_init_point", preference["init_point"]
                ),
            }
        except KeyError as e:
            return {"success": False, "error": f"Campo faltante en respuesta: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Error al crear preferencia: {str(e)}"}

    def abrir_pago_navegador(self, init_point):
        """
        Abre el link de pago en el navegador predeterminado

        Args:
            init_point: URL de pago de Mercado Pago
        """
        webbrowser.open(init_point)

    def generar_qr_pago(self, init_point, tamaño=(300, 300)):
        """
        Genera un código QR para el link de pago

        Args:
            init_point: URL de pago de Mercado Pago
            tamaño: Tupla con el tamaño del QR (ancho, alto)

        Returns:
            PIL.Image: Imagen del código QR
        """
        try:
            # Crear el código QR
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(init_point)
            qr.make(fit=True)

            # Crear imagen del QR
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Redimensionar si es necesario
            if tamaño:
                img = img.resize(tamaño, Image.Resampling.LANCZOS)
                
            return img
        except Exception as e:
            print(f"Error al generar QR: {e}")
            return None

    def generar_qr_para_tkinter(self, init_point, tamaño=(300, 300)):
        """
        Genera un código QR compatible con Tkinter

        Args:
            init_point: URL de pago de Mercado Pago
            tamaño: Tupla con el tamaño del QR (ancho, alto)

        Returns:
            ImageTk.PhotoImage: Imagen del QR para usar en Tkinter
        """
        try:
            img = self.generar_qr_pago(init_point, tamaño)
            if img:
                return ImageTk.PhotoImage(img)
            return None
        except Exception as e:
            print(f"Error al convertir QR para Tkinter: {e}")
            return None

    def verificar_estado_pago(self, payment_id):
        """
        Verifica el estado de un pago

        Args:
            payment_id: ID del pago a verificar

        Returns:
            dict: Estado del pago
        """
        try:
            payment_info = self.sdk.payment().get(payment_id)
            if payment_info["status"] == 200:
                payment = payment_info["response"]
                return {
                    "success": True,
                    "status": payment["status"],  # approved, pending, rejected, etc.
                    "status_detail": payment.get("status_detail", ""),
                    "external_reference": payment.get("external_reference", ""),
                }
            else:
                return {
                    "success": False,
                    "error": "No se pudo obtener información del pago",
                }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def obtener_info_preferencia(self, preference_id):
        """
        Obtiene información de una preferencia de pago

        Args:
            preference_id: ID de la preferencia

        Returns:
            dict: Información de la preferencia
        """
        try:
            preference_info = self.sdk.preference().get(preference_id)
            if preference_info["status"] == 200:
                return {"success": True, "data": preference_info["response"]}
            else:
                return {"success": False, "error": "No se pudo obtener la preferencia"}
        except Exception as e:
            return {"success": False, "error": str(e)}
