from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from controlador.controlador_vuelos import ControladorVuelos
from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QComboBox, QDateEdit, QTimeEdit, QDialogButtonBox, QMessageBox
from PySide6.QtCore import QDate, QTime
from modelo.vuelo import Vuelo
from modelo.estado_vuelo import EstadoVuelo
from PySide6.QtWidgets import QInputDialog
from PySide6.QtWidgets import QCheckBox
from vista.utilidades import normalizar_texto

class VistaVuelos(QWidget):
    def __init__(self, controlador: ControladorVuelos, administracion=None, gerente=None) -> None:
        super().__init__()
        self.controlador = controlador
        self.administracion = administracion
        self.gerente = gerente
        self.crear_interfaz()
        self.actualizar_datos()
    def crear_interfaz(self) -> None:
#Distribución principal
        distribucion = QVBoxLayout(self)
        distribucion.setContentsMargins(30, 30, 30, 30)
        distribucion.setSpacing(20)
#Titulo y subtitulo
        titulo = QLabel("Gestión de vuelos")
        titulo.setObjectName("titulo_pagina")
        subtitulo = QLabel("Administre los vuelos registrados en el sistema.")
        subtitulo.setObjectName("subtitulo_pagina")
        distribucion.addWidget(titulo)
        distribucion.addWidget(subtitulo)
#Botones de gestión
        botones = QHBoxLayout()
        self.boton_registrar = QPushButton("Registrar")
        self.boton_reprogramar = QPushButton("Reprogramar")
        self.boton_eliminar = QPushButton("Eliminar")
        self.boton_registrar.clicked.connect(self.registrar_vuelo)
        self.boton_reprogramar.clicked.connect(self.reprogramar_vuelo)
        self.boton_eliminar.clicked.connect(self.eliminar_vuelo)
        self.boton_registrar.setObjectName("boton_registrar")
        self.boton_reprogramar.setObjectName("boton_actualizar")
        self.boton_eliminar.setObjectName("boton_eliminar")
        botones.addWidget(self.boton_registrar)
        botones.addWidget(self.boton_reprogramar)
        botones.addWidget(self.boton_eliminar)
        self.boton_estado = QPushButton("Cambiar estado")
        self.boton_estado.setObjectName("boton_actualizar")
        self.boton_estado.clicked.connect(self.cambiar_estado_vuelo)
        botones.addWidget(self.boton_estado)
        botones.addStretch()
        distribucion.addLayout(botones)
#Filtro de vuelos
        filtros = QHBoxLayout()
        self.filtrar_fecha = QCheckBox("Filtrar por fecha")
        self.fecha_filtro = QDateEdit()
        self.fecha_filtro.setDate(QDate.currentDate())
        self.fecha_filtro.setCalendarPopup(True)
        self.fecha_filtro.setDisplayFormat("dd/MM/yyyy")
        self.fecha_filtro.setMinimumWidth(160)
        self.fecha_filtro.setFixedHeight(36)
        self.fecha_filtro.setEnabled(False)
        self.filtrar_fecha.toggled.connect(self.fecha_filtro.setEnabled)
        self.filtrar_fecha.toggled.connect(self.actualizar_datos)
        self.fecha_filtro.dateChanged.connect(self.actualizar_datos)
        filtros.addWidget(self.filtrar_fecha)
        filtros.addWidget(self.fecha_filtro)
        self.buscador = QLineEdit()
        self.buscador.setPlaceholderText("Buscar por código o destino...")
        self.buscador.setObjectName("buscador")
        self.buscador.setMinimumWidth(280)
        self.buscador.setFixedHeight(36)
        self.buscador.setClearButtonEnabled(True)
        self.buscador.textChanged.connect(self.actualizar_datos)
        filtros.addWidget(self.buscador)
        filtros.addStretch()
        distribucion.addLayout(filtros)
