from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP

from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.vuelo import Vuelo


class Reserva(ABC):
    DESCUENTO_FRECUENTE = Decimal("0.10")
    DESCUENTO_EMERGENCIA = Decimal("1")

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
        self.__descuento_especial = Decimal("0")
        self.__estado_emergencia = False
        self.__descuento_congelado: Decimal | None = None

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

    @property
    def descuento_especial(self) -> Decimal:
        return self.__descuento_especial
    @property
    def estado_emergencia(self) -> bool:
        return self.__estado_emergencia
    def establecer_descuento_especial(self, porcentaje: Decimal) -> None:
        if self.__estado != EstadoReserva.PENDIENTE:
            raise ValueError("El descuento solo puede modificarse antes de confirmar.")
        porcentaje = Decimal(str(porcentaje))
        if not porcentaje.is_finite() or not Decimal("0") <= porcentaje <= Decimal("100"):
            raise ValueError("El descuento debe estar entre 0 y 100%.")
        self.__descuento_especial = porcentaje / Decimal("100")
    def establecer_emergencia(self, activo: bool) -> None:
        if not isinstance(activo, bool):
            raise TypeError("El estado de emergencia debe ser booleano.")
        if self.__estado == EstadoReserva.PENDIENTE:
            self.__estado_emergencia = activo
    def restaurar_precio(self, precio: Decimal | None, descuento: Decimal | None = None) -> None:
        if self.__estado == EstadoReserva.PENDIENTE or (precio is None and self.__estado == EstadoReserva.CONFIRMADA):
            raise ValueError("Precio histórico incompatible con el estado.")
        if precio is not None and (not precio.is_finite() or precio < 0 or precio != precio.to_integral_value()):
            raise ValueError("Precio histórico inválido.")
        if descuento is not None and (not descuento.is_finite() or not Decimal("0") <= descuento <= Decimal("1")):
            raise ValueError("Descuento histórico inválido.")
        self.__precio_congelado = precio
        self.__descuento_congelado = descuento
    def calcular_total(self) -> int:
        return int(self.calcular_precio_final())
    def obtener_porcentaje_descuento(self) -> Decimal:
        if self.__descuento_congelado is not None:
            return self.__descuento_congelado
        mayor_descuento = self.__descuento_especial

        if self.__cliente.es_cliente_frecuente():
            if self.DESCUENTO_FRECUENTE > mayor_descuento:
                mayor_descuento = self.DESCUENTO_FRECUENTE

        from modelo.reserva_pasaje import ReservaPasaje
        if self.__estado_emergencia and isinstance(self, ReservaPasaje) and self.__cliente.es_personal_emergencias:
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
        if self.__precio_congelado is not None:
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
        self.__descuento_congelado = self.obtener_porcentaje_descuento()
        self.__estado = EstadoReserva.CONFIRMADA

    def cancelar(self) -> None:
        if self.__estado == EstadoReserva.CANCELADA:
            raise ValueError("La reserva ya está cancelada.")

        if self.__estado == EstadoReserva.CONFIRMADA:
            if not self.__vuelo.acepta_reservas():
                raise ValueError("No se puede cancelar una reserva confirmada después de iniciar el vuelo.")
            self._liberar_capacidad()

        self.__estado = EstadoReserva.CANCELADA
