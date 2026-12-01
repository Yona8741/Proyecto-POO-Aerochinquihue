from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QAbstractItemView,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class DialogoClientes(QWidget):
    def __init__(self, controlador_reservas=None, controlador_vuelos=None, parent=None) -> None:
        super().__init__(parent)
        self._controlador_reservas = controlador_reservas
        self._controlador_vuelos = controlador_vuelos
        self._construir_ui()
        self.actualizar()

    def _construir_ui(self) -> None:
        self.setObjectName("pagina_reservas")
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(24, 20, 24, 20)
        layout_principal.setSpacing(10)

        titulo = QLabel("Gestión de clientes")
        titulo.setObjectName("titulo_pagina")
        layout_principal.addWidget(titulo)

        layout_busqueda = QHBoxLayout()
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar por RUT o nombre...")
        btn_buscar = QPushButton("Buscar")
        btn_limpiar = QPushButton("Limpiar")
        btn_buscar.clicked.connect(self._on_buscar)
        btn_limpiar.clicked.connect(self._on_limpiar_formulario)
        layout_busqueda.addWidget(self.txt_buscar)
        layout_busqueda.addWidget(btn_buscar)
        layout_busqueda.addWidget(btn_limpiar)
        layout_principal.addLayout(layout_busqueda)

        form = QFormLayout()
        self.txt_rut = QLineEdit()
        self.txt_rut.setPlaceholderText("Ej. 12345678-9")

        self.txt_nombre = QLineEdit()
        self.txt_nombre.setPlaceholderText("Nombre completo")

        self.txt_telefono = QLineEdit()
        self.txt_telefono.setPlaceholderText("Ej. +56912345678")

        self.txt_correo = QLineEdit()
        self.txt_correo.setPlaceholderText("correo@ejemplo.cl")

        self.spin_vuelos = QSpinBox()
        self.spin_vuelos.setRange(0, 10000)

        self.chk_emergencia = QCheckBox("Personal de emergencias")

        form.addRow("RUT:", self.txt_rut)
        form.addRow("Nombre:", self.txt_nombre)
        form.addRow("Teléfono:", self.txt_telefono)
        form.addRow("Correo:", self.txt_correo)
        form.addRow("Vuelos realizados:", self.spin_vuelos)
        form.addRow("", self.chk_emergencia)
        layout_principal.addLayout(form)

        layout_botones = QHBoxLayout()
        self.btn_registrar = QPushButton("Registrar")
        self.btn_actualizar = QPushButton("Actualizar")
        self.btn_eliminar = QPushButton("Eliminar")

        self.btn_registrar.clicked.connect(self._on_registrar)
        self.btn_actualizar.clicked.connect(self._on_actualizar)
        self.btn_eliminar.clicked.connect(self._on_eliminar)

        layout_botones.addWidget(self.btn_registrar)
        layout_botones.addWidget(self.btn_actualizar)
        layout_botones.addWidget(self.btn_eliminar)
        layout_principal.addLayout(layout_botones)

        self.tabla = QTableWidget(0, 6)
        self.tabla.setHorizontalHeaderLabels(
            ["RUT", "Nombre", "Teléfono", "Correo", "Vuelos", "Emergencias"]
        )
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.cellClicked.connect(self._on_fila_seleccionada)
        layout_principal.addWidget(self.tabla)

    def actualizar(self) -> None:
        self._cargar_tabla(self._obtener_clientes())

    def _obtener_clientes(self) -> list:
        if self._controlador_reservas is None:
            return []
        if hasattr(self._controlador_reservas, "listar_clientes"):
            return list(self._controlador_reservas.listar_clientes())
        gestor = getattr(self._controlador_reservas, "gestor", None)
        if gestor is not None and hasattr(gestor, "listar_clientes"):
            return list(gestor.listar_clientes())
        return []

    def _cargar_tabla(self, clientes: list) -> None:
        self.tabla.setRowCount(0)
        for cliente in clientes:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            es_dict = isinstance(cliente, dict)
            rut = cliente.get("rut", "") if es_dict else getattr(cliente, "rut", "")
            nombre = cliente.get("nombre", "") if es_dict else getattr(cliente, "nombre", "")
            telefono = cliente.get("telefono", "") if es_dict else getattr(cliente, "telefono", "")
            correo = cliente.get("correo", "") if es_dict else getattr(cliente, "correo", "")
            vuelos = (
                cliente.get("vuelos_realizados", 0)
                if es_dict
                else getattr(cliente, "vuelos_realizados", 0)
            )
            emergencia = (
                cliente.get("emergencias", cliente.get("es_personal_emergencias", False))
                if es_dict
                else getattr(cliente, "es_personal_emergencias", False)
            )

            valores = [
                str(rut),
                str(nombre),
                str(telefono),
                str(correo),
                str(vuelos),
                "Sí" if emergencia else "No",
            ]
            for col, texto in enumerate(valores):
                item = QTableWidgetItem(texto)
                if col == 4:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(fila, col, item)

    def _on_fila_seleccionada(self, fila: int, _columna: int) -> None:
        item_rut = self.tabla.item(fila, 0)
        item_nombre = self.tabla.item(fila, 1)
        item_telefono = self.tabla.item(fila, 2)
        item_correo = self.tabla.item(fila, 3)
        item_vuelos = self.tabla.item(fila, 4)
        item_emergencia = self.tabla.item(fila, 5)

        if item_rut:
            self.txt_rut.setText(item_rut.text())
        if item_nombre:
            self.txt_nombre.setText(item_nombre.text())
        if item_telefono:
            self.txt_telefono.setText(item_telefono.text())
        if item_correo:
            self.txt_correo.setText(item_correo.text())
        if item_vuelos and item_vuelos.text().isdigit():
            self.spin_vuelos.setValue(int(item_vuelos.text()))
        if item_emergencia:
            self.chk_emergencia.setChecked(item_emergencia.text() == "Sí")

    def _on_buscar(self) -> None:
        termino = self.txt_buscar.text().strip().lower()
        clientes = self._obtener_clientes()
        if not termino:
            self._cargar_tabla(clientes)
            return

        filtrados = []
        for cliente in clientes:
            es_dict = isinstance(cliente, dict)
            rut = str(cliente.get("rut", "") if es_dict else getattr(cliente, "rut", ""))
            nombre = str(cliente.get("nombre", "") if es_dict else getattr(cliente, "nombre", ""))
            if termino in rut.lower() or termino in nombre.lower():
                filtrados.append(cliente)
        self._cargar_tabla(filtrados)

    def _on_registrar(self) -> None:
        if self._controlador_reservas is None:
            QMessageBox.warning(self, "Aviso", "No hay controlador de reservas conectado.")
            return
        try:
            self._controlador_reservas.registrar_cliente(
                rut=self.txt_rut.text().strip(),
                nombre=self.txt_nombre.text().strip(),
                telefono=self.txt_telefono.text().strip(),
                correo=self.txt_correo.text().strip(),
                vuelos_realizados=self.spin_vuelos.value(),
                es_personal_emergencias=self.chk_emergencia.isChecked(),
            )
            QMessageBox.information(self, "Éxito", "Cliente registrado correctamente.")
            self.actualizar()
            self._on_limpiar_formulario()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_actualizar(self) -> None:
        if self._controlador_reservas is None:
            QMessageBox.warning(self, "Aviso", "No hay controlador de reservas conectado.")
            return
        rut = self.txt_rut.text().strip()
        if not rut:
            QMessageBox.warning(self, "Validación", "Ingresa o selecciona un RUT para actualizar.")
            return
        try:
            if hasattr(self._controlador_reservas, "actualizar_cliente"):
                datos = {
                    "nombre": self.txt_nombre.text().strip(),
                    "telefono": self.txt_telefono.text().strip(),
                    "correo": self.txt_correo.text().strip(),
                    "vuelos_realizados": self.spin_vuelos.value(),
                    "es_personal_emergencias": self.chk_emergencia.isChecked(),
                }
                self._controlador_reservas.actualizar_cliente(rut, datos)
                QMessageBox.information(self, "Éxito", "Cliente actualizado correctamente.")
                self.actualizar()
            else:
                QMessageBox.information(
                    self,
                    "Información",
                    "La actualización directa de clientes aún no está habilitada en el controlador.",
                )
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_eliminar(self) -> None:
        if self._controlador_reservas is None:
            QMessageBox.warning(self, "Aviso", "No hay controlador de reservas conectado.")
            return
        rut = self.txt_rut.text().strip()
        if not rut:
            QMessageBox.warning(self, "Validación", "Ingresa o selecciona un RUT para eliminar.")
            return
        try:
            if hasattr(self._controlador_reservas, "eliminar_cliente"):
                self._controlador_reservas.eliminar_cliente(rut)
                QMessageBox.information(self, "Éxito", "Cliente eliminado correctamente.")
                self.actualizar()
                self._on_limpiar_formulario()
            else:
                QMessageBox.information(
                    self,
                    "Información",
                    "La eliminación de clientes aún no está habilitada en el controlador.",
                )
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_limpiar_formulario(self) -> None:
        self.txt_buscar.clear()
        self.txt_rut.clear()
        self.txt_nombre.clear()
        self.txt_telefono.clear()
        self.txt_correo.clear()
        self.spin_vuelos.setValue(0)
        self.chk_emergencia.setChecked(False)
        self.actualizar()
