from decimal import Decimal, ROUND_HALF_UP

from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.reserva import Reserva
from modelo.reserva_encomienda import ReservaEncomienda
from modelo.reserva_pasaje import ReservaPasaje
from modelo.vuelo import Vuelo


class GestorReservas:
    def __init__(self) -> None:
        self.__clientes: dict[str, Cliente] = {}
        self.__reservas: dict[str, Reserva] = {}

    def _redondear_clp(self, monto: Decimal) -> Decimal:
        if not isinstance(monto, Decimal):
            monto = Decimal(str(monto))
        return monto.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    def registrar_cliente(self, cliente: Cliente) -> None:
        if not isinstance(cliente, Cliente):
            raise TypeError("cliente debe ser una instancia de Cliente.")
        if cliente.rut in self.__clientes:
            raise ValueError(f"Ya existe un cliente registrado con el RUT {cliente.rut}.")
        self.__clientes[cliente.rut] = cliente

    def buscar_cliente(self, rut: str) -> Cliente | None:
        if not isinstance(rut, str) or not rut.strip():
            return None
        return self.__clientes.get(rut.strip())

    def listar_clientes(self) -> list[Cliente]:
        return list(self.__clientes.values())

    def crear_reserva_pasaje(
        self,
        codigo: str,
        rut_cliente: str,
        vuelo: Vuelo,
        asiento: str,
        confirmar_inmediatamente: bool = False,
    ) -> ReservaPasaje:
        cliente = self.__obtener_cliente_obligatorio(rut_cliente)
        self.__validar_codigo_disponible(codigo)

        reserva = ReservaPasaje(codigo=codigo, cliente=cliente, vuelo=vuelo, asiento=asiento)
        self.__reservas[reserva.codigo] = reserva

        if confirmar_inmediatamente:
            reserva.confirmar()

        return reserva

    def crear_reserva_encomienda(
        self,
        codigo: str,
        rut_cliente: str,
        vuelo: Vuelo,
        peso_kg: Decimal | int | float | str,
        destinatario: str,
        tipo_bulto: str,
        observacion: str = "",
        fecha_entrega_estimada=None,
        confirmar_inmediatamente: bool = False,
    ) -> ReservaEncomienda:
        cliente = self.__obtener_cliente_obligatorio(rut_cliente)
        self.__validar_codigo_disponible(codigo)

        reserva = ReservaEncomienda(
            codigo=codigo,
            cliente=cliente,
            vuelo=vuelo,
            peso_kg=peso_kg,
            destinatario=destinatario,
            tipo_bulto=tipo_bulto,
            observacion=observacion,
            fecha_entrega_estimada=fecha_entrega_estimada,
        )
        self.__reservas[reserva.codigo] = reserva

        if confirmar_inmediatamente:
            reserva.confirmar()

        return reserva

    def buscar_reserva(self, codigo: str) -> Reserva | None:
        if not isinstance(codigo, str) or not codigo.strip():
            return None
        return self.__reservas.get(codigo.strip())

    def listar_reservas(self, estado: EstadoReserva | None = None) -> list[Reserva]:
        reservas = list(self.__reservas.values())
        if estado is None:
            return reservas
        if not isinstance(estado, EstadoReserva):
            raise TypeError("estado debe ser una instancia de EstadoReserva o None.")
        return [r for r in reservas if r.estado == estado]

    def confirmar_reserva(self, codigo: str) -> None:
        reserva = self.__obtener_reserva_obligatoria(codigo)
        reserva.confirmar()

    def cancelar_reserva(self, codigo: str) -> None:
        reserva = self.__obtener_reserva_obligatoria(codigo)
        reserva.cancelar()

    def calcular_total_recaudado(self, solo_confirmadas: bool = True) -> Decimal:
        total = Decimal("0")
        for reserva in self.__reservas.values():
            if solo_confirmadas and reserva.estado != EstadoReserva.CONFIRMADA:
                continue
            if not solo_confirmadas and reserva.estado == EstadoReserva.CANCELADA:
                continue
            total += reserva.calcular_precio_final()
        return self._redondear_clp(total)

    def __obtener_cliente_obligatorio(self, rut: str) -> Cliente:
        cliente = self.buscar_cliente(rut)
        if cliente is None:
            raise ValueError(f"No existe un cliente registrado con el RUT {rut}.")
        return cliente

    def __obtener_reserva_obligatoria(self, codigo: str) -> Reserva:
        reserva = self.buscar_reserva(codigo)
        if reserva is None:
            raise ValueError(f"No existe una reserva con el código {codigo}.")
        return reserva

    def __validar_codigo_disponible(self, codigo: str) -> None:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de reserva no puede estar vacío.")
        if codigo.strip() in self.__reservas:
            raise ValueError(f"Ya existe una reserva con el código {codigo.strip()}.")