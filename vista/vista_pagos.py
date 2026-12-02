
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
    QHeaderView
)

from modelo.metodo_pago import MetodoPago


class VistaPagos(QWidget):

    def __init__(self, controlador=None):
        super().__init__()

        self.__controlador = controlador

        self.setWindowTitle("AeroChinquihue - Gestión de pagos")
        self.resize(850, 550)

        self.__crear_interfaz()
        self.__conectar_eventos()

        self.actualizar_tabla()

    def __crear_interfaz(self):

        layout_principal = QVBoxLayout()

        titulo = QLabel("GESTIÓN DE PAGOS")
        titulo.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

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
        self.input_monto.setPlaceholderText("Monto en CLP")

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

        layout_principal.addWidget(self.tabla)

        self.setLayout(layout_principal)

    def __conectar_eventos(self):

        self.boton_registrar.clicked.connect(
            self.registrar_pago
        )

    def registrar_pago(self):

        if self.__controlador is None:
            QMessageBox.warning(
                self,
                "Controlador no disponible",
                "La vista todavía no está conectada al controlador."
            )
            return

        QMessageBox.information(
            self,
            "Integración pendiente",
            "La interfaz está preparada. Falta conectar "
            "la operación con la reserva y el controlador de pagos."
        )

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
                "-",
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
