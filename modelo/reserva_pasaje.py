from decimal import Decimal

from modelo.cliente import Cliente
from modelo.reserva import Reserva
from modelo.vuelo import Vuelo


class ReservaPasaje(Reserva):
    def __init__(self, codigo: str, cliente: Cliente, vuelo: Vuelo, asiento: str) -> None:
        super().__init__(codigo, cliente, vuelo)
        if not isinstance(asiento, str) or not asiento.strip():
            raise ValueError("El asiento no puede estar vacío.")

        asiento = asiento.strip()
        if not asiento.isascii() or not asiento.isdigit() or not 1 <= int(asiento) <= vuelo.avion.capacidad_pasajeros:
            raise ValueError("El asiento debe ser un número válido de la aeronave.")
        self.__asiento = str(int(asiento))

    @property
    def asiento(self) -> str:
        return self.__asiento

    def calcular_precio_base(self) -> Decimal:
        destino = self.vuelo.destino
        if hasattr(destino, "obtener_precio_pasaje"):
            precio = destino.obtener_precio_pasaje()
        else:
            precio = destino.precio_pasaje_clp

        if not isinstance(precio, Decimal):
            precio = Decimal(str(precio))

        return self._redondear_clp(precio)

    def _ocupar_capacidad(self) -> None:
        self.vuelo.ocupar_asiento(self.__asiento, self)
    def _liberar_capacidad(self) -> None:
        self.vuelo.liberar_asiento(self.__asiento, self)
