from datos.datos_iniciales import crear_datos_iniciales
from modelo.sistema import SistemaAeroChinquihue
from controlador.controlador_vuelos import ControladorVuelos
from vista.ventana_principal import VentanaPrincipal
from PySide6.QtCore import QDate
from vista.vista_vuelos import VistaVuelos
from vista.vista_destinos import VistaDestinos
from vista.vista_aviones import VistaAviones
from vista.utilidades import normalizar_texto
import pytest
from PySide6.QtCore import QTime
from PySide6.QtWidgets import QDialog, QFormLayout, QMessageBox

def test_crear_ventana(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    ventana = VentanaPrincipal(controlador)
    qtbot.addWidget(ventana)
    assert ventana.windowTitle() == "AeroChinquihue"
    assert len(ventana.paginas) == 8
def test_navegacion(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    ventana = VentanaPrincipal(controlador)
    qtbot.addWidget(ventana)
    for nombre, boton in ventana.botones.items():
        boton.click()
        assert ventana.contenedor_paginas.currentWidget() is ventana.paginas[nombre]
        assert boton.isChecked()
def test_normalizar_texto():
    assert normalizar_texto("COCHAMÓ") == "cochamo"
    assert normalizar_texto("Reñihué") == "renihue"
    assert normalizar_texto("  Río   Negro  ") == "rio negro"
    assert normalizar_texto("CHAITÉN") == "chaiten"
def test_buscar_vuelos(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaVuelos(controlador)
    qtbot.addWidget(vista)
    assert vista.tabla.rowCount() == 3
    vista.buscador.setText("cochamo")
    assert vista.tabla.rowCount() == 1
    assert vista.tabla.item(0, 0).text() == "CHQ-001"
    assert vista.contador_resultados.text() == "Mostrando 1 de 3 vuelos"
    vista.buscador.setText("INEXISTENTE")
    assert vista.tabla.rowCount() == 0
    vista.buscador.clear()
    assert vista.tabla.rowCount() == 3
def test_filtrar_vuelos_por_fecha(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaVuelos(controlador)
    qtbot.addWidget(vista)
    vista.filtrar_fecha.setChecked(True)
    vista.fecha_filtro.setDate(QDate.currentDate())
    assert vista.tabla.rowCount() == 3
    vista.fecha_filtro.setDate(QDate.currentDate().addDays(1))
    assert vista.tabla.rowCount() == 0
    vista.filtrar_fecha.setChecked(False)
    assert vista.tabla.rowCount() == 3
def test_buscar_destinos(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaDestinos(controlador)
    qtbot.addWidget(vista)
    assert vista.tabla.rowCount() == 13
    vista.buscador.setText("renihue")
    assert vista.tabla.rowCount() == 1
    assert vista.tabla.item(0, 0).text() == "Reñihué"
    assert vista.contador_resultados.text() == "Mostrando 1 de 13 destinos"
    vista.buscador.clear()
    assert vista.tabla.rowCount() == 13
def test_buscar_aviones(qtbot):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaAviones(controlador)
    qtbot.addWidget(vista)
    assert vista.tabla.rowCount() == 3
    vista.buscador.setText("cessna")
    assert vista.tabla.rowCount() == 2
    assert vista.contador_resultados.text() == "Mostrando 2 de 3 aeronaves"
    vista.buscador.setText("cc-abc")
    assert vista.tabla.rowCount() == 1
    vista.buscador.clear()
    assert vista.tabla.rowCount() == 3
#Funciones auxiliares
def obtener_campo(dialogo, fila):
    return dialogo.layout().itemAt(fila, QFormLayout.ItemRole.FieldRole).widget()
def seleccionar_registro(vista, identificador):
    for fila in range(vista.tabla.rowCount()):
        if vista.tabla.item(fila, 0).text() == identificador:
            vista.tabla.setCurrentCell(fila, 0)
            vista.tabla.selectRow(fila)
            return
    pytest.fail("No se encontró el registro.")
@pytest.fixture
def preparar_formularios(monkeypatch):
    monkeypatch.setattr(QMessageBox, "information", lambda *args: QMessageBox.StandardButton.Ok)
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.StandardButton.Yes)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: pytest.fail(args[2]))
    def simular(completar):
        def ejecutar(dialogo):
            completar(dialogo)
            return QDialog.DialogCode.Accepted
        monkeypatch.setattr(QDialog, "exec", ejecutar)
    return simular
def test_crud_grafico_vuelos(qtbot, preparar_formularios):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaVuelos(controlador)
    qtbot.addWidget(vista)
#Registrar vuelo
    def completar_registro(dialogo):
        obtener_campo(dialogo, 0).setText("CHQ-TEST")
        obtener_campo(dialogo, 3).setDate(QDate.currentDate().addDays(1))
        obtener_campo(dialogo, 4).setTime(QTime(10, 30))
    preparar_formularios(completar_registro)
    vista.boton_registrar.click()
    assert controlador.buscar_vuelo("CHQ-TEST") is not None
    assert vista.tabla.rowCount() == 4
#Reprogramar vuelo
    seleccionar_registro(vista, "CHQ-TEST")
    def completar_actualizacion(dialogo):
        obtener_campo(dialogo, 2).setDate(QDate.currentDate().addDays(2))
        obtener_campo(dialogo, 3).setTime(QTime(12, 30))
    preparar_formularios(completar_actualizacion)
    vista.boton_reprogramar.click()
    vuelo = controlador.buscar_vuelo("CHQ-TEST")
    assert vuelo.estado.name == "REPROGRAMADO"
    assert vuelo.fecha == QDate.currentDate().addDays(2).toPython()
    assert vuelo.hora.hour == 12
    assert vuelo.hora.minute == 30
#Eliminar vuelo
    seleccionar_registro(vista, "CHQ-TEST")
    vista.boton_eliminar.click()
    assert controlador.buscar_vuelo("CHQ-TEST") is None
    assert vista.tabla.rowCount() == 3
def test_crud_grafico_destinos(qtbot, preparar_formularios):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaDestinos(controlador)
    qtbot.addWidget(vista)
#Registrar destino
    def completar_registro(dialogo):
        obtener_campo(dialogo, 0).setText("Destino de prueba")
        obtener_campo(dialogo, 1).setValue(30000)
        obtener_campo(dialogo, 2).setValue(8000)
        obtener_campo(dialogo, 3).setText("Aeródromo de prueba")
    preparar_formularios(completar_registro)
    vista.boton_registrar.click()
    assert controlador.buscar_destino("Destino de prueba") is not None
    assert vista.tabla.rowCount() == 14
#Actualizar destino
    seleccionar_registro(vista, "Destino de prueba")
    def completar_actualizacion(dialogo):
        obtener_campo(dialogo, 1).setValue(35000)
        obtener_campo(dialogo, 2).setValue(9000)
    preparar_formularios(completar_actualizacion)
    vista.boton_actualizar.click()
    destino = controlador.buscar_destino("Destino de prueba")
    assert destino.precio_pasaje_clp == 35000
    assert destino.precio_encomienda_kg_clp == 9000
#Eliminar destino
    seleccionar_registro(vista, "Destino de prueba")
    vista.boton_eliminar.click()
    assert controlador.buscar_destino("Destino de prueba") is None
    assert vista.tabla.rowCount() == 13
def test_crud_grafico_aviones(qtbot, preparar_formularios):
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    vista = VistaAviones(controlador)
    qtbot.addWidget(vista)
#Registrar aeronave
    def completar_registro(dialogo):
        obtener_campo(dialogo, 0).setText("CC-XYZ")
        obtener_campo(dialogo, 1).setCurrentText("Cessna 310")
    preparar_formularios(completar_registro)
    vista.boton_registrar.click()
    assert controlador.buscar_avion("CC-XYZ") is not None
    assert vista.tabla.rowCount() == 4
#Actualizar aeronave
    seleccionar_registro(vista, "CC-XYZ")
    def completar_actualizacion(dialogo):
        obtener_campo(dialogo, 1).setCurrentText("LET 410 UVP-E20")
    preparar_formularios(completar_actualizacion)
    vista.boton_actualizar.click()
    avion = controlador.buscar_avion("CC-XYZ")
    assert avion.capacidad_pasajeros == 19
    assert avion.capacidad_carga_kg == 1800
#Eliminar aeronave
    seleccionar_registro(vista, "CC-XYZ")
    vista.boton_eliminar.click()
    assert controlador.buscar_avion("CC-XYZ") is None
    assert vista.tabla.rowCount() == 3