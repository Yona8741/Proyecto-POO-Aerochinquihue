from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from controlador.controlador_vuelos import ControladorVuelos
from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QComboBox, QDialogButtonBox, QMessageBox
from modelo.avion import Avion, Cessna310, Cessna208Caravan, LET410UVPE20
from vista.utilidades import normalizar_texto

class VistaAviones(QWidget):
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
        titulo = QLabel("Gestión de aeronaves")
        titulo.setObjectName("titulo_pagina")
        subtitulo = QLabel("Administre las aeronaves y consulte sus capacidades.")
        subtitulo.setObjectName("subtitulo_pagina")
        distribucion.addWidget(titulo)
        distribucion.addWidget(subtitulo)
#Botones de gestión
        botones = QHBoxLayout()
        self.boton_registrar = QPushButton("Registrar")
        self.boton_actualizar = QPushButton("Actualizar")
        self.boton_eliminar = QPushButton("Eliminar")
        self.boton_registrar.clicked.connect(self.registrar_avion)
        self.boton_actualizar.clicked.connect(self.actualizar_avion)
        self.boton_eliminar.clicked.connect(self.eliminar_avion)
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
        self.buscador.setPlaceholderText("Buscar por matrícula o modelo...")
        self.buscador.setObjectName("buscador")
        self.buscador.setFixedHeight(36)
        self.buscador.setClearButtonEnabled(True)
        self.buscador.textChanged.connect(self.actualizar_datos)
        distribucion.addWidget(self.buscador)
#Tabla de aeronaves
        self.tabla = QTableWidget()
        self.tabla.setObjectName("tabla_aviones")
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Matrícula", "Modelo", "Capacidad de pasajeros", "Capacidad de carga"])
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
        aviones = self.controlador.listar_aviones()
        total = len(aviones)
#Buscar por matrícula o modelo
        busqueda = normalizar_texto(self.buscador.text())
        if busqueda:
            aviones = [avion for avion in aviones if busqueda in normalizar_texto(avion.matricula) or busqueda in normalizar_texto(avion.modelo)]
#Actualizar tabla
        self.tabla.clearSelection()
        self.tabla.setRowCount(len(aviones))
        for fila, avion in enumerate(aviones):
            self.tabla.setItem(fila, 0, QTableWidgetItem(avion.matricula))
            self.tabla.setItem(fila, 1, QTableWidgetItem(avion.modelo))
            self.tabla.setItem(fila, 2, QTableWidgetItem(str(avion.capacidad_pasajeros)))
            self.tabla.setItem(fila, 3, QTableWidgetItem(f"{avion.capacidad_carga_kg} kg"))
        self.contador_resultados.setText(f"Mostrando {len(aviones)} de {total} aeronaves")
    def registrar_avion(self) -> None:
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Registrar aeronave")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        matricula = QLineEdit()
        matricula.setPlaceholderText("CC-XYZ")
        modelo = QComboBox()
        modelo.addItem("Cessna 310", Cessna310)
        modelo.addItem("Cessna 208 Caravan", Cessna208Caravan)
        modelo.addItem("LET 410 UVP-E20", LET410UVPE20)
#Distribución de los campos
        distribucion.addRow("Matrícula:", matricula)
        distribucion.addRow("Modelo:", modelo)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Registrar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Registrar aeronave
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            try:
                clase_avion = modelo.currentData()
                avion = clase_avion(matricula.text().strip().upper())
            except (ValueError, TypeError) as error:
                QMessageBox.warning(self, "Error", str(error))
                continue
            if self.controlador.registrar_avion(avion):
                self.actualizar_datos()
                QMessageBox.information(self, "Registro exitoso", "La aeronave fue registrada correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo registrar la aeronave. Verifique que la matrícula no exista.")
    def obtener_avion_seleccionado(self) -> Avion | None:
        filas = self.tabla.selectionModel().selectedRows()
        if not filas:
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar una aeronave.")
            return None
        fila = filas[0].row()
        matricula = self.tabla.item(fila, 0).text()
        return self.controlador.buscar_avion(matricula)
    def actualizar_avion(self) -> None:
        avion = self.obtener_avion_seleccionado()
        if avion is None:
            return
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Actualizar aeronave")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        matricula = QLabel(avion.matricula)
        modelo = QComboBox()
        modelo.addItem("Cessna 310", Cessna310)
        modelo.addItem("Cessna 208 Caravan", Cessna208Caravan)
        modelo.addItem("LET 410 UVP-E20", LET410UVPE20)
        modelo.setCurrentText(avion.modelo)
#Distribución de los campos
        distribucion.addRow("Matrícula:", matricula)
        distribucion.addRow("Modelo:", modelo)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Actualizar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Actualizar aeronave
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            clase_avion = modelo.currentData()
            nuevo_avion = clase_avion(avion.matricula)
            if self.controlador.actualizar_avion(avion.matricula, nuevo_avion):
                self.actualizar_datos()
                QMessageBox.information(self, "Actualización exitosa", "La aeronave fue actualizada correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo actualizar la aeronave. Puede tener vuelos asociados.")
    def eliminar_avion(self) -> None:
        avion = self.obtener_avion_seleccionado()
        if avion is None:
            return
#Confirmación de eliminación
        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Está seguro de eliminar la aeronave {avion.matricula}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if respuesta != QMessageBox.StandardButton.Yes:
            return
#Eliminar aeronave
        if self.controlador.eliminar_avion(avion.matricula):
            self.actualizar_datos()
            QMessageBox.information(self, "Eliminación exitosa", "La aeronave fue eliminada correctamente.")
        else:
            QMessageBox.warning(self, "Error", "No se pudo eliminar la aeronave. Puede tener vuelos asociados.")
