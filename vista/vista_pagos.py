
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QComboBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView, QAbstractItemView
)

from modelo.metodo_pago import MetodoPago
from modelo.pago import Pago
from modelo.estado_reserva import EstadoReserva


class VistaPagos(QWidget):

    def __init__(self, controlador=None, controlador_reservas=None):
        super().__init__()

        self.__controlador = controlador
        self.__controlador_reservas = controlador_reservas
        self.setObjectName("pagina_reservas")

        self.setWindowTitle("AeroChinquihue - Gestión de pagos")
        self.resize(850, 550)

        self.__crear_interfaz()
        self.__conectar_eventos()

        self.actualizar_tabla()

    def __crear_interfaz(self):

        layout_principal = QVBoxLayout()
        layout_principal.setContentsMargins(24, 20, 24, 20)
        layout_principal.setSpacing(10)

        titulo = QLabel("GESTIÓN DE PAGOS")
        titulo.setObjectName("titulo_pagina")

        layout_principal.addWidget(titulo)

        formulario = QFormLayout()

        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Ej: PAG001")

        self.input_reserva = QLineEdit()
        self.input_reserva.setPlaceholderText("Código de reserva")

        self.combo_metodo = QComboBox()

        for metodo in MetodoPago:
            self.combo_metodo.addItem(
                metodo.value,
                metodo
            )

        self.input_monto = QLineEdit()
        self.input_monto.setPlaceholderText("Monto calculado en CLP")
        self.input_monto.setReadOnly(True)

        self.input_referencia = QLineEdit()
        self.input_referencia.setPlaceholderText(
            "Referencia opcional"
        )

        formulario.addRow("Código de pago:", self.input_codigo)
        formulario.addRow("Código de reserva:", self.input_reserva)
        formulario.addRow("Método de pago:", self.combo_metodo)
        formulario.addRow("Monto (CLP):", self.input_monto)
        formulario.addRow("Referencia:", self.input_referencia)

        layout_principal.addLayout(formulario)

        self.boton_registrar = QPushButton("Registrar pago")
        self.boton_registrar.setObjectName("accion_primaria")
        layout_principal.addWidget(self.boton_registrar)

        subtitulo = QLabel("Pagos registrados")
        subtitulo.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )

        layout_principal.addWidget(subtitulo)

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(6)

        self.tabla.setHorizontalHeaderLabels([
            "Código",
            "Reserva",
            "Método",
            "Monto",
            "Estado",
            "Referencia"
        ])

        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setAlternatingRowColors(True)
        layout_principal.addWidget(self.tabla, 1)

        self.setLayout(layout_principal)

    def __conectar_eventos(self):
        self.input_reserva.textChanged.connect(self.actualizar_monto)

        self.boton_registrar.clicked.connect(
            self.registrar_pago
        )

    def preparar_reserva(self, codigo: str) -> None:
        self.input_reserva.setText(codigo)
        self.actualizar_monto()

    def actualizar_monto(self) -> None:
        reserva = self.__controlador_reservas.gestor.buscar_reserva(self.input_reserva.text()) if self.__controlador_reservas else None
        if reserva is None:
            self.input_monto.clear()
            self.input_codigo.clear()
            return
        self.input_monto.setText(str(reserva.calcular_total()))
        pago = self.__controlador.buscar_pago_reserva(reserva.codigo) if self.__controlador is not None else None
        self.input_codigo.setText(pago.codigo if pago is not None else f"PAG-{reserva.codigo}")

    def registrar_pago(self):
        if self.__controlador is None or self.__controlador_reservas is None:
            QMessageBox.warning(self, "Error", "No se ha conectado el controlador.")
            return
        reserva = self.__controlador_reservas.gestor.buscar_reserva(self.input_reserva.text())
        if reserva is None or reserva.estado != EstadoReserva.CONFIRMADA:
            QMessageBox.warning(self, "Error", "Seleccione una reserva confirmada.")
            return
        try:
            pago = None
            if reserva.calcular_total() > 0 and self.__controlador.buscar_pago_reserva(reserva.codigo) is None:
                pago = Pago(self.input_codigo.text().strip(), self.combo_metodo.currentData(),
                            reserva.calcular_total(), referencia=self.input_referencia.text().strip() or None)
            venta = self.__controlador.cobrar_reserva(reserva, pago)
            self.actualizar_tabla()
            self.input_referencia.clear()
            QMessageBox.information(self, "Venta registrada", f"Venta {venta.codigo}: ${venta.monto_clp:,}")
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Error", str(error))

    def actualizar_tabla(self):

        if self.__controlador is None:
            return

        if not hasattr(self.__controlador, "listar_pagos"):
            return

        pagos = self.__controlador.listar_pagos()

        self.tabla.setRowCount(len(pagos))

        for fila, pago in enumerate(pagos):

            datos = [
                pago.codigo,
                self.__controlador.codigo_reserva_pago(pago.codigo) or "-",
                pago.metodo.value,
                f"${pago.monto_clp:,}",
                pago.estado.value,
                pago.referencia or "-"
            ]

            for columna, valor in enumerate(datos):

                self.tabla.setItem(
                    fila,
                    columna,
                    QTableWidgetItem(str(valor))
                )
