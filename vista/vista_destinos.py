from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from controlador.controlador_vuelos import ControladorVuelos
from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QSpinBox, QDialogButtonBox, QMessageBox
from modelo.destino import Destino
from vista.utilidades import normalizar_texto
from PySide6.QtWidgets import QAbstractSpinBox

class VistaDestinos(QWidget):
    def __init__(self, controlador: ControladorVuelos) -> None:
        super().__init__()
        self.controlador = controlador
        self.crear_interfaz()
        self.actualizar_datos()
    def crear_interfaz(self) -> None:
#Distribución principal
        distribucion = QVBoxLayout(self)
        distribucion.setContentsMargins(30, 30, 30, 30)
        distribucion.setSpacing(20)
#Titulo y subtitulo
        titulo = QLabel("Gestión de destinos")
        titulo.setObjectName("titulo_pagina")
        subtitulo = QLabel("Administre los destinos y sus tarifas.")
        subtitulo.setObjectName("subtitulo_pagina")
        distribucion.addWidget(titulo)
        distribucion.addWidget(subtitulo)
#Botones de gestión
        botones = QHBoxLayout()
        self.boton_registrar = QPushButton("Registrar")
        self.boton_actualizar = QPushButton("Actualizar")
        self.boton_eliminar = QPushButton("Eliminar")
        self.boton_registrar.clicked.connect(self.registrar_destino)
        self.boton_actualizar.clicked.connect(self.actualizar_destino)
        self.boton_eliminar.clicked.connect(self.eliminar_destino)
        self.boton_registrar.setObjectName("boton_registrar")
        self.boton_actualizar.setObjectName("boton_actualizar")
        self.boton_eliminar.setObjectName("boton_eliminar")
        botones.addWidget(self.boton_registrar)
        botones.addWidget(self.boton_actualizar)
        botones.addWidget(self.boton_eliminar)
        botones.addStretch()
        distribucion.addLayout(botones)
#Buscador
        self.buscador = QLineEdit()
        self.buscador.setPlaceholderText("Buscar por destino o aeródromo...")
        self.buscador.setObjectName("buscador")
        self.buscador.setFixedHeight(36)
        self.buscador.setClearButtonEnabled(True)
        self.buscador.textChanged.connect(self.actualizar_datos)
        distribucion.addWidget(self.buscador)
#Tabla de destinos
        self.tabla = QTableWidget()
        self.tabla.setObjectName("tabla_destinos")
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Destino", "Precio pasaje", "Encomienda por kg", "Aeródromo de retiro"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setAlternatingRowColors(True)
        distribucion.addWidget(self.tabla, 1)
#Contador de resultados
        self.contador_resultados = QLabel()
        self.contador_resultados.setObjectName("contador_resultados")
        distribucion.addWidget(self.contador_resultados)
    def actualizar_datos(self) -> None:
        destinos = self.controlador.listar_destinos()
        total = len(destinos)
#Buscar por destino o aeródromo
        busqueda = normalizar_texto(self.buscador.text())
        if busqueda:
            destinos = [destino for destino in destinos if busqueda in normalizar_texto(destino.nombre) or busqueda in normalizar_texto(destino.aerodromo_retiro)]
#Actualizar tabla
        self.tabla.clearSelection()
        self.tabla.setRowCount(len(destinos))
        for fila, destino in enumerate(destinos):
            self.tabla.setItem(fila, 0, QTableWidgetItem(destino.nombre))
            self.tabla.setItem(fila, 1, QTableWidgetItem(f"${destino.precio_pasaje_clp:,}".replace(",", ".")))
            self.tabla.setItem(fila, 2, QTableWidgetItem(f"${destino.precio_encomienda_kg_clp:,}".replace(",", ".")))
            self.tabla.setItem(fila, 3, QTableWidgetItem(destino.aerodromo_retiro))
        self.contador_resultados.setText(f"Mostrando {len(destinos)} de {total} destinos")
    def registrar_destino(self) -> None:
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Registrar destino")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        nombre = QLineEdit()
        nombre.setPlaceholderText("Nombre del destino")
        precio_pasaje = QSpinBox()
        precio_pasaje.setRange(1, 10000000)
        precio_pasaje.setPrefix("$ ")
        precio_pasaje.setValue(20000)
        precio_encomienda = QSpinBox()
        precio_encomienda.setRange(1, 10000000)
        precio_encomienda.setPrefix("$ ")
        precio_encomienda.setValue(5000)
        precio_pasaje.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        precio_encomienda.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        aerodromo = QLineEdit()
        aerodromo.setPlaceholderText("Aeródromo de retiro")
#Distribución de los campos
        distribucion.addRow("Nombre:", nombre)
        distribucion.addRow("Precio pasaje:", precio_pasaje)
        distribucion.addRow("Encomienda por kg:", precio_encomienda)
        distribucion.addRow("Aeródromo:", aerodromo)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Registrar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Registrar destino
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            try:
                destino = Destino(nombre.text().strip(), precio_pasaje.value(), precio_encomienda.value(), aerodromo.text().strip())
            except (ValueError, TypeError) as error:
                QMessageBox.warning(self, "Error", str(error))
                continue
            if self.controlador.registrar_destino(destino):
                self.actualizar_datos()
                QMessageBox.information(self, "Registro exitoso", "El destino fue registrado correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo registrar el destino. Verifique que no exista.")
    def obtener_destino_seleccionado(self) -> Destino | None:
        filas = self.tabla.selectionModel().selectedRows()
        if not filas:
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar un destino.")
            return None
        fila = filas[0].row()
        nombre = self.tabla.item(fila, 0).text()
        return self.controlador.buscar_destino(nombre)
    def eliminar_destino(self) -> None:
        destino = self.obtener_destino_seleccionado()
        if destino is None:
            return
#Confirmación de eliminación
        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el destino {destino.nombre}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if respuesta != QMessageBox.StandardButton.Yes:
            return
#Eliminar destino
        if self.controlador.eliminar_destino(destino.nombre):
            self.actualizar_datos()
            QMessageBox.information(self, "Eliminación exitosa", "El destino fue eliminado correctamente.")
        else:
            QMessageBox.warning(self, "Error", "No se pudo eliminar el destino. Puede tener vuelos asociados.")
    def actualizar_destino(self) -> None:
        destino = self.obtener_destino_seleccionado()
        if destino is None:
            return
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Actualizar destino")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        nombre = QLabel(destino.nombre)
        aerodromo = QLabel(destino.aerodromo_retiro)
        precio_pasaje = QSpinBox()
        precio_pasaje.setRange(1, 10000000)
        precio_pasaje.setPrefix("$ ")
        precio_pasaje.setValue(destino.precio_pasaje_clp)
        precio_encomienda = QSpinBox()
        precio_encomienda.setRange(1, 10000000)
        precio_encomienda.setPrefix("$ ")
        precio_encomienda.setValue(destino.precio_encomienda_kg_clp)
#Distribución de los campos
        distribucion.addRow("Nombre:", nombre)
        distribucion.addRow("Precio pasaje:", precio_pasaje)
        distribucion.addRow("Encomienda por kg:", precio_encomienda)
        distribucion.addRow("Aeródromo:", aerodromo)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Actualizar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Actualizar destino
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            if self.controlador.actualizar_destino(destino.nombre, precio_pasaje.value(), precio_encomienda.value()):
                self.actualizar_datos()
                QMessageBox.information(self, "Actualización exitosa", "El destino fue actualizado correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo actualizar el destino.")
            