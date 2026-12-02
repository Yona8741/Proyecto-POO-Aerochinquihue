
from datetime import date, datetime

from modelo.gerente import Gerente
from modelo.venta import Venta
from modelo.estado_vuelo import EstadoVuelo


class ControladorAdministracion:

    def __init__(self, sistema, ventas: list[Venta] | None = None):
        if sistema is None:
            raise ValueError("El sistema no puede ser nulo.")

        if not hasattr(sistema, "consultar_vuelos"):
            raise TypeError("El objeto debe ser un SistemaAeroChinquihue válido.")

        if ventas is not None:
            if not isinstance(ventas, list):
                raise TypeError("Las ventas deben almacenarse en una lista.")

            if not all(isinstance(venta, Venta) for venta in ventas):
                raise TypeError("La lista contiene objetos que no son ventas.")

        self.__sistema = sistema

        # Se conserva la lista compartida, sin modificar sistema.py.
        self.__ventas = ventas if ventas is not None else []

    def ventas_diarias(self, fecha: date) -> list[Venta]:
        """Devuelve las ventas realizadas durante una fecha."""

        if not isinstance(fecha, date):
            raise TypeError("La fecha debe ser de tipo date.")

        resultado = []

        for venta in self.__ventas:
            if venta.fecha_venta.date() == fecha:
                resultado.append(venta)

        return resultado

    def total_ventas_diarias(self, fecha: date) -> int:
        """Calcula el monto total de las ventas de una fecha."""

        ventas = self.ventas_diarias(fecha)

        total = 0

        for venta in ventas:
            total += venta.obtener_monto()

        return total

    def vuelos_en_servicio(self, fecha: date) -> list:
        """Consulta los vuelos que están en servicio en una fecha."""

        if not isinstance(fecha, date):
            raise TypeError("La fecha debe ser de tipo date.")

        vuelos = self.__sistema.consultar_vuelos(fecha)

        resultado = []

        for vuelo in vuelos:
            if vuelo.estado == EstadoVuelo.EN_SERVICIO:
                resultado.append(vuelo)

        return resultado

    def autorizar_vuelo_extraordinario(
        self,
        vuelo,
        gerente: Gerente
    ) -> bool:
        """Comprueba la autorización del gerente para un vuelo."""

        if not isinstance(gerente, Gerente):
            raise TypeError("Se necesita un objeto Gerente.")

        return gerente.autorizar_vuelo_extraordinario(vuelo)

    def anular_venta(
        self,
        codigo: str,
        gerente: Gerente,
        motivo: str
    ) -> bool:
        """Pendiente de implementar cuando exista el mecanismo
        de anulación que conserve el historial de ventas."""

        raise NotImplementedError(
            "Falta definir el estado de anulación y el motivo "
            "en el modelo de ventas."
        )

    def aplicar_descuento_especial(
        self,
        reserva,
        gerente: Gerente,
        porcentaje: float
    ) -> bool:
        """Pendiente de integración con el modelo Reserva."""

        raise NotImplementedError(
            "Se necesita integrar el método de aplicación "
            "del descuento en la clase Reserva."
        )

    def establecer_estado_emergencia(
        self,
        activo: bool,
        gerente: Gerente
    ) -> bool:
        """Pendiente de definir dónde se almacenará el estado
        de emergencia sin modificar SistemaAeroChinquihue."""

        raise NotImplementedError(
            "Se necesita definir el almacenamiento del estado "
            "de emergencia."
        )
