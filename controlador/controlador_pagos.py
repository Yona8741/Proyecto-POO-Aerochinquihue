
from datetime import datetime
from decimal import Decimal

from modelo.pago import Pago
from modelo.venta import Venta
from modelo.reserva import Reserva
from modelo.estado_pago import EstadoPago
from modelo.estado_reserva import EstadoReserva


class ControladorPagos:

    def __init__(self):
        self.__pagos: list[Pago] = []
        self.__ventas: list[Venta] = []

        # Relaciona temporalmente cada reserva con su pago y venta.
        self.__pagos_por_reserva: dict[str, Pago] = {}
        self.__ventas_por_reserva: dict[str, Venta] = {}

    def registrar_pago(self, reserva: Reserva, pago: Pago) -> bool:
        """Registra el pago de una reserva previamente confirmada."""

        if not isinstance(reserva, Reserva):
            raise TypeError("Se necesita una reserva válida.")

        if not isinstance(pago, Pago):
            raise TypeError("Se necesita un objeto Pago.")

        if reserva.estado != EstadoReserva.CONFIRMADA:
            return False

        if pago.estado != EstadoPago.PENDIENTE:
            return False

        if reserva.codigo in self.__pagos_por_reserva:
            return False

        if self.buscar_pago(pago.codigo) is not None:
            return False

        total = reserva.calcular_precio_final()

        if not isinstance(total, Decimal):
            total = Decimal(str(total))

        if not total.is_finite() or total < 0:
            raise ValueError("El monto de la reserva no es válido.")

        total_esperado = int(total)

        # Los servicios gratuitos no necesitan registrar un pago.
        if total_esperado == 0:
            return False

        if not pago.validar_monto(total_esperado):
            return False

        pago.marcar_pagado()

        self.__pagos.append(pago)
        self.__pagos_por_reserva[reserva.codigo] = pago

        return True

    def registrar_venta(self, reserva: Reserva) -> bool:
        """Genera una venta después de verificar el pago de la reserva."""

        if not isinstance(reserva, Reserva):
            raise TypeError("Se necesita una reserva válida.")

        if reserva.estado != EstadoReserva.CONFIRMADA:
            return False

        if reserva.codigo in self.__ventas_por_reserva:
            return False

        total = reserva.calcular_precio_final()

        if not isinstance(total, Decimal):
            total = Decimal(str(total))

        if not total.is_finite() or total < 0:
            raise ValueError("El monto de la reserva no es válido.")

        monto = int(total)

        # Una reserva con monto cero genera una venta exenta.
        exenta = monto == 0

        # Si tiene un monto positivo, debe existir un pago registrado.
        if monto > 0:
            pago = self.__pagos_por_reserva.get(reserva.codigo)

            if pago is None or not pago.esta_pagado():
                return False

            if pago.monto_clp != monto:
                return False

        codigo_venta = f"VEN-{reserva.codigo}"

        if self.buscar_venta(codigo_venta) is not None:
            return False

        venta = Venta(
            codigo=codigo_venta,
            fecha_venta=datetime.now(),
            monto_clp=monto,
            exenta=exenta
        )

        self.__ventas.append(venta)
        self.__ventas_por_reserva[reserva.codigo] = venta

        return True

    def listar_pagos(self) -> list[Pago]:
        """Devuelve una copia de los pagos registrados."""
        return self.__pagos.copy()

    def listar_ventas(self) -> list[Venta]:
        """Devuelve una copia de las ventas registradas."""
        return self.__ventas.copy()

    def buscar_pago(self, codigo: str) -> Pago | None:
        """Busca un pago mediante su código."""

        if not isinstance(codigo, str):
            raise TypeError("El código debe ser un texto.")

        for pago in self.__pagos:
            if pago.codigo == codigo:
                return pago

        return None

    def buscar_venta(self, codigo: str) -> Venta | None:
        """Busca una venta mediante su código."""

        if not isinstance(codigo, str):
            raise TypeError("El código debe ser un texto.")

        for venta in self.__ventas:
            if venta.codigo == codigo:
                return venta

        return None

