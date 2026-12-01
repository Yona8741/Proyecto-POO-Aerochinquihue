from datos.datos_iniciales import crear_datos_iniciales
from modelo.sistema import SistemaAeroChinquihue
from controlador.controlador_vuelos import ControladorVuelos
from vista.ventana_principal import VentanaPrincipal
from vista.vista_reservas import VistaReservas
from vista.vista_encomiendas import VistaEncomiendas
from vista.dialogo_clientes import DialogoClientes

def test_paginas_reservas_comparten_controlador(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    ventana = VentanaPrincipal(ControladorVuelos(sistema))
    qtbot.addWidget(ventana)
    reservas = ventana.paginas["Reservas"]
    encomiendas = ventana.paginas["Encomiendas"]
    assert isinstance(reservas, VistaReservas)
    assert isinstance(encomiendas, VistaEncomiendas)
    controlador = ventana.controlador_reservas
    clientes = DialogoClientes(controlador)
    qtbot.addWidget(clientes)
    controlador.registrar_cliente("11223344-5", "Ana Pérez")
    clientes.actualizar()
    assert clientes.tabla.rowCount() == 1
    controlador.crear_reserva_pasaje("RES-GUI", "11223344-5", vuelos[0].codigo, "1", True)
    controlador.crear_reserva_encomienda("ENC-GUI", "11223344-5", vuelos[0].codigo, "5", "Pedro", "Caja", confirmar_inmediatamente=True)
    ventana.cambiar_pagina("Reservas")
    assert reservas.cmb_cliente.count() == 1
    assert reservas.tabla.rowCount() == 2
    ventana.cambiar_pagina("Encomiendas")
    assert encomiendas.tabla.rowCount() == 1
    assert not reservas.btn_ir_pago.isEnabled()
    assert not encomiendas.btn_ir_pago.isEnabled()
