from datetime import timedelta
from decimal import Decimal
import pytest
from tests.test_integracion_final import crear_contexto
from datos.repositorio_json import RepositorioJSON
from modelo.estado_reserva import EstadoReserva
from modelo.estado_vuelo import EstadoVuelo

def test_reprogramacion_actualiza_entregas_activas():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    fecha_original = vuelo.fecha
    reservas.crear_reserva_encomienda("E-ACTIVA", "11223344-5", vuelo.codigo, "2", "Pedro", "Caja", confirmar_inmediatamente=True)
    reservas.crear_reserva_encomienda("E-CANCELADA", "11223344-5", vuelo.codigo, "1", "Pedro", "Caja")
    reservas.cancelar_reserva("E-CANCELADA")
    fecha_posterior = fecha_original + timedelta(days=5)
    reservas.crear_reserva_encomienda("E-PENDIENTE", "11223344-5", vuelo.codigo, "1", "Pedro", "Caja", fecha_entrega_estimada=fecha_posterior)
    nueva_fecha = fecha_original + timedelta(days=2)
    assert sistema.actualizar_vuelo(vuelo.codigo, nueva_fecha, vuelo.hora)
    assert reservas.gestor.buscar_reserva("E-ACTIVA").fecha_entrega_estimada == nueva_fecha
    assert reservas.gestor.buscar_reserva("E-CANCELADA").fecha_entrega_estimada == fecha_original
    assert reservas.gestor.buscar_reserva("E-PENDIENTE").fecha_entrega_estimada == fecha_posterior
    assert vuelo.carga_disponible_kg() == vuelo.avion.capacidad_carga_kg - Decimal("2")

def test_reprogramacion_persistencia(tmp_path):
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_encomienda("E-01", "11223344-5", vuelo.codigo, "3", "Pedro", "Caja", confirmar_inmediatamente=True)
    nueva_fecha = vuelo.fecha + timedelta(days=3)
    vuelo.reprogramar(nueva_fecha, vuelo.hora)
    repo = RepositorioJSON(tmp_path / "registros.json")
    repo.guardar(sistema, gestor=reservas.gestor)
    sistema2, gestor2 = repo.reconstruir_sistema(repo.cargar())
    reserva = gestor2.buscar_reserva("E-01")
    assert reserva.fecha_entrega_estimada == nueva_fecha
    assert reserva.vuelo is sistema2.buscar_vuelo(vuelo.codigo)
    assert reserva.vuelo.estado == EstadoVuelo.REPROGRAMADO
    assert reserva.vuelo.carga_disponible_kg() == vuelo.avion.capacidad_carga_kg - Decimal("3")

def test_no_cancelar_reserva_confirmada_en_vuelo():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1", True)
    vuelo.cambiar_estado(EstadoVuelo.EN_SERVICIO)
    reserva = reservas.gestor.buscar_reserva("R-01")
    with pytest.raises(ValueError):
        reservas.cancelar_reserva("R-01")
    vuelo.cambiar_estado(EstadoVuelo.FINALIZADO)
    with pytest.raises(ValueError):
        reservas.cancelar_reserva("R-01")
    assert reserva.estado == EstadoReserva.CONFIRMADA
    assert vuelo.asientos_disponibles() == vuelo.avion.capacidad_pasajeros - 1
    assert reserva.cliente.vuelos_realizados == 1
