from PySide6.QtCore import QDate, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
    QFormLayout,
    QAbstractItemView,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class VistaEncomiendas(QWidget):
    solicitar_pago = Signal(str)

    def __init__(self, controlador_reservas=None, controlador_vuelos=None, parent=None) -> None:
        super().__init__(parent)
        self._controlador_reservas = controlador_reservas
        self._controlador_vuelos = controlador_vuelos
        self._construir_ui()
        self.cmb_vuelo.currentIndexChanged.connect(self._sugerir_entrega)
        self.cmb_vuelo.currentIndexChanged.connect(self._actualizar_cotizacion)
        self.cmb_cliente.currentIndexChanged.connect(self._actualizar_cotizacion)
        self.spin_peso.valueChanged.connect(self._actualizar_cotizacion)
        self.date_entrega.dateChanged.connect(self._actualizar_cotizacion)
        self.txt_codigo.textChanged.connect(self._actualizar_cotizacion)
        self.actualizar()

    def _construir_ui(self) -> None:
        self.setObjectName("pagina_reservas")
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(24, 20, 24, 20)
        layout_principal.setSpacing(10)

        titulo = QLabel("Gestión de encomiendas")
        titulo.setObjectName("titulo_pagina")
        encabezado = QHBoxLayout()
        encabezado.addWidget(titulo)
        encabezado.addStretch()
        self.btn_clientes = QPushButton("Gestionar clientes")
        encabezado.addWidget(self.btn_clientes)
        layout_principal.addLayout(encabezado)

        form = QFormLayout()
        self.txt_codigo = QLineEdit()
        self.txt_codigo.setPlaceholderText("Ej. ENC-001")

        self.cmb_cliente = QComboBox()
        self.cmb_vuelo = QComboBox()

        self.spin_peso = QDoubleSpinBox()
        self.spin_peso.setRange(0.1, 2000.0)
        self.spin_peso.setDecimals(2)
        self.spin_peso.setSingleStep(0.5)
        self.spin_peso.setSuffix(" kg")

        self.txt_destinatario = QLineEdit()
        self.txt_destinatario.setPlaceholderText("Nombre del destinatario")

        self.txt_tipo_bulto = QLineEdit()
        self.txt_tipo_bulto.setPlaceholderText("Ej. Caja, sobre, carga médica")

        self.txt_observacion = QLineEdit()
        self.txt_observacion.setPlaceholderText("Observación o recepción (opcional)")

        self.date_entrega = QDateEdit()
        self.date_entrega.setCalendarPopup(True)
        self.date_entrega.setDate(QDate.currentDate().addDays(1))

        self.lbl_cotizacion = QLabel("Cotización estimada: $0")
        self.lbl_cotizacion.setStyleSheet("font-weight: bold;")

        form.addRow("Código encomienda:", self.txt_codigo)
        form.addRow("Cliente remitente:", self.cmb_cliente)
        selector_vuelo = QHBoxLayout()
        selector_vuelo.addWidget(self.cmb_vuelo, 1)
        self.btn_sugerir_vuelo = QPushButton("Buscar disponible")
        self.btn_sugerir_vuelo.setToolTip("Busca el primer vuelo con capacidad para el peso indicado y el destino del vuelo seleccionado.")
        self.btn_sugerir_vuelo.clicked.connect(self._buscar_vuelo_disponible)
        selector_vuelo.addWidget(self.btn_sugerir_vuelo)
        form.addRow("Vuelo asignado:", selector_vuelo)
        form.addRow("Peso:", self.spin_peso)
        form.addRow("Destinatario:", self.txt_destinatario)
        form.addRow("Tipo de bulto:", self.txt_tipo_bulto)
        form.addRow("Observación:", self.txt_observacion)
        form.addRow("Entrega estimada:", self.date_entrega)
        form.addRow("Cotización:", self.lbl_cotizacion)
        layout_principal.addLayout(form)

        layout_acciones = QHBoxLayout()
        self.btn_cotizar = QPushButton("Cotizar")
        self.btn_crear = QPushButton("Crear encomienda")
        self.btn_confirmar = QPushButton("Confirmar")
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_limpiar = QPushButton("Limpiar")
        self.btn_ir_pago = QPushButton("Enviar a pago")
        self.btn_ir_pago.setEnabled(True)
        self.btn_crear.setObjectName("accion_primaria")
        self.btn_cancelar.setObjectName("accion_peligro")

        self.btn_cotizar.clicked.connect(self._on_cotizar)
        self.btn_crear.clicked.connect(self._on_crear)
        self.btn_confirmar.clicked.connect(self._on_confirmar)
        self.btn_cancelar.clicked.connect(self._on_cancelar)
        self.btn_limpiar.clicked.connect(self._on_limpiar)
        self.btn_ir_pago.clicked.connect(self._on_enviar_a_pago)

        layout_acciones.addWidget(self.btn_cotizar)
        layout_acciones.addWidget(self.btn_crear)
        layout_acciones.addWidget(self.btn_confirmar)
        layout_acciones.addWidget(self.btn_cancelar)
        layout_acciones.addWidget(self.btn_limpiar)
        layout_acciones.addWidget(self.btn_ir_pago)
        layout_principal.addLayout(layout_acciones)

        self.tabla = QTableWidget(0, 9)
        self.tabla.setHorizontalHeaderLabels(
            [
                "Código",
                "Cliente",
                "Vuelo",
                "Peso (kg)",
                "Destinatario",
                "Tipo bulto",
                "Estado",
                "Precio CLP",
                "Entrega estimada",
            ]
        )
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.cellClicked.connect(self._on_fila_seleccionada)
        layout_principal.addWidget(self.tabla)

    def actualizar(self) -> None:
        self._cargar_clientes_combo()
        self._cargar_vuelos_combo()
        self._cargar_encomiendas()
        self._actualizar_cotizacion()

    def _cargar_clientes_combo(self) -> None:
        actual = self.cmb_cliente.currentData()
        self.cmb_cliente.clear()
        clientes = []
        if self._controlador_reservas is not None:
            if hasattr(self._controlador_reservas, "listar_clientes"):
                clientes = list(self._controlador_reservas.listar_clientes())
            elif getattr(self._controlador_reservas, "gestor", None) is not None:
                clientes = list(self._controlador_reservas.gestor.listar_clientes())

        for cliente in clientes:
            es_dict = isinstance(cliente, dict)
            rut = str(cliente.get("rut", "") if es_dict else getattr(cliente, "rut", ""))
            nombre = str(cliente.get("nombre", "") if es_dict else getattr(cliente, "nombre", ""))
            self.cmb_cliente.addItem(f"{rut} - {nombre}", rut)

        if actual:
            idx = self.cmb_cliente.findData(actual)
            if idx >= 0:
                self.cmb_cliente.setCurrentIndex(idx)

    def _cargar_vuelos_combo(self) -> None:
        actual = self.cmb_vuelo.currentData()
        fecha_anterior = self.date_entrega.date()
        self.cmb_vuelo.clear()
        vuelos = []
        if self._controlador_vuelos is not None and hasattr(self._controlador_vuelos, "listar_vuelos"):
            vuelos = list(self._controlador_vuelos.listar_vuelos())
        elif self._controlador_reservas is not None:
            mapa = getattr(self._controlador_reservas, "_ControladorReservas__vuelos", None)
            if isinstance(mapa, dict):
                vuelos = list(mapa.values())

        for vuelo in vuelos:
            if hasattr(vuelo, "acepta_reservas") and not vuelo.acepta_reservas():
                continue
            es_dict = isinstance(vuelo, dict)
            codigo = str(vuelo.get("codigo", "") if es_dict else getattr(vuelo, "codigo", ""))
            destino = vuelo.get("destino", "") if es_dict else getattr(vuelo, "destino", "")
            nombre_destino = (
                destino.get("nombre", "")
                if isinstance(destino, dict)
                else getattr(destino, "nombre", str(destino))
            )
            etiqueta = f"{codigo} - {nombre_destino}".strip(" -")
            if not es_dict:
                etiqueta += f" | {vuelo.fecha:%d/%m} {vuelo.hora:%H:%M}"
            if not es_dict:
                etiqueta += f" | {vuelo.carga_disponible_kg()} kg libres"
            self.cmb_vuelo.addItem(etiqueta, codigo)

        if actual:
            idx = self.cmb_vuelo.findData(actual)
            if idx >= 0:
                self.cmb_vuelo.setCurrentIndex(idx)
                if fecha_anterior >= self.date_entrega.minimumDate():
                    self.date_entrega.setDate(fecha_anterior)

    def _cargar_encomiendas(self) -> None:
        self.tabla.setRowCount(0)
        if self._controlador_reservas is None:
            return

        if hasattr(self._controlador_reservas, "listar_reservas"):
            reservas = list(self._controlador_reservas.listar_reservas())
        elif getattr(self._controlador_reservas, "gestor", None) is not None:
            reservas = list(self._controlador_reservas.gestor.listar_reservas())
        else:
            reservas = []

        for item_res in reservas:
            es_dict = isinstance(item_res, dict)
            es_encomienda = (
                item_res.get("tipo") == "ReservaEncomienda" or "peso_kg" in item_res
                if es_dict
                else hasattr(item_res, "peso_kg")
            )
            if not es_encomienda:
                continue

            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            codigo = str(item_res.get("codigo", "") if es_dict else getattr(item_res, "codigo", ""))
            cliente_obj = (
                item_res.get("rut_cliente", "") if es_dict else getattr(item_res, "cliente", None)
            )
            cliente_txt = (
                f"{cliente_obj} - {item_res.get('nombre_cliente', '')}".strip(" -")
                if es_dict
                else f"{getattr(cliente_obj, 'rut', '')} - {getattr(cliente_obj, 'nombre', '')}".strip(" -")
            )
            vuelo_obj = (
                item_res.get("codigo_vuelo", "") if es_dict else getattr(item_res, "vuelo", None)
            )
            vuelo_txt = str(vuelo_obj) if es_dict else str(getattr(vuelo_obj, "codigo", ""))

            if es_dict:
                peso = str(item_res.get("peso_kg", ""))
                destinatario = str(item_res.get("destinatario", ""))
                tipo_bulto = str(item_res.get("tipo_bulto", ""))
                estado_obj = item_res.get("estado", "")
                estado_txt = getattr(estado_obj, "value", str(estado_obj))
                precio = item_res.get("precio_final_clp", item_res.get("precio_base_clp", 0))
            else:
                peso = str(getattr(item_res, "peso_kg", ""))
                destinatario = str(getattr(item_res, "destinatario", ""))
                tipo_bulto = str(getattr(item_res, "tipo_bulto", ""))
                estado_obj = getattr(item_res, "estado", "")
                estado_txt = getattr(estado_obj, "value", str(estado_obj))
                precio = (
                    item_res.calcular_precio_final()
                    if hasattr(item_res, "calcular_precio_final")
                    else 0
                )

            entrega = item_res.get("fecha_entrega_estimada") if es_dict else getattr(item_res, "fecha_entrega_estimada", None)
            entrega_txt = entrega.strftime("%d/%m/%Y") if hasattr(entrega, "strftime") else str(entrega or "-")
            valores = [
                codigo,
                cliente_txt,
                vuelo_txt,
                peso,
                destinatario,
                tipo_bulto,
                estado_txt,
                str(precio),
                entrega_txt,
            ]
            for col, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                if col in (3, 7):
                    celda.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(fila, col, celda)

    def _buscar_vuelo_disponible(self) -> None:
        if self._controlador_reservas is None:
            return
        vuelo = self._controlador_reservas.buscar_vuelo(self.cmb_vuelo.currentData())
        if vuelo is None:
            QMessageBox.warning(self, "Disponibilidad", "Seleccione un vuelo del destino solicitado.")
            return
        try:
            candidatos = self._controlador_reservas.buscar_vuelos_para_encomienda(vuelo.destino.nombre, str(self.spin_peso.value()))
            if not candidatos:
                QMessageBox.warning(self, "Disponibilidad", "No hay vuelos con capacidad suficiente para ese destino y peso.")
                return
            codigo = candidatos[0].codigo
            self._cargar_vuelos_combo()
            indice = self.cmb_vuelo.findData(codigo)
            if indice < 0:
                QMessageBox.warning(self, "Disponibilidad", "El vuelo sugerido ya no está disponible.")
                return
            self.cmb_vuelo.setCurrentIndex(indice)
            self._sugerir_entrega()
            self._actualizar_cotizacion()
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Disponibilidad", str(error))

    def _sugerir_entrega(self) -> None:
        if self._controlador_reservas is None:
            return
        vuelo = self._controlador_reservas.buscar_vuelo(self.cmb_vuelo.currentData())
        if vuelo is not None:
            fecha = QDate(vuelo.fecha.year, vuelo.fecha.month, vuelo.fecha.day)
            self.date_entrega.setMinimumDate(fecha)
            self.date_entrega.setDate(fecha)

    def _actualizar_cotizacion(self) -> None:
        codigo_vuelo = self.cmb_vuelo.currentData()
        rut_cliente = self.cmb_cliente.currentData()
        reserva = self._controlador_reservas.gestor.buscar_reserva(self.txt_codigo.text()) if self._controlador_reservas is not None else None
        if reserva is not None:
            if not hasattr(reserva, "peso_kg"):
                self.lbl_cotizacion.setText("El código corresponde a un pasaje, no a una encomienda.")
            else:
                self.lbl_cotizacion.setText(f"Precio de encomienda {reserva.codigo}: ${reserva.calcular_precio_final()} ({reserva.estado.value})")
            return
        if not codigo_vuelo or not rut_cliente or self._controlador_reservas is None:
            self.lbl_cotizacion.setText("Cotización estimada: $0")
            return

        vuelo = None
        if hasattr(self._controlador_reservas, "buscar_vuelo"):
            vuelo = self._controlador_reservas.buscar_vuelo(codigo_vuelo)
        elif self._controlador_vuelos is not None and hasattr(self._controlador_vuelos, "buscar_vuelo"):
            vuelo = self._controlador_vuelos.buscar_vuelo(codigo_vuelo)

        cliente = None
        if hasattr(self._controlador_reservas, "buscar_cliente"):
            cliente = self._controlador_reservas.buscar_cliente(rut_cliente)
        elif getattr(self._controlador_reservas, "gestor", None) is not None:
            cliente = self._controlador_reservas.gestor.buscar_cliente(rut_cliente)

        if vuelo is None or cliente is None:
            self.lbl_cotizacion.setText("Cotización estimada: $0")
            return

        try:
            from modelo.reserva_encomienda import ReservaEncomienda

            temp = ReservaEncomienda(
                codigo="COT-ENC",
                cliente=cliente,
                vuelo=vuelo,
                peso_kg=str(self.spin_peso.value()),
                destinatario=self.txt_destinatario.text().strip() or "Destinatario",
                tipo_bulto=self.txt_tipo_bulto.text().strip() or "General",
                observacion=self.txt_observacion.text().strip(),
                fecha_entrega_estimada=self.date_entrega.date().toPython(),
            )
            temp.establecer_emergencia(self._controlador_reservas.gestor.estado_emergencia)
            total = temp.calcular_precio_final()
            self.lbl_cotizacion.setText(f"Cotización estimada: ${total}")
        except (ValueError, TypeError):
            self.lbl_cotizacion.setText("Cotización estimada: no disponible")

    def _on_cotizar(self) -> None:
        self._actualizar_cotizacion()

    def _on_crear(self) -> None:
        if self._controlador_reservas is None:
            QMessageBox.warning(self, "Aviso", "No hay controlador de reservas conectado.")
            return
        rut_cliente = self.cmb_cliente.currentData()
        codigo_vuelo = self.cmb_vuelo.currentData()
        if not rut_cliente or not codigo_vuelo:
            QMessageBox.warning(self, "Validación", "Selecciona un cliente y un vuelo.")
            return
        try:
            self._controlador_reservas.crear_reserva_encomienda(
                codigo=self.txt_codigo.text().strip(),
                rut_cliente=rut_cliente,
                codigo_vuelo=codigo_vuelo,
                peso_kg=str(self.spin_peso.value()),
                destinatario=self.txt_destinatario.text().strip(),
                tipo_bulto=self.txt_tipo_bulto.text().strip(),
                observacion=self.txt_observacion.text().strip(),
                fecha_entrega_estimada=self.date_entrega.date().toPython(),
            )
            QMessageBox.information(self, "Éxito", "Encomienda registrada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _validar_codigo_encomienda(self, codigo: str) -> None:
        reserva = self._controlador_reservas.gestor.buscar_reserva(codigo)
        if reserva is None or not hasattr(reserva, "peso_kg"):
            raise ValueError("Seleccione un código de encomienda registrado.")

    def _on_confirmar(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo or self._controlador_reservas is None:
            QMessageBox.warning(self, "Validación", "Selecciona o ingresa un código de encomienda.")
            return
        try:
            self._validar_codigo_encomienda(codigo)
            self._controlador_reservas.confirmar_reserva(codigo)
            QMessageBox.information(self, "Éxito", "Encomienda confirmada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_cancelar(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo or self._controlador_reservas is None:
            QMessageBox.warning(self, "Validación", "Selecciona o ingresa un código de encomienda.")
            return
        try:
            self._validar_codigo_encomienda(codigo)
            self._controlador_reservas.cancelar_reserva(codigo)
            QMessageBox.information(self, "Éxito", "Encomienda cancelada y carga liberada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_enviar_a_pago(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo:
            QMessageBox.warning(self, "Validación", "Selecciona una encomienda para enviar a pago.")
            return
        if self._controlador_reservas is None:
            return
        try:
            self._validar_codigo_encomienda(codigo)
            self.solicitar_pago.emit(codigo)
        except ValueError as error:
            QMessageBox.warning(self, "Validación", str(error))

    def _on_limpiar(self) -> None:
        self.txt_codigo.clear()
        self.spin_peso.setValue(0.1)
        self.txt_destinatario.clear()
        self.txt_tipo_bulto.clear()
        self.txt_observacion.clear()
        self.date_entrega.setDate(QDate.currentDate().addDays(1))
        self.actualizar()

    def _on_fila_seleccionada(self, fila: int, _columna: int) -> None:
        item = self.tabla.item(fila, 0)
        if item is None or self._controlador_reservas is None:
            return
        reserva = self._controlador_reservas.gestor.buscar_reserva(item.text())
        if reserva is None or not hasattr(reserva, "peso_kg"):
            return
        self.txt_codigo.setText(reserva.codigo)
        self.cmb_cliente.setCurrentIndex(self.cmb_cliente.findData(reserva.cliente.rut))
        self.cmb_vuelo.setCurrentIndex(self.cmb_vuelo.findData(reserva.vuelo.codigo))
        self.spin_peso.setValue(float(reserva.peso_kg))
        self.txt_destinatario.setText(reserva.destinatario)
        self.txt_tipo_bulto.setText(reserva.tipo_bulto)
        self.txt_observacion.setText(reserva.observacion)
        if reserva.fecha_entrega_estimada is not None:
            fecha = QDate(reserva.fecha_entrega_estimada.year, reserva.fecha_entrega_estimada.month, reserva.fecha_entrega_estimada.day)
            if fecha < self.date_entrega.minimumDate():
                self.date_entrega.setMinimumDate(fecha)
            self.date_entrega.setDate(fecha)
        self._actualizar_cotizacion()
