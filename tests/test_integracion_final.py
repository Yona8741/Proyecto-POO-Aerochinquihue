from datetime import date, timedelta
from decimal import Decimal
import pytest
from datos.datos_iniciales import crear_datos_iniciales
from datos.repositorio_json import RepositorioJSON
from modelo.sistema import SistemaAeroChinquihue
from modelo.gerente import Gerente
from modelo.pago import Pago
from modelo.metodo_pago import MetodoPago
from modelo.estado_reserva import EstadoReserva
from modelo.estado_vuelo import EstadoVuelo
from controlador.controlador_vuelos import ControladorVuelos
from controlador.controlador_reservas import ControladorReservas
from controlador.controlador_pagos import ControladorPagos
from controlador.controlador_administracion import ControladorAdministracion
from vista.ventana_principal import VentanaPrincipal
from PySide6.QtWidgets import QMessageBox

def crear_contexto():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    reservas = ControladorReservas(sistema=sistema)
    pagos = ControladorPagos()
    reservas.controlador_pagos = pagos
    admin = ControladorAdministracion(sistema, controlador_pagos=pagos, gestor=reservas.gestor)
    reservas.registrar_cliente("11223344-5", "Ana Pérez", es_personal_emergencias=True)
    return sistema, reservas, pagos, admin, vuelos[0]

def test_pago_y_venta_compartidos():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1", True)
    reserva = reservas.gestor.buscar_reserva("R-01")
    with pytest.raises(ValueError):
        pagos.cobrar_reserva(reserva, Pago("P-MAL", MetodoPago.EFECTIVO, reserva.calcular_total() + 1))
    assert pagos.listar_pagos() == []
    venta = pagos.cobrar_reserva(reserva, Pago("P-01", MetodoPago.EFECTIVO, reserva.calcular_total()))
    assert admin.total_ventas_diarias(venta.fecha_venta.date()) == venta.monto_clp
    assert pagos.codigo_reserva_pago("P-01") == reserva.codigo
    with pytest.raises(ValueError):
        pagos.cobrar_reserva(reserva)
    with pytest.raises(ValueError):
        reservas.cancelar_reserva(reserva.codigo)
    assert reserva.estado == EstadoReserva.CONFIRMADA
    assert vuelo.asientos_disponibles() == vuelo.avion.capacidad_pasajeros - 1

def test_emergencia_y_descuento_real():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    gerente = Gerente("G-1", "Gerente")
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1")
    reserva = reservas.gestor.buscar_reserva("R-01")
    assert reserva.calcular_total() == vuelo.destino.precio_pasaje_clp
    admin.establecer_estado_emergencia(True, gerente)
    assert reserva.calcular_total() == 0
    reservas.confirmar_reserva(reserva.codigo)
    venta = pagos.cobrar_reserva(reserva)
    assert venta.exenta and venta.monto_clp == 0
    admin.establecer_estado_emergencia(False, gerente)
    assert reserva.calcular_total() == 0
    reservas.crear_reserva_encomienda("E-01", "11223344-5", vuelo.codigo, "2", "Pedro", "Caja")
    encomienda = reservas.gestor.buscar_reserva("E-01")
    admin.aplicar_descuento_especial(encomienda, gerente, 50)
    assert encomienda.calcular_total() == vuelo.destino.precio_encomienda_kg_clp
    reservas.confirmar_reserva(encomienda.codigo)

def test_persistencia_completa(tmp_path):
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    reservas.crear_reserva_pasaje("R-CANCELADA", "11223344-5", vuelo.codigo, "1", True)
    reservas.cancelar_reserva("R-CANCELADA")
    reservas.crear_reserva_pasaje("R-01", "11223344-5", vuelo.codigo, "1", True)
    reservas.crear_reserva_encomienda("E-01", "11223344-5", vuelo.codigo, "3.5", "Pedro", "Caja", confirmar_inmediatamente=True)
    reserva = reservas.gestor.buscar_reserva("R-01")
    venta = pagos.cobrar_reserva(reserva, Pago("P-01", MetodoPago.EFECTIVO, reserva.calcular_total()))
    monto_original = reserva.calcular_total()
    vuelo.destino.actualizar_tarifas(monto_original + 1000, vuelo.destino.precio_encomienda_kg_clp)
    vuelo.cambiar_estado(EstadoVuelo.EN_SERVICIO)
    repo = RepositorioJSON(tmp_path / "registros.json")
    repo.guardar(sistema, pagos.listar_pagos(), pagos.listar_ventas(), admin.exportar_estado(), reservas.gestor, pagos.exportar_enlaces())
    resultado = repo.cargar()
    sistema2, gestor2 = repo.reconstruir_sistema(resultado)
    pagos2 = ControladorPagos()
    pagos2.restaurar_registros(resultado["pagos"], resultado["ventas"], resultado["enlaces"], gestor2)
    vuelo2 = sistema2.buscar_vuelo(vuelo.codigo)
    assert vuelo2.estado == EstadoVuelo.EN_SERVICIO
    assert vuelo2.asientos_disponibles() == vuelo.avion.capacidad_pasajeros - 1
    assert vuelo2.carga_disponible_kg() == vuelo.avion.capacidad_carga_kg - Decimal("3.5")
    assert gestor2.buscar_reserva("R-CANCELADA").estado == EstadoReserva.CANCELADA
    assert gestor2.buscar_reserva("R-01").vuelo is vuelo2
    assert gestor2.buscar_reserva("R-01").calcular_total() == monto_original
    assert pagos2.buscar_venta_reserva("R-01").codigo == venta.codigo

def test_fecha_entrega_no_anterior_al_vuelo():
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    with pytest.raises(ValueError):
        reservas.crear_reserva_encomienda("E-01", "11223344-5", vuelo.codigo, "1", "Pedro", "Caja",
            fecha_entrega_estimada=vuelo.fecha - timedelta(days=1))
    reservas.crear_reserva_encomienda("E-02", "11223344-5", vuelo.codigo, "1", "Pedro", "Caja")
    assert reservas.gestor.buscar_reserva("E-02").fecha_entrega_estimada == vuelo.fecha

def test_gui_flujo_pago(qtbot, monkeypatch):
    sistema, reservas, pagos, admin, vuelo = crear_contexto()
    ventana = VentanaPrincipal(ControladorVuelos(sistema), reservas.gestor, pagos, admin)
    qtbot.addWidget(ventana)
    ventana.controlador_reservas.crear_reserva_pasaje("R-GUI", "11223344-5", vuelo.codigo, "1", True)
    pagina = ventana.paginas["Reservas"]
    pagina.txt_codigo.setText("R-GUI")
    pagina.btn_ir_pago.click()
    vista = ventana.paginas["Pagos"]
    assert ventana.contenedor_paginas.currentWidget() is vista
    assert vista.input_reserva.text() == "R-GUI"
    monkeypatch.setattr(QMessageBox, "information", lambda *args: QMessageBox.StandardButton.Ok)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: pytest.fail(str(args[2])))
    vista.boton_registrar.click()
    assert vista.tabla.rowCount() == 1
    ventana.cambiar_pagina("Administración")
    assert ventana.paginas["Administración"].tabla.rowCount() == 1
