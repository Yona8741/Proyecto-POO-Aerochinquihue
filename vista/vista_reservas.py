from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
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


class VistaReservas(QWidget):
    solicitar_pago = Signal(str)

    def __init__(self, controlador_reservas=None, controlador_vuelos=None, parent=None) -> None:
        super().__init__(parent)
        self._controlador_reservas = controlador_reservas
        self._controlador_vuelos = controlador_vuelos
        self._construir_ui()
        self.cmb_cliente.currentIndexChanged.connect(self._actualizar_cotizacion_rapida)
        self.cmb_vuelo.currentIndexChanged.connect(self._actualizar_cotizacion_rapida)
        self.txt_asiento.textChanged.connect(self._actualizar_cotizacion_rapida)
        self.txt_codigo.textChanged.connect(self._actualizar_cotizacion_rapida)
        self.actualizar()

    def _construir_ui(self) -> None:
        self.setObjectName("pagina_reservas")
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(24, 20, 24, 20)
        layout_principal.setSpacing(10)

        titulo = QLabel("Reserva de pasajes y gestión de reservas")
        titulo.setObjectName("titulo_pagina")
        encabezado = QHBoxLayout()
        encabezado.addWidget(titulo)
        encabezado.addStretch()
        self.btn_clientes = QPushButton("Gestionar clientes")
        encabezado.addWidget(self.btn_clientes)
        layout_principal.addLayout(encabezado)

        layout_filtro = QHBoxLayout()
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar por código, cliente o vuelo...")

        self.cmb_estado = QComboBox()
        self.cmb_estado.addItem("Todos", None)
        self.cmb_estado.addItem("Pendiente", "PENDIENTE")
        self.cmb_estado.addItem("Confirmada", "CONFIRMADA")
        self.cmb_estado.addItem("Cancelada", "CANCELADA")

        btn_buscar = QPushButton("Filtrar")
        btn_limpiar = QPushButton("Limpiar")
        btn_buscar.clicked.connect(self._on_filtrar)
        btn_limpiar.clicked.connect(self._on_limpiar)

        layout_filtro.addWidget(self.txt_buscar)
        layout_filtro.addWidget(self.cmb_estado)
        layout_filtro.addWidget(btn_buscar)
        layout_filtro.addWidget(btn_limpiar)
        layout_principal.addLayout(layout_filtro)

        form = QFormLayout()
        self.txt_codigo = QLineEdit()
        self.txt_codigo.setPlaceholderText("Ej. RES-001")

        self.cmb_cliente = QComboBox()
        self.cmb_vuelo = QComboBox()

        self.txt_asiento = QLineEdit()
        self.txt_asiento.setPlaceholderText("Ej. 1")

        self.lbl_cotizacion = QLabel("Cotización estimada: $0")
        self.lbl_cotizacion.setStyleSheet("font-weight: bold;")

        form.addRow("Código reserva:", self.txt_codigo)
        form.addRow("Cliente:", self.cmb_cliente)
        form.addRow("Vuelo:", self.cmb_vuelo)
        form.addRow("Asiento:", self.txt_asiento)
        self.lbl_asientos = QLabel("Seleccione un vuelo.")
        self.lbl_asientos.setWordWrap(True)
        form.addRow("Asientos libres:", self.lbl_asientos)
        form.addRow("Cotización:", self.lbl_cotizacion)
        layout_principal.addLayout(form)

        layout_acciones = QHBoxLayout()
        self.btn_cotizar = QPushButton("Cotizar")
        self.btn_crear = QPushButton("Crear reserva")
        self.btn_confirmar = QPushButton("Confirmar")
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_ir_pago = QPushButton("Enviar a pago")
        self.btn_ir_pago.setEnabled(True)
        self.btn_crear.setObjectName("accion_primaria")
        self.btn_cancelar.setObjectName("accion_peligro")

        self.btn_cotizar.clicked.connect(self._on_cotizar)
        self.btn_crear.clicked.connect(self._on_crear_reserva)
        self.btn_confirmar.clicked.connect(self._on_confirmar)
        self.btn_cancelar.clicked.connect(self._on_cancelar)
        self.btn_ir_pago.clicked.connect(self._on_enviar_a_pago)

        layout_acciones.addWidget(self.btn_cotizar)
        layout_acciones.addWidget(self.btn_crear)
        layout_acciones.addWidget(self.btn_confirmar)
        layout_acciones.addWidget(self.btn_cancelar)
        layout_acciones.addWidget(self.btn_ir_pago)
        layout_principal.addLayout(layout_acciones)

        self.tabla = QTableWidget(0, 7)
        self.tabla.setHorizontalHeaderLabels(
            ["Código", "Tipo", "Cliente", "Vuelo", "Asiento / Detalle", "Estado", "Precio CLP"]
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
        self._on_filtrar()
        self._actualizar_cotizacion_rapida()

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
                etiqueta += f" | {vuelo.asientos_disponibles()} libres"
            self.cmb_vuelo.addItem(etiqueta, codigo)

        if actual:
            idx = self.cmb_vuelo.findData(actual)
            if idx >= 0:
                self.cmb_vuelo.setCurrentIndex(idx)

    def _obtener_reservas(self) -> list:
        if self._controlador_reservas is None:
            return []
        if hasattr(self._controlador_reservas, "listar_reservas"):
            return list(self._controlador_reservas.listar_reservas())
        gestor = getattr(self._controlador_reservas, "gestor", None)
        if gestor is not None and hasattr(gestor, "listar_reservas"):
            return list(gestor.listar_reservas())
        return []

    def _cargar_reservas(self, reservas: list) -> None:
        self.tabla.setRowCount(0)
        for reserva in reservas:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            es_dict = isinstance(reserva, dict)
            codigo = str(reserva.get("codigo", "") if es_dict else getattr(reserva, "codigo", ""))
            tipo = (
                str(reserva.get("tipo", ""))
                if es_dict
                else type(reserva).__name__
            )
            cliente_obj = reserva.get("rut_cliente", "") if es_dict else getattr(reserva, "cliente", None)
            cliente_txt = (
                f"{cliente_obj} - {reserva.get('nombre_cliente', '')}".strip(" -")
                if es_dict
                else f"{getattr(cliente_obj, 'rut', '')} - {getattr(cliente_obj, 'nombre', '')}".strip(" -")
            )
            vuelo_obj = reserva.get("codigo_vuelo", "") if es_dict else getattr(reserva, "vuelo", None)
            vuelo_txt = str(vuelo_obj) if es_dict else str(getattr(vuelo_obj, "codigo", ""))

            if es_dict:
                detalle = str(reserva.get("asiento", f"{reserva.get('peso_kg', '')} kg"))
                estado_obj = reserva.get("estado", "")
                estado_txt = getattr(estado_obj, "value", str(estado_obj))
                precio = reserva.get("precio_final_clp", reserva.get("precio_base_clp", 0))
            else:
                detalle = str(getattr(reserva, "asiento", f"{getattr(reserva, 'peso_kg', '')} kg"))
                estado_obj = getattr(reserva, "estado", "")
                estado_txt = getattr(estado_obj, "value", str(estado_obj))
                precio = (
                    reserva.calcular_precio_final()
                    if hasattr(reserva, "calcular_precio_final")
                    else 0
                )

            valores = [
                codigo,
                tipo,
                cliente_txt,
                vuelo_txt,
                detalle,
                estado_txt,
                str(precio),
            ]
            for col, texto in enumerate(valores):
                item = QTableWidgetItem(texto)
                if col == 6:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(fila, col, item)

    def _actualizar_cotizacion_rapida(self) -> None:
        codigo_vuelo = self.cmb_vuelo.currentData()
        rut_cliente = self.cmb_cliente.currentData()
        vuelo_actual = self._controlador_reservas.buscar_vuelo(codigo_vuelo) if self._controlador_reservas is not None else None
        libres = [str(n) for n in range(1, vuelo_actual.avion.capacidad_pasajeros + 1) if vuelo_actual.asiento_disponible(str(n))] if vuelo_actual is not None else []
        self.lbl_asientos.setText(", ".join(libres) if libres else ("Sin asientos disponibles" if vuelo_actual is not None else "Seleccione un vuelo."))
        reserva = self._controlador_reservas.gestor.buscar_reserva(self.txt_codigo.text()) if self._controlador_reservas is not None else None
        if reserva is not None:
            self.lbl_cotizacion.setText(f"Precio de reserva {reserva.codigo}: ${reserva.calcular_precio_final()} ({reserva.estado.value})")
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
            from modelo.reserva_pasaje import ReservaPasaje

            temp = ReservaPasaje(
                codigo="COT-TEMP",
                cliente=cliente,
                vuelo=vuelo,
                asiento=self.txt_asiento.text().strip() or "1",
            )
            temp.establecer_emergencia(self._controlador_reservas.gestor.estado_emergencia)
            total = temp.calcular_precio_final()
            self.lbl_cotizacion.setText(f"Cotización estimada: ${total}")
        except (ValueError, TypeError):
            self.lbl_cotizacion.setText("Cotización estimada: no disponible")

    def _on_cotizar(self) -> None:
        self._actualizar_cotizacion_rapida()

    def _on_crear_reserva(self) -> None:
        if self._controlador_reservas is None:
            QMessageBox.warning(self, "Aviso", "No hay controlador de reservas conectado.")
            return
        rut_cliente = self.cmb_cliente.currentData()
        codigo_vuelo = self.cmb_vuelo.currentData()
        if not rut_cliente or not codigo_vuelo:
            QMessageBox.warning(self, "Validación", "Selecciona un cliente y un vuelo.")
            return
        try:
            self._controlador_reservas.crear_reserva_pasaje(
                codigo=self.txt_codigo.text().strip(),
                rut_cliente=rut_cliente,
                codigo_vuelo=codigo_vuelo,
                asiento=self.txt_asiento.text().strip(),
            )
            QMessageBox.information(self, "Éxito", "Reserva de pasaje creada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_confirmar(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo or self._controlador_reservas is None:
            QMessageBox.warning(self, "Validación", "Selecciona o ingresa un código de reserva.")
            return
        try:
            self._controlador_reservas.confirmar_reserva(codigo)
            QMessageBox.information(self, "Éxito", "Reserva confirmada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_cancelar(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo or self._controlador_reservas is None:
            QMessageBox.warning(self, "Validación", "Selecciona o ingresa un código de reserva.")
            return
        try:
            self._controlador_reservas.cancelar_reserva(codigo)
            QMessageBox.information(self, "Éxito", "Reserva cancelada y capacidad actualizada.")
            self.actualizar()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Validación", str(exc))

    def _on_enviar_a_pago(self) -> None:
        codigo = self.txt_codigo.text().strip()
        if not codigo:
            QMessageBox.warning(self, "Validación", "Selecciona una reserva para enviar a pago.")
            return
        self.solicitar_pago.emit(codigo)

    def _on_filtrar(self) -> None:
        texto = self.txt_buscar.text().strip().lower()
        estado_filtro = self.cmb_estado.currentData()
        reservas = self._obtener_reservas()
        filtradas = []

        for reserva in reservas:
            es_dict = isinstance(reserva, dict)
            codigo = str(reserva.get("codigo", "") if es_dict else getattr(reserva, "codigo", ""))
            cliente_obj = reserva.get("rut_cliente", "") if es_dict else getattr(reserva, "cliente", None)
            cliente_txt = (
                f"{cliente_obj} {reserva.get('nombre_cliente', '')}"
                if es_dict
                else f"{getattr(cliente_obj, 'rut', '')} {getattr(cliente_obj, 'nombre', '')}"
            )
            vuelo_obj = reserva.get("codigo_vuelo", "") if es_dict else getattr(reserva, "vuelo", None)
            vuelo_txt = str(vuelo_obj) if es_dict else str(getattr(vuelo_obj, "codigo", ""))

            estado_obj = reserva.get("estado", "") if es_dict else getattr(reserva, "estado", "")
            estado_txt = getattr(estado_obj, "value", str(estado_obj)).upper()

            if estado_filtro and estado_txt != str(estado_filtro).upper():
                continue

            if texto and texto not in f"{codigo} {cliente_txt} {vuelo_txt}".lower():
                continue

            filtradas.append(reserva)

        self._cargar_reservas(filtradas)

    def _on_limpiar(self) -> None:
        self.txt_buscar.clear()
        self.cmb_estado.setCurrentIndex(0)
        self.txt_codigo.clear()
        self.txt_asiento.clear()
        self.actualizar()

    def _on_fila_seleccionada(self, fila: int, _columna: int) -> None:
        item = self.tabla.item(fila, 0)
        if item is None or self._controlador_reservas is None:
            return
        reserva = self._controlador_reservas.gestor.buscar_reserva(item.text())
        if reserva is None:
            return
        self.txt_codigo.setText(reserva.codigo)
        self.cmb_cliente.setCurrentIndex(self.cmb_cliente.findData(reserva.cliente.rut))
        self.cmb_vuelo.setCurrentIndex(self.cmb_vuelo.findData(reserva.vuelo.codigo))
        self.txt_asiento.setText(getattr(reserva, "asiento", ""))
        self._actualizar_cotizacion_rapida()
