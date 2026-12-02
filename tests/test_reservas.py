from datetime import date, time
from decimal import Decimal
from modelo.destino import Destino
from modelo.avion import Cessna310
from modelo.vuelo import Vuelo
from modelo.sistema import SistemaAeroChinquihue
from modelo.estado_vuelo import EstadoVuelo
from controlador.controlador_vuelos import ControladorVuelos
import pytest

from controlador.controlador_reservas import ControladorReservas
from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.gestor_reservas import GestorReservas
from modelo.reserva_encomienda import ReservaEncomienda
from modelo.reserva_pasaje import ReservaPasaje


def crear_vuelo_prueba(codigo: str, nombre_destino: str, tarifa_pasaje: int = 45000, tarifa_kg: int = 15000) -> Vuelo:
    destino = Destino(nombre_destino, tarifa_pasaje, tarifa_kg, nombre_destino)
    avion = Cessna310("CC-TST")
    return Vuelo(codigo, destino, avion, date.today(), time(10, 30))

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
    vuelo = crear_vuelo_prueba("V-101", "Cochamó", tarifa_pasaje=35000)
    gestor.registrar_cliente(cliente)

    res = gestor.crear_reserva_pasaje("RES-1", cliente.rut, vuelo, "1")
    assert res.estado == EstadoReserva.PENDIENTE

    gestor.confirmar_reserva("RES-1")
    assert res.estado == EstadoReserva.CONFIRMADA
    assert res.precio_congelado is not None

    gestor.cancelar_reserva("RES-1")
    assert res.estado == EstadoReserva.CANCELADA


def test_descuento_frecuente_sin_acumular_con_emergencia() -> None:
    vuelo = crear_vuelo_prueba("V-202", "Chepu", tarifa_pasaje=50000)
    cliente_frecuente_emergencia = Cliente(
        "15666777-8",
        "Carlos Díaz",
        vuelos_realizados=12,
        es_personal_emergencias=True,
    )
    reserva = ReservaPasaje("RES-2", cliente_frecuente_emergencia, vuelo, "2")
    pct = reserva.obtener_porcentaje_descuento()
    assert pct == Decimal("0.10")
    reserva.establecer_emergencia(True)
    assert reserva.obtener_porcentaje_descuento() == Decimal("1")


def test_encomienda_cotizacion_y_controlador() -> None:
    vuelo = crear_vuelo_prueba("V-303", "Chaitén", tarifa_kg=15000)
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

def test_disponibilidad_real_asientos() -> None:
    vuelo = crear_vuelo_prueba("V-401", "Cochamó")
    cliente = Cliente("11223344-5", "Ana Pérez")
    reserva = ReservaPasaje("RES-401", cliente, vuelo, "1")
    assert vuelo.asientos_disponibles() == 5
    assert vuelo.asiento_disponible("1")
    reserva.confirmar()
    assert vuelo.asientos_disponibles() == 4
    assert not vuelo.asiento_disponible("1")
    assert reserva in vuelo.obtener_reservas()
    reserva.cancelar()
    assert vuelo.asientos_disponibles() == 5
    assert vuelo.asiento_disponible("1")
def test_impedir_reservas_del_mismo_asiento() -> None:
    vuelo = crear_vuelo_prueba("V-402", "Cochamó")
    cliente1 = Cliente("11223344-5", "Ana Pérez")
    cliente2 = Cliente("15666777-8", "Carlos Díaz")
    reserva1 = ReservaPasaje("RES-402", cliente1, vuelo, "1")
    reserva2 = ReservaPasaje("RES-403", cliente2, vuelo, "1")
    reserva1.confirmar()
    with pytest.raises(ValueError):
        reserva2.confirmar()
    assert reserva2.estado == EstadoReserva.PENDIENTE
    assert vuelo.asientos_disponibles() == 4
