
from datetime import date, datetime
from math import isfinite

from modelo.empleado import Empleado


class Gerente(Empleado):

    def __init__(self, codigo_empleado: str, nombre: str):
        super().__init__(codigo_empleado, nombre)

    def obtener_rol(self) -> str:
        return "Gerente"

    def autorizar_vuelo_extraordinario(self, vuelo) -> bool:
        if vuelo is None:
            raise ValueError("El vuelo no puede ser nulo.")

        if not hasattr(vuelo, "codigo"):
            raise TypeError("El objeto entregado no corresponde a un vuelo válido.")

        return True

    def autorizar_descuento_especial(
        self,
        reserva,
        porcentaje: float
    ) -> bool:

        if reserva is None:
            raise ValueError("La reserva no puede ser nula.")

        if not callable(getattr(reserva, "calcular_precio_final", None)):
            raise TypeError("El objeto entregado no corresponde a una reserva válida.")

        if isinstance(porcentaje, bool) or not isinstance(porcentaje, (int, float)):
            raise TypeError("El porcentaje debe ser un número.")

        if not isfinite(porcentaje) or porcentaje <= 0 or porcentaje > 100:
            raise ValueError("El descuento debe ser mayor que 0 y no superar el 100%.")

        return True

    def autorizar_anulacion_venta(self, codigo: str, motivo: str) -> bool:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de venta no puede estar vacío.")

        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError("El motivo de anulación no puede estar vacío.")

        return True

    def autorizar_estado_emergencia(self, activo: bool) -> bool:
        if not isinstance(activo, bool):
            raise TypeError("El estado de emergencia debe ser True o False.")

        return True

    def consultar_ventas_diarias(self, fecha: date, controlador):
        if not isinstance(fecha, (date, datetime)):
            raise TypeError("La fecha debe ser de tipo date o datetime.")

        if controlador is None or not callable(
            getattr(controlador, "ventas_diarias", None)
        ):
            raise TypeError("Se necesita un controlador de administración válido.")

        if isinstance(fecha, datetime):
            fecha = fecha.date()

        return controlador.ventas_diarias(fecha)

    def consultar_vuelos_en_servicio(self, fecha: date, controlador):
        if not isinstance(fecha, (date, datetime)):
            raise TypeError("La fecha debe ser de tipo date o datetime.")

        if controlador is None or not callable(
            getattr(controlador, "vuelos_en_servicio", None)
        ):
            raise TypeError("Se necesita un controlador de administración válido.")

        if isinstance(fecha, datetime):
            fecha = fecha.date()

        return controlador.vuelos_en_servicio(fecha)