#Tabla de vuelos
        self.tabla = QTableWidget()
        self.tabla.setObjectName("tabla_vuelos")
        self.tabla.setColumnCount(9)
        self.tabla.setHorizontalHeaderLabels(["Código", "Destino", "Fecha", "Hora", "Aeronave", "Estado", "Asientos libres", "Carga libre (kg)", "Tipo"])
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
        vuelos = self.controlador.listar_vuelos()
        total = len(vuelos)
#Filtrar por fecha
        if self.filtrar_fecha.isChecked():
            fecha = self.fecha_filtro.date().toPython()
            vuelos = [vuelo for vuelo in vuelos if vuelo.fecha == fecha]
#Buscar por código o destino
        busqueda = normalizar_texto(self.buscador.text())
        if busqueda:
            vuelos = [vuelo for vuelo in vuelos if busqueda in normalizar_texto(vuelo.codigo) or busqueda in normalizar_texto(vuelo.destino.nombre)]
#Actualizar tabla
        self.tabla.clearSelection()
        self.tabla.setRowCount(len(vuelos))
        for fila, vuelo in enumerate(vuelos):
            self.tabla.setItem(fila, 0, QTableWidgetItem(vuelo.codigo))
            self.tabla.setItem(fila, 1, QTableWidgetItem(vuelo.destino.nombre))
            self.tabla.setItem(fila, 2, QTableWidgetItem(vuelo.fecha.strftime("%d/%m/%Y")))
            self.tabla.setItem(fila, 3, QTableWidgetItem(vuelo.hora.strftime("%H:%M")))
            self.tabla.setItem(fila, 4, QTableWidgetItem(vuelo.avion.matricula))
            self.tabla.setItem(fila, 5, QTableWidgetItem(vuelo.estado.name))
            self.tabla.setItem(fila, 6, QTableWidgetItem(str(vuelo.asientos_disponibles())))
            self.tabla.setItem(fila, 7, QTableWidgetItem(str(vuelo.carga_disponible_kg())))
            self.tabla.setItem(fila, 8, QTableWidgetItem("Extraordinario" if vuelo.extraordinario else "Regular"))
        self.contador_resultados.setText(f"Mostrando {len(vuelos)} de {total} vuelos")
    def registrar_vuelo(self) -> None:
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Registrar vuelo")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        codigo = QLineEdit()
        codigo.setPlaceholderText("CHQ-004")
        destino = QComboBox()
        avion = QComboBox()
        fecha = QDateEdit()
        fecha.setDate(QDate.currentDate())
        fecha.setCalendarPopup(True)
        fecha.setDisplayFormat("dd/MM/yyyy")
        hora = QTimeEdit()
        hora.setTime(QTime.currentTime())
        hora.setDisplayFormat("HH:mm")
#Cargar destinos y aeronaves
        for elemento in self.controlador.listar_destinos():
            destino.addItem(elemento.nombre, elemento)
        for elemento in self.controlador.listar_aviones():
            avion.addItem(f"{elemento.matricula} - {elemento.modelo}", elemento)
#Distribución de los campos
        distribucion.addRow("Código:", codigo)
        distribucion.addRow("Destino:", destino)
        distribucion.addRow("Aeronave:", avion)
        distribucion.addRow("Fecha:", fecha)
        distribucion.addRow("Hora:", hora)
        extraordinario = QCheckBox("Vuelo extraordinario")
        extraordinario.setEnabled(self.administracion is not None and self.gerente is not None)
        distribucion.addRow(extraordinario)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Registrar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Registrar vuelo
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            if not codigo.text().strip() or destino.currentData() is None or avion.currentData() is None:
                QMessageBox.warning(self, "Error", "Debe completar todos los campos.")
                continue
            try:
                vuelo = Vuelo(codigo.text().strip(), destino.currentData(), avion.currentData(), fecha.date().toPython(), hora.time().toPython(), extraordinario=extraordinario.isChecked())
            except (ValueError, TypeError) as error:
                QMessageBox.warning(self, "Error", str(error))
                continue
            try:
                registrado = (self.administracion.registrar_vuelo_extraordinario(vuelo, self.gerente)
                               if vuelo.extraordinario else self.controlador.registrar_vuelo(vuelo))
            except (ValueError, TypeError) as error:
                QMessageBox.warning(self, "Error", str(error))
                continue
            if registrado:
                self.actualizar_datos()
                QMessageBox.information(self, "Registro exitoso", "El vuelo fue registrado correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo registrar el vuelo. Verifique los datos ingresados.")
    def obtener_vuelo_seleccionado(self) -> Vuelo | None:
        filas = self.tabla.selectionModel().selectedRows()
        if not filas:
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar un vuelo.")
            return None
        fila = filas[0].row()
        codigo = self.tabla.item(fila, 0).text()
        return self.controlador.buscar_vuelo(codigo)
    def reprogramar_vuelo(self) -> None:
        vuelo = self.obtener_vuelo_seleccionado()
        if vuelo is None:
            return