def test_capacidad_carga_y_cancelacion() -> None:
    vuelo = crear_vuelo_prueba("V-501", "Chepu")
    cliente = Cliente("11223344-5", "Ana Pérez")
    primera = ReservaEncomienda("ENC-501", cliente, vuelo, "900.5", "Pedro", "Caja")
    segunda = ReservaEncomienda("ENC-502", cliente, vuelo, "10", "Pedro", "Caja")
    primera.confirmar()
    assert vuelo.carga_disponible_kg() == Decimal("9.5")
    with pytest.raises(ValueError):
        segunda.confirmar()
    assert segunda.estado == EstadoReserva.PENDIENTE
    primera.cancelar()
    segunda.confirmar()
    assert vuelo.carga_disponible_kg() == Decimal("900")
def test_reserva_asociada_impide_eliminar_vuelo() -> None:
    vuelo = crear_vuelo_prueba("V-601", "Cochamó")
    sistema = SistemaAeroChinquihue([vuelo.destino], [vuelo.avion], [vuelo])
    ctrl = ControladorReservas(sistema=sistema)
    ctrl.registrar_cliente("11223344-5", "Ana")
    ctrl.crear_reserva_pasaje("RES-601", "11223344-5", vuelo.codigo, "1")
    assert len(vuelo.obtener_reservas()) == 1
    assert not sistema.eliminar_vuelo(vuelo.codigo)
    ctrl.cancelar_reserva("RES-601")
    assert not sistema.eliminar_vuelo(vuelo.codigo)
def test_controladores_comparten_catalogo() -> None:
    vuelo = crear_vuelo_prueba("V-701", "Chepu")
    sistema = SistemaAeroChinquihue([vuelo.destino], [vuelo.avion], [])
    aereo = ControladorVuelos(sistema)
    reservas = ControladorReservas(sistema=sistema)
    assert aereo.registrar_vuelo(vuelo)
    assert reservas.buscar_vuelo(vuelo.codigo) is vuelo
    assert aereo.eliminar_vuelo(vuelo.codigo)
    assert reservas.buscar_vuelo(vuelo.codigo) is None
def test_confirmacion_inmediata_fallida_no_guarda_reserva() -> None:
    vuelo = crear_vuelo_prueba("V-801", "Chepu")
    gestor = GestorReservas()
    cliente = Cliente("11223344-5", "Ana")
    gestor.registrar_cliente(cliente)
    gestor.crear_reserva_pasaje("RES-801", cliente.rut, vuelo, "1", True)
    with pytest.raises(ValueError):
        gestor.crear_reserva_pasaje("RES-802", cliente.rut, vuelo, "1", True)
    assert gestor.buscar_reserva("RES-802") is None
    assert len(vuelo.obtener_reservas()) == 1
def test_cliente_actualizado_conserva_identidad() -> None:
    vuelo = crear_vuelo_prueba("V-901", "Chepu")
    ctrl = ControladorReservas(vuelos=[vuelo])
    ctrl.registrar_cliente("11223344-5", "Ana")
    cliente = ctrl.buscar_cliente("11223344-5")
    ctrl.crear_reserva_pasaje("RES-901", cliente.rut, vuelo.codigo, "1")
    ctrl.actualizar_cliente(cliente.rut, {"nombre": "Ana Pérez", "telefono": "", "correo": "", "vuelos_realizados": 12, "es_personal_emergencias": False})
    assert ctrl.buscar_cliente(cliente.rut) is cliente
    assert cliente.nombre == "Ana Pérez"
    with pytest.raises(ValueError):
        ctrl.eliminar_cliente(cliente.rut)
def test_vuelo_cerrado_no_acepta_reservas() -> None:
    vuelo = crear_vuelo_prueba("V-1001", "Chepu")
    estado_cerrado = next(estado for estado in EstadoVuelo if estado not in (EstadoVuelo.PROGRAMADO, EstadoVuelo.REPROGRAMADO))
    cerrado = Vuelo("V-1002", vuelo.destino, vuelo.avion, vuelo.fecha, vuelo.hora, estado_cerrado)
    cliente = Cliente("11223344-5", "Ana")
    gestor = GestorReservas()
    gestor.registrar_cliente(cliente)
    with pytest.raises(ValueError):
        gestor.crear_reserva_pasaje("RES-1001", cliente.rut, cerrado, "1")
    assert cerrado.obtener_reservas() == []
