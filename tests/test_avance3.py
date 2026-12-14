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

def test_buscar_vuelos_encomienda_ordena_y_filtra():
    from modelo.vuelo import Vuelo
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    fecha = vuelo.fecha
    capacidad = vuelo.avion.capacidad_carga_kg
    reservas.crear_reserva_encomienda("E-LLENA", "11223344-5", vuelo.codigo, capacidad, "Pedro", "Caja", confirmar_inmediatamente=True)
    anterior = Vuelo("ANT", vuelo.destino, vuelo.avion, fecha - timedelta(days=1), vuelo.hora)
    cerrado = Vuelo("CER", vuelo.destino, vuelo.avion, fecha, vuelo.hora, EstadoVuelo.CANCELADO)
    posterior = Vuelo("POS", vuelo.destino, vuelo.avion, fecha + timedelta(days=2), vuelo.hora)
    siguiente = Vuelo("SIG", vuelo.destino, vuelo.avion, fecha + timedelta(days=1), vuelo.hora)
    for candidato in (posterior, anterior, cerrado, siguiente):
        assert sistema.registrar_vuelo(candidato)
    encontrados = reservas.buscar_vuelos_para_encomienda(vuelo.destino.nombre, "1", fecha)
    assert encontrados == [siguiente, posterior]
    assert reservas.buscar_vuelos_para_encomienda(vuelo.destino.nombre, capacidad + 1, fecha) == []

def test_buscar_vuelos_encomienda_valida_peso():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    for peso in ("NaN", "-1", "0", "texto", True):
        with pytest.raises(ValueError):
            reservas.buscar_vuelos_para_encomienda(vuelo.destino.nombre, peso, vuelo.fecha)

def test_gui_sugiere_vuelo_y_muestra_entrega(qtbot):
    from modelo.vuelo import Vuelo
    from controlador.controlador_vuelos import ControladorVuelos
    from vista.vista_encomiendas import VistaEncomiendas
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    capacidad = vuelo.avion.capacidad_carga_kg
    reservas.crear_reserva_encomienda("E-LLENA", "11223344-5", vuelo.codigo, capacidad, "Pedro", "Caja", confirmar_inmediatamente=True)
    siguiente = Vuelo("SIG", vuelo.destino, vuelo.avion, vuelo.fecha + timedelta(days=1), vuelo.hora)
    assert sistema.registrar_vuelo(siguiente)
    vista = VistaEncomiendas(reservas, ControladorVuelos(sistema))
    qtbot.addWidget(vista)
    vista.cmb_vuelo.setCurrentIndex(vista.cmb_vuelo.findData(vuelo.codigo))
    vista.spin_peso.setValue(1)
    vista.btn_sugerir_vuelo.click()
    assert vista.cmb_vuelo.currentData() == siguiente.codigo
    assert vista.date_entrega.date().toPython() == siguiente.fecha
    assert vista.tabla.item(0, 8).text() == vuelo.fecha.strftime("%d/%m/%Y")

def test_gui_seleccion_pasaje_y_asientos(qtbot):
    from controlador.controlador_vuelos import ControladorVuelos
    from vista.vista_reservas import VistaReservas
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    otro_vuelo = sistema.vuelos[1]
    reservas.registrar_cliente("12345678-9", "Luis Pérez")
    reservas.crear_reserva_pasaje("R-02", "12345678-9", otro_vuelo.codigo, "2", True)
    vista = VistaReservas(reservas, ControladorVuelos(sistema))
    qtbot.addWidget(vista)
    vista._on_fila_seleccionada(0, 0)
    assert vista.cmb_cliente.currentData() == "12345678-9"
    assert vista.cmb_vuelo.currentData() == otro_vuelo.codigo
    assert vista.txt_asiento.text() == "2"
    assert "2" not in vista.lbl_asientos.text().split(", ")
    assert "R-02" in vista.lbl_cotizacion.text()
    vista.txt_buscar.setText("Luis")
    vista._on_filtrar()
    assert vista.tabla.rowCount() == 1

