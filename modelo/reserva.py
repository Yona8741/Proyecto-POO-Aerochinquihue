from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP

from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.vuelo import Vuelo


class Reserva(ABC):
    DESCUENTO_FRECUENTE = Decimal("0.10")
    DESCUENTO_EMERGENCIA = Decimal("0.20")

    def __init__(self, codigo: str, cliente: Cliente, vuelo: Vuelo) -> None:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de reserva no puede estar vacío.")
        if not isinstance(cliente, Cliente):
            raise TypeError("cliente debe ser una instancia de Cliente.")
        if not isinstance(vuelo, Vuelo):
            raise TypeError("vuelo debe ser una instancia de Vuelo.")

        self.__codigo = codigo.strip()
        self.__cliente = cliente
        self.__vuelo = vuelo
        self.__estado = EstadoReserva.PENDIENTE
        self.__precio_congelado: Decimal | None = None

    @property
    def codigo(self) -> str:
        return self.__codigo

    @property
    def cliente(self) -> Cliente:
        return self.__cliente

    @property
    def vuelo(self) -> Vuelo:
        return self.__vuelo

    @property
    def estado(self) -> EstadoReserva:
        return self.__estado

    @property
    def precio_congelado(self) -> Decimal | None:
        return self.__precio_congelado

    def _redondear_clp(self, monto: Decimal) -> Decimal:
        if not isinstance(monto, Decimal):
            monto = Decimal(str(monto))
        return monto.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    def obtener_porcentaje_descuento(self) -> Decimal:
        mayor_descuento = Decimal("0")

        if self.__cliente.es_cliente_frecuente():
            if self.DESCUENTO_FRECUENTE > mayor_descuento:
                mayor_descuento = self.DESCUENTO_FRECUENTE

        if self.__cliente.es_personal_emergencias:
            if self.DESCUENTO_EMERGENCIA > mayor_descuento:
                mayor_descuento = self.DESCUENTO_EMERGENCIA

        return mayor_descuento

    @abstractmethod
    def calcular_precio_base(self) -> Decimal:
        pass

    @abstractmethod
    def _ocupar_capacidad(self) -> None:
        pass

    @abstractmethod
    def _liberar_capacidad(self) -> None:
        pass

    def calcular_precio_final(self) -> Decimal:
        if self.__estado == EstadoReserva.CONFIRMADA and self.__precio_congelado is not None:
            return self.__precio_congelado

        base = self._redondear_clp(self.calcular_precio_base())
        descuento = self.obtener_porcentaje_descuento()
        con_descuento = base * (Decimal("1") - descuento)
        return self._redondear_clp(con_descuento)

    def confirmar(self) -> None:
        if self.__estado == EstadoReserva.CONFIRMADA:
            raise ValueError("La reserva ya está confirmada.")
        if self.__estado == EstadoReserva.CANCELADA:
            raise ValueError("No se puede confirmar una reserva cancelada.")

        precio = self.calcular_precio_final()
        self._ocupar_capacidad()
        if not self.__vuelo.agregar_reserva(self):
            self._liberar_capacidad()
            raise ValueError("No fue posible asociar la reserva con el vuelo.")
        self.__precio_congelado = precio
        self.__estado = EstadoReserva.CONFIRMADA

    def cancelar(self) -> None:
        if self.__estado == EstadoReserva.CANCELADA:
            raise ValueError("La reserva ya está cancelada.")

        if self.__estado == EstadoReserva.CONFIRMADA:
            self._liberar_capacidad()

        self.__estado = EstadoReserva.CANCELADA
