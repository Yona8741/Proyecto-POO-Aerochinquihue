from datetime import date, datetime

from modelo.empleado import Empleado


class Gerente(Empleado):

    def __init__(self, codigo_empleado: str, nombre: str):
        super().__init__(codigo_empleado, nombre)

    def obtener_rol(self) -> str:
        return "Gerente"

    # Autorizar un vuelo extraordinario
    def autorizar_vuelo_extraordinario(self, vuelo) -> bool:

        if vuelo is None:
            raise ValueError("El vuelo no puede ser nulo.")

        if not hasattr(vuelo, "codigo"):
            raise TypeError("El objeto entregado no corresponde a un vuelo válido.")

        return True

    # Autorizar un descuento especial
    def autorizar_descuento_especial(
        self,
        reserva,
        porcentaje: float
    ) -> bool:

        if reserva is None:
            raise ValueError("La reserva no puede ser nula.")

        if not hasattr(reserva, "calcular_total"):
            raise TypeError("El objeto entregado no corresponde a una reserva válida.")

        if isinstance(porcentaje, bool) or not isinstance(porcentaje, (int, float)):
            raise TypeError("El porcentaje debe ser un número.")

        if porcentaje < 0 or porcentaje > 100:
            raise ValueError("El descuento debe estar entre 0 y 100.")

        return True

    # Consultar las ventas realizadas en una fecha
    def consultar_ventas_diarias(self, fecha: date):
        if not isinstance(fecha, (date, datetime)):
            raise TypeError("La fecha debe ser de tipo date o datetime.")

        raise NotImplementedError(
            "La consulta de ventas debe conectarse con el "
            "ControladorAdministracion."
        )

    # Consultar los vuelos que están en servicio
    def consultar_vuelos_en_servicio(self, fecha: date):
        if not isinstance(fecha, (date, datetime)):
            raise TypeError("La fecha debe ser de tipo date o datetime.")

        raise NotImplementedError(
            "La consulta de vuelos debe conectarse con el "
            "ControladorAdministracion."
        )