def test_gui_seleccion_encomienda_completa(qtbot):
    from controlador.controlador_vuelos import ControladorVuelos
    from vista.vista_encomiendas import VistaEncomiendas
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    otro_vuelo = sistema.vuelos[1]
    reservas.registrar_cliente("12345678-9", "Luis Pérez")
    entrega = otro_vuelo.fecha + timedelta(days=2)
    reservas.crear_reserva_encomienda("E-02", "12345678-9", otro_vuelo.codigo, "3.5", "Luis", "Caja", "Frágil", entrega)
    vista = VistaEncomiendas(reservas, ControladorVuelos(sistema))
    qtbot.addWidget(vista)
    vista._on_fila_seleccionada(0, 0)
    assert vista.cmb_cliente.currentData() == "12345678-9"
    assert vista.cmb_vuelo.currentData() == otro_vuelo.codigo
    assert vista.spin_peso.value() == 3.5
    assert vista.txt_observacion.text() == "Frágil"
    assert vista.date_entrega.date().toPython() == entrega
    vista.actualizar()
    assert vista.date_entrega.date().toPython() == entrega
    assert "E-02" in vista.lbl_cotizacion.text()

def test_encomiendas_no_operan_sobre_pasajes(qtbot, monkeypatch):
    from controlador.controlador_vuelos import ControladorVuelos
    from vista.vista_encomiendas import VistaEncomiendas
    from PySide6.QtWidgets import QMessageBox
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1")
    vista = VistaEncomiendas(reservas, ControladorVuelos(sistema))
    qtbot.addWidget(vista)
    avisos = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: avisos.append(args[2]))
    vista.txt_codigo.setText("R-01")
    vista.btn_confirmar.click()
    vista.btn_cancelar.click()
    vista.btn_ir_pago.click()
    assert len(avisos) == 3
    assert reservas.gestor.buscar_reserva("R-01").estado == EstadoReserva.PENDIENTE

def test_descuento_no_finito_rechazado():
    from modelo.gerente import Gerente
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1")
    reserva = reservas.gestor.buscar_reserva("R-01")
    with pytest.raises(ValueError):
        admin.aplicar_descuento_especial(reserva, Gerente("G-1", "Gerente"), float("nan"))
    assert admin.obtener_descuento_especial_autorizado("R-01") is None
    assert reserva.descuento_especial == Decimal("0")

def test_gui_administracion_distingue_vuelos_y_ventas(qtbot):
    from modelo.gerente import Gerente
    from vista.vista_administracion import VistaAdministracion
    from modelo.pago import Pago
    from modelo.metodo_pago import MetodoPago
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1", True)
    reserva = reservas.gestor.buscar_reserva("R-01")
    pagos.cobrar_reserva(reserva, Pago("P-01", MetodoPago.EFECTIVO, reserva.calcular_total()))
    vuelo.cambiar_estado(EstadoVuelo.EN_SERVICIO)
    vista = VistaAdministracion(admin, Gerente("G-1", "Gerente"), reservas.gestor)
    qtbot.addWidget(vista)
    vista.boton_vuelos.click()
    assert vista.tabla.rowCount() == 3
    assert vista.tabla.horizontalHeaderItem(4).text() == "Disponibilidad"
    assert not vista.boton_anular.isEnabled()
    vista.boton_servicio.click()
    assert vista.tabla.rowCount() == 1
    assert vista.tabla.item(0, 1).text() == vuelo.codigo
    vista.boton_total.click()
    assert vista.tabla.rowCount() == 1
    assert vista.tabla.horizontalHeaderItem(4).text() == "Monto"
    assert vista.boton_anular.isEnabled()
    assert vista.tabla.item(0, 0).text() == "Venta"

def test_rechazar_enlaces_comerciales_invalidos():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    with pytest.raises(ValueError):
        pagos.restaurar_registros([], [], {"pagos": {"R-01": "P-INEXISTENTE"}}, reservas.gestor)
    with pytest.raises(ValueError):
        pagos.restaurar_registros([], [], {"ventas": []}, reservas.gestor)
    assert pagos.listar_pagos() == []
    assert pagos.listar_ventas() == []

def test_rechazar_vuelo_cancelado_con_reserva_activa(tmp_path):
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1", True)
    repo = RepositorioJSON(tmp_path / "registros.json")
    repo.guardar(sistema, gestor=reservas.gestor)
    resultado = repo.cargar()
    resultado["datos"]["vuelos"][0]["estado"] = "CANCELADO"
    with pytest.raises(ValueError):
        repo.reconstruir_sistema(resultado)

def test_rechazar_anulacion_sin_venta():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    estado = admin.exportar_estado()
    estado["ventas_anuladas"]["VEN-INEXISTENTE"] = {"motivo": "Prueba", "gerente": "G-1", "fecha_anulacion": "2026-12-14T10:00:00"}
    with pytest.raises(ValueError):
        admin.cargar_estado(estado)
    assert admin.exportar_estado()["ventas_anuladas"] == {}

def test_registro_vuelo_invalido():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    assert sistema.registrar_vuelo(None) is False