#Creación del formulario
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Reprogramar vuelo")
        dialogo.setMinimumWidth(370)
        distribucion = QFormLayout(dialogo)
#Campos del formulario
        codigo = QLabel(vuelo.codigo)
        destino = QLabel(vuelo.destino.nombre)
        fecha = QDateEdit()
        fecha.setDate(QDate(vuelo.fecha.year, vuelo.fecha.month, vuelo.fecha.day))
        fecha.setCalendarPopup(True)
        fecha.setDisplayFormat("dd/MM/yyyy")
        hora = QTimeEdit()
        hora.setTime(QTime(vuelo.hora.hour, vuelo.hora.minute))
        hora.setDisplayFormat("HH:mm")
#Distribución de los campos
        distribucion.addRow("Código:", codigo)
        distribucion.addRow("Destino:", destino)
        distribucion.addRow("Nueva fecha:", fecha)
        distribucion.addRow("Nueva hora:", hora)
#Botones del formulario
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        botones.button(QDialogButtonBox.StandardButton.Ok).setText("Reprogramar")
        botones.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
        botones.accepted.connect(dialogo.accept)
        botones.rejected.connect(dialogo.reject)
        distribucion.addRow(botones)
#Actualizar vuelo
        while dialogo.exec() == QDialog.DialogCode.Accepted:
            if self.controlador.actualizar_vuelo(vuelo.codigo, fecha.date().toPython(), hora.time().toPython()):
                self.actualizar_datos()
                QMessageBox.information(self, "Actualización exitosa", "El vuelo fue reprogramado correctamente.")
                break
            QMessageBox.warning(self, "Error", "No se pudo reprogramar el vuelo.")
    def cambiar_estado_vuelo(self) -> None:
        vuelo = self.obtener_vuelo_seleccionado()
        if vuelo is None:
            return
        opciones = {
            EstadoVuelo.PROGRAMADO: ["EN_SERVICIO", "CANCELADO"],
            EstadoVuelo.REPROGRAMADO: ["EN_SERVICIO", "CANCELADO"],
            EstadoVuelo.EN_SERVICIO: ["FINALIZADO"]
        }.get(vuelo.estado, [])
        if not opciones:
            QMessageBox.warning(self, "Estado", "El vuelo ya no admite cambios de estado.")
            return
        estado, aceptado = QInputDialog.getItem(self, "Estado del vuelo", "Nuevo estado:", opciones, 0, False)
        if aceptado:
            try:
                vuelo.cambiar_estado(EstadoVuelo[estado])
                self.actualizar_datos()
            except (ValueError, TypeError) as error:
                QMessageBox.warning(self, "Error", str(error))
    def eliminar_vuelo(self) -> None:
        vuelo = self.obtener_vuelo_seleccionado()
        if vuelo is None:
            return
#Confirmación de eliminación
        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el vuelo {vuelo.codigo}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if respuesta != QMessageBox.StandardButton.Yes:
            return
#Eliminar vuelo
        if self.controlador.eliminar_vuelo(vuelo.codigo):
            self.actualizar_datos()
            QMessageBox.information(self, "Eliminación exitosa", "El vuelo fue eliminado correctamente.")
        else:
            QMessageBox.warning(self, "Error", "No se pudo eliminar el vuelo. Puede tener reservas asociadas.")
