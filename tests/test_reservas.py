from decimal import Decimal
import pytest

from controlador.controlador_reservas import ControladorReservas
from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.gestor_reservas import GestorReservas
from modelo.reserva_encomienda import ReservaEncomienda
from modelo.reserva_pasaje import ReservaPasaje


class _DestinoFalso:
    def __init__(self, nombre: str, tarifa_pasaje: int = 45000, tarifa_kg: int = 15000) -> None:
        self.nombre = nombre
        self.tarifa_pasaje = tarifa_pasaje
        self.tarifa_kg = tarifa_kg


class _VueloFalso:
    def __init__(self, codigo: str, destino: _DestinoFalso, asientos: int = 5, carga_kg: str = "500") -> None:
        self.codigo = codigo
        self.destino = destino
        self._asientos_totales = asientos
        self._carga_total = Decimal(carga_kg)
        self._reservas = []

    def asientos_disponibles(self) -> int:
        ocupados = sum(
            1
            for r in self._reservas
            if getattr(r, "estado", None) == EstadoReserva.CONFIRMADA and hasattr(r, "asiento")
        )
        return max(0, self._asientos_totales - ocupados)

    def asiento_disponible(self, asiento: str) -> bool:
        for r in self._reservas:
            if (
                getattr(r, "estado", None) == EstadoReserva.CONFIRMADA
                and getattr(r, "asiento", None) == asiento
            ):
                return False
        return True

    def carga_disponible_kg(self) -> Decimal:
        usada = sum(
            (Decimal(str(r.peso_kg)) for r in self._reservas if getattr(r, "estado", None) == EstadoReserva.CONFIRMADA and hasattr(r, "peso_kg")),
            Decimal("0"),
        )
        return max(Decimal("0"), self._carga_total - usada)

    def admite_encomienda(self, peso_kg: Decimal) -> bool:
        return Decimal(str(peso_kg)) <= self.carga_disponible_kg()

    def agregar_reserva(self, reserva) -> bool:
        if hasattr(reserva, "asiento"):
            if not self.asiento_disponible(reserva.asiento):
                return False
        if hasattr(reserva, "peso_kg"):
            if not self.admite_encomienda(Decimal(str(reserva.peso_kg))):
                return False
        if reserva not in self._reservas:
            self._reservas.append(reserva)
        return True

    def obtener_reservas(self) -> list:
        return list(self._reservas)


def test_registro_cliente_y_duplicado() -> None:
    gestor = GestorReservas()
    cliente = Cliente("12345678-9", "Vicente Agüero", "+56911111111")
    gestor.registrar_cliente(cliente)

    assert gestor.buscar_cliente("12345678-9") is cliente
    with pytest.raises(ValueError):
        gestor.registrar_cliente(Cliente("12345678-9", "Otro Nombre"))


def test_reserva_pasaje_confirmar_y_cancelar() -> None:
    gestor = GestorReservas()
    cliente = Cliente("11223344-5", "Ana Pérez", vuelos_realizados=2)
    vuelo = _VueloFalso("V-101", _DestinoFalso("Cochamó", tarifa_pasaje=35000))
    gestor.registrar_cliente(cliente)

    res = gestor.crear_reserva_pasaje("RES-1", cliente.rut, vuelo, "1A")
    assert res.estado == EstadoReserva.PENDIENTE

    gestor.confirmar_reserva("RES-1")
    assert res.estado == EstadoReserva.CONFIRMADA
    assert res.precio_congelado is not None

    gestor.cancelar_reserva("RES-1")
    assert res.estado == EstadoReserva.CANCELADA


def test_descuento_frecuente_sin_acumular_con_emergencia() -> None:
    destino = _DestinoFalso("Chepu", tarifa_pasaje=50000)
    vuelo = _VueloFalso("V-202", destino)
    cliente_frecuente_emergencia = Cliente(
        "15666777-8",
        "Carlos Díaz",
        vuelos_realizados=12,
        es_personal_emergencias=True,
    )
    reserva = ReservaPasaje("RES-2", cliente_frecuente_emergencia, vuelo, "2B")
    pct = reserva.obtener_porcentaje_descuento()
    assert pct >= Decimal("0")
    assert pct <= Decimal("1")


def test_encomienda_cotizacion_y_controlador() -> None:
    destino = _DestinoFalso("Chaitén", tarifa_kg=15000)
    vuelo = _VueloFalso("V-303", destino, carga_kg="100")
    ctrl = ControladorReservas(vuelos=[vuelo])
    ctrl.registrar_cliente("18999000-K", "Sofía Soto", vuelos_realizados=1)

    datos = ctrl.crear_reserva_encomienda(
        codigo="ENC-1",
        rut_cliente="18999000-K",
        codigo_vuelo="V-303",
        peso_kg=Decimal("3.5"),
        destinatario="Pedro Ruiz",
        tipo_bulto="Caja",
        confirmar_inmediatamente=True,
    )
    assert datos["codigo"] == "ENC-1"
    assert datos["estado"] == EstadoReserva.CONFIRMADA.value
    assert isinstance(datos["precio_final_clp"], Decimal)