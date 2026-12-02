
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QDateEdit,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView,
    QGroupBox
)
from PySide6.QtCore import QDate


class VistaAdministracion(QWidget):

    def __init__(self, controlador=None):
        super().__init__()

        self.__controlador = controlador

        self.setWindowTitle("AeroChinquihue - Administración")
        self.resize(900, 600)

        self.__crear_interfaz()
        self.__conectar_eventos()

    def __crear_interfaz(self):
        layout_principal = QVBoxLayout()

        # Título
        titulo = QLabel("GESTIÓN DE ADMINISTRACIÓN")
        titulo.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )
        layout_principal.addWidget(titulo)

        # Selector de fecha
        grupo_fecha = QGroupBox("Seleccionar fecha")
        layout_fecha = QHBoxLayout()

        self.selector_fecha = QDateEdit()
        self.selector_fecha.setCalendarPopup(True)
        self.selector_fecha.setDate(QDate.currentDate())
        self.selector_fecha.setDisplayFormat("dd/MM/yyyy")

        layout_fecha.addWidget(QLabel("Fecha:"))
        layout_fecha.addWidget(self.selector_fecha)

        grupo_fecha.setLayout(layout_fecha)
        layout_principal.addWidget(grupo_fecha)

        # Botones de consultas
        layout_botones = QHBoxLayout()

        self.boton_ventas = QPushButton("Consultar ventas")
        self.boton_total = QPushButton("Consultar total")
        self.boton_vuelos = QPushButton("Vuelos en servicio")

        layout_botones.addWidget(self.boton_ventas)
        layout_botones.addWidget(self.boton_total)
        layout_botones.addWidget(self.boton_vuelos)

        layout_principal.addLayout(layout_botones)

        # Resultado del total
        self.label_total = QLabel("Total de ventas: $0")
        self.label_total.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )
        layout_principal.addWidget(self.label_total)

        # Tabla de resultados
        self.tabla = QTableWidget()

        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels([
            "Tipo",
            "Código",
            "Descripción",
            "Estado",
            "Monto"
        ])

        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.tabla.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout_principal.addWidget(self.tabla)

        self.setLayout(layout_principal)

    def __conectar_eventos(self):
        self.boton_ventas.clicked.connect(
            self.consultar_ventas
        )

        self.boton_total.clicked.connect(
            self.consultar_total
        )

        self.boton_vuelos.clicked.connect(
            self.consultar_vuelos
        )

    def __obtener_fecha(self):
        return self.selector_fecha.date().toPython()

    def consultar_ventas(self):
        if self.__controlador is None:
            QMessageBox.warning(
                self,
                "Error",
                "No se ha conectado el controlador de administración."
            )
            return

        try:
            fecha = self.__obtener_fecha()
            ventas = self.__controlador.ventas_diarias(fecha)

            self.tabla.setRowCount(0)

            for venta in ventas:
                fila = self.tabla.rowCount()
                self.tabla.insertRow(fila)

                datos = [
                    "Venta",
                    venta.codigo,
                    "Venta registrada",
                    "Exenta" if venta.exenta else "Normal",
                    f"${venta.obtener_monto():,}"
                ]

                for columna, dato in enumerate(datos):
                    self.tabla.setItem(
                        fila,
                        columna,
                        QTableWidgetItem(str(dato))
                    )

            self.label_total.setText(
                f"Ventas encontradas: {len(ventas)}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudieron consultar las ventas:\n{error}"
            )

    def consultar_total(self):
        if self.__controlador is None:
            QMessageBox.warning(
                self,
                "Error",
                "No se ha conectado el controlador de administración."
            )
            return

        try:
            fecha = self.__obtener_fecha()
            total = self.__controlador.total_ventas_diarias(fecha)

            self.label_total.setText(
                f"Total de ventas: ${total:,}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudo calcular el total:\n{error}"
            )

    def consultar_vuelos(self):
        if self.__controlador is None:
            QMessageBox.warning(
                self,
                "Error",
                "No se ha conectado el controlador de administración."
            )
            return

        try:
            fecha = self.__obtener_fecha()
            vuelos = self.__controlador.vuelos_en_servicio(fecha)

            self.tabla.setRowCount(0)

            for vuelo in vuelos:
                fila = self.tabla.rowCount()
                self.tabla.insertRow(fila)

                datos = [
                    "Vuelo",
                    vuelo.codigo,
                    str(vuelo.destino),
                    vuelo.estado.value,
                    "-"
                ]

                for columna, dato in enumerate(datos):
                    self.tabla.setItem(
                        fila,
                        columna,
                        QTableWidgetItem(str(dato))
                    )

            self.label_total.setText(
                f"Vuelos en servicio: {len(vuelos)}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudieron consultar los vuelos:\n{error}"
            )
