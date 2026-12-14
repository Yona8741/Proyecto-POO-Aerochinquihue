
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

    def reserva_facturada(self, codigo: str) -> bool:
        return codigo in self.__pagos_por_reserva or codigo in self.__ventas_por_reserva

    def buscar_pago_reserva(self, codigo: str) -> Pago | None:
        return self.__pagos_por_reserva.get(codigo)

    def buscar_venta_reserva(self, codigo: str) -> Venta | None:
        return self.__ventas_por_reserva.get(codigo)

    def codigo_reserva_pago(self, codigo_pago: str) -> str:
        return next((codigo for codigo, pago in self.__pagos_por_reserva.items() if pago.codigo == codigo_pago), "")

    def cobrar_reserva(self, reserva: Reserva, pago: Pago | None = None) -> Venta:
        if not isinstance(reserva, Reserva) or reserva.estado != EstadoReserva.CONFIRMADA:
            raise ValueError("La reserva debe estar confirmada.")
        if self.buscar_venta_reserva(reserva.codigo) is not None or self.buscar_venta(f"VEN-{reserva.codigo}") is not None:
            raise ValueError("La reserva ya tiene una venta registrada.")
        total = int(reserva.calcular_precio_final())
        if total == 0:
            if pago is not None:
                raise ValueError("Una reserva gratuita no necesita pago.")
        elif self.buscar_pago_reserva(reserva.codigo) is None:
            if pago is None or not self.registrar_pago(reserva, pago):
                raise ValueError("No fue posible registrar el pago. Verifique el código y monto.")
        elif pago is not None:
            raise ValueError("La reserva ya tiene un pago registrado.")
        if not self.registrar_venta(reserva):
            raise ValueError("No fue posible registrar la venta.")
        return self.buscar_venta_reserva(reserva.codigo)

    def exportar_enlaces(self) -> dict:
        return {
            "pagos": {codigo: pago.codigo for codigo, pago in self.__pagos_por_reserva.items()},
            "ventas": {codigo: venta.codigo for codigo, venta in self.__ventas_por_reserva.items()}
        }

    def restaurar_registros(self, pagos: list[Pago], ventas: list[Venta], enlaces: dict, gestor) -> None:
        if not isinstance(enlaces, dict) or any(not isinstance(enlaces.get(clave, {}), dict) for clave in ("pagos", "ventas")):
            raise ValueError("Las asociaciones comerciales no son válidas.")
        mapa_pagos = {p.codigo: p for p in pagos}
        mapa_ventas = {v.codigo: v for v in ventas}
        if len(mapa_pagos) != len(pagos) or len(mapa_ventas) != len(ventas):
            raise ValueError("Existen códigos de pago o venta duplicados.")
        asociados_p = {}
        asociados_v = {}
        for codigo, identificador in enlaces.get("pagos", {}).items():
            reserva = gestor.buscar_reserva(codigo)
            pago = mapa_pagos.get(identificador)
            if pago is None:
                raise ValueError("La asociación referencia un pago inexistente.")
            if reserva is None or reserva.estado != EstadoReserva.CONFIRMADA or not pago.esta_pagado() or pago.monto_clp != int(reserva.calcular_precio_final()):
                raise ValueError("Pago asociado a una reserva inválida.")
            asociados_p[codigo] = pago
        for codigo, identificador in enlaces.get("ventas", {}).items():
            reserva = gestor.buscar_reserva(codigo)
            venta = mapa_ventas.get(identificador)
            if venta is None:
                raise ValueError("La asociación referencia una venta inexistente.")
            if reserva is None or reserva.estado != EstadoReserva.CONFIRMADA or venta.monto_clp != int(reserva.calcular_precio_final()) or venta.exenta != (venta.monto_clp == 0) or (venta.monto_clp > 0 and codigo not in asociados_p):
                raise ValueError("Venta asociada a una reserva inválida.")
            asociados_v[codigo] = venta
        if len(set(enlaces.get("pagos", {}).values())) != len(asociados_p) or len(set(enlaces.get("ventas", {}).values())) != len(asociados_v):
            raise ValueError("Existen pagos o ventas asociados más de una vez.")
        if len(asociados_p) != len(pagos) or len(asociados_v) != len(ventas):
            raise ValueError("Hay registros sin asociación a una reserva.")
        self.__pagos = pagos.copy()
        self.__ventas = ventas.copy()
        self.__pagos_por_reserva = asociados_p
        self.__ventas_por_reserva = asociados_v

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
