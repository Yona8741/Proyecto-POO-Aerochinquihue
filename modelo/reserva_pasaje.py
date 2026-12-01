from decimal import Decimal

from modelo.cliente import Cliente
from modelo.reserva import Reserva
from modelo.vuelo import Vuelo


class ReservaPasaje(Reserva):
    def __init__(self, codigo: str, cliente: Cliente, vuelo: Vuelo, asiento: str) -> None:
        super().__init__(codigo, cliente, vuelo)
        if not isinstance(asiento, str) or not asiento.strip():
            raise ValueError("El asiento no puede estar vacío.")

        self.__asiento = asiento.strip().upper()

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
        vuelo = self.vuelo
        if hasattr(vuelo, "ocupar_asiento") and callable(vuelo.ocupar_asiento):
            vuelo.ocupar_asiento(self.__asiento, self)
        elif hasattr(vuelo, "asientos_ocupados") and isinstance(vuelo.asientos_ocupados, set):
            if self.__asiento in vuelo.asientos_ocupados:
                raise ValueError(f"El asiento {self.__asiento} ya está ocupado.")
            vuelo.asientos_ocupados.add(self.__asiento)

    def _liberar_capacidad(self) -> None:
        vuelo = self.vuelo
        if hasattr(vuelo, "liberar_asiento") and callable(vuelo.liberar_asiento):
            vuelo.liberar_asiento(self.__asiento, self)
        elif hasattr(vuelo, "asientos_ocupados") and isinstance(vuelo.asientos_ocupados, set):
            vuelo.asientos_ocupados.discard(self.__asiento)