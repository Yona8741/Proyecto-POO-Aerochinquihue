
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
    QGroupBox,
    QInputDialog
)
from PySide6.QtCore import QDate


class VistaAdministracion(QWidget):

    def __init__(self, controlador=None, gerente=None, gestor=None):
        super().__init__()

        self.__controlador = controlador
        self.__gerente = gerente
        self.__gestor = gestor
        self.setObjectName("pagina_reservas")

        self.setWindowTitle("AeroChinquihue - Administración")
        self.resize(1000, 650)

        self.__crear_interfaz()
        self.__conectar_eventos()
        self.__actualizar_boton_emergencia()

    def __crear_interfaz(self):
        layout_principal = QVBoxLayout()
        layout_principal.setContentsMargins(24, 20, 24, 20)
        layout_principal.setSpacing(10)

        titulo = QLabel("GESTIÓN DE ADMINISTRACIÓN")
        titulo.setObjectName("titulo_pagina")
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
        self.boton_vuelos = QPushButton("Vuelos operativos")
        self.boton_servicio = QPushButton("En servicio")
        self.boton_servicio.setToolTip("Muestra exclusivamente los vuelos cuyo estado es EN_SERVICIO.")

        layout_botones.addWidget(self.boton_ventas)
        layout_botones.addWidget(self.boton_total)
        layout_botones.addWidget(self.boton_vuelos)
        layout_botones.addWidget(self.boton_servicio)

        layout_principal.addLayout(layout_botones)

        # Botones administrativos
        layout_administracion = QHBoxLayout()

        self.boton_anular = QPushButton("Anular venta seleccionada")
        self.boton_emergencia = QPushButton("Activar emergencia")
        self.boton_descuento = QPushButton("Autorizar descuento")
        self.boton_ventas.setObjectName("accion_primaria")
        self.boton_anular.setObjectName("accion_peligro")
        self.boton_anular.setToolTip("Anula el registro comercial; no cancela la reserva ni devuelve dinero.")
        self.boton_descuento.setObjectName("accion_primaria")
        self.boton_descuento.clicked.connect(self.autorizar_descuento)

        layout_administracion.addWidget(self.boton_anular)
        layout_administracion.addWidget(self.boton_emergencia)
        layout_administracion.addWidget(self.boton_descuento)

        layout_principal.addLayout(layout_administracion)

        # Resultado
        self.label_total = QLabel("Total de ventas: $0")
        self.label_total.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )
        layout_principal.addWidget(self.label_total)

        self.label_emergencia = QLabel(
            "Estado de emergencia: DESACTIVADO"
        )
        self.label_emergencia.setStyleSheet(
            "font-size: 14px; font-weight: bold;"
        )
        layout_principal.addWidget(self.label_emergencia)

        # Tabla
        self.tabla = QTableWidget()
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().setVisible(False)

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

        self.tabla.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.tabla.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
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

        self.boton_vuelos.clicked.connect(lambda: self.consultar_vuelos())
        self.boton_servicio.clicked.connect(lambda: self.consultar_vuelos(solo_en_servicio=True))
        self.selector_fecha.dateChanged.connect(self.consultar_ventas)

        self.boton_anular.clicked.connect(
            self.anular_venta
        )

        self.boton_emergencia.clicked.connect(
            self.cambiar_estado_emergencia
        )

    def __obtener_fecha(self):
        return self.selector_fecha.date().toPython()

    def __validar_conexion(self):
        if self.__controlador is None:
            QMessageBox.warning(
                self,
                "Error",
                "No se ha conectado el controlador de administración."
            )
            return False

        return True

    def __validar_gerente(self):
        if self.__gerente is None:
            QMessageBox.warning(
                self,
                "Autorización requerida",
                "No se ha conectado un gerente para autorizar esta operación."
            )
            return False

        return True

    def __actualizar_boton_emergencia(self):
        if self.__controlador is None:
            return

        activo = self.__controlador.estado_emergencia

        if activo:
            self.boton_emergencia.setText("Desactivar emergencia")
            self.label_emergencia.setText(
                "Estado de emergencia: ACTIVADO"
            )
        else:
            self.boton_emergencia.setText("Activar emergencia")
            self.label_emergencia.setText(
                "Estado de emergencia: DESACTIVADO"
            )

    def actualizar(self):
        self.__actualizar_boton_emergencia()
        self.consultar_ventas()

    def autorizar_descuento(self):
        if not self.__validar_conexion() or not self.__validar_gerente() or self.__gestor is None:
            return
        codigo, aceptado = QInputDialog.getText(self, "Descuento excepcional", "Código de reserva pendiente:")
        if not aceptado:
            return
        reserva = self.__gestor.buscar_reserva(codigo)
        if reserva is None:
            QMessageBox.warning(self, "Error", "No existe la reserva.")
            return
        porcentaje, aceptado = QInputDialog.getDouble(self, "Descuento excepcional", "Porcentaje:", 10, 0.01, 100, 2)
        if not aceptado:
            return
        try:
            self.__controlador.aplicar_descuento_especial(reserva, self.__gerente, porcentaje)
            QMessageBox.information(self, "Descuento autorizado", "El nuevo importe se aplicará al confirmar la reserva.")
        except (ValueError, TypeError) as error:
            QMessageBox.warning(self, "Error", str(error))

    def consultar_ventas(self):
        if not self.__validar_conexion():
            return

        try:
            fecha = self.__obtener_fecha()
            ventas = self.__controlador.ventas_diarias(fecha)
            self.tabla.setHorizontalHeaderLabels(["Tipo", "Código", "Descripción", "Estado", "Monto"])
            self.boton_anular.setEnabled(True)
            self.tabla.clearSelection()
            self.tabla.setRowCount(0)

            for venta in ventas:
                fila = self.tabla.rowCount()
                self.tabla.insertRow(fila)

                anulada = self.__controlador.venta_esta_anulada(
                    venta.codigo
                )

                if anulada:
                    estado = "Anulada"
                else:
                    estado = "Exenta" if venta.exenta else "Normal"

                datos = [
                    "Venta",
                    venta.codigo,
                    self.__controlador.obtener_motivo_anulacion(venta.codigo) if anulada else "Venta registrada",
                    estado,
                    f"${venta.obtener_monto():,}"
                ]

                for columna, dato in enumerate(datos):
                    self.tabla.setItem(
                        fila,
                        columna,
                        QTableWidgetItem(str(dato))
                    )

            self.label_total.setText(
                f"Ventas encontradas: {len(ventas)} | Total vigente: ${self.__controlador.total_ventas_diarias(fecha):,}".replace(",", ".")
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudieron consultar las ventas:\n{error}"
            )

    def consultar_total(self):
        if not self.__validar_conexion():
            return

        try:
            fecha = self.__obtener_fecha()
            self.consultar_ventas()
            total = self.__controlador.total_ventas_diarias(fecha)

            self.label_total.setText(
                f"Total de ventas vigentes: ${total:,}".replace(",", ".")
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudo calcular el total:\n{error}"
            )

    def consultar_vuelos(self, solo_en_servicio: bool = False):
        if not self.__validar_conexion():
            return

        try:
            fecha = self.__obtener_fecha()
            vuelos = (self.__controlador.vuelos_en_servicio(fecha) if solo_en_servicio
                      else self.__controlador.vuelos_operativos(fecha))
            self.tabla.setHorizontalHeaderLabels(["Tipo", "Código", "Destino", "Estado", "Disponibilidad"])
            self.boton_anular.setEnabled(False)
            self.tabla.clearSelection()
            self.tabla.setRowCount(0)

            for vuelo in vuelos:
                fila = self.tabla.rowCount()
                self.tabla.insertRow(fila)

                datos = [
                    "Vuelo",
                    vuelo.codigo,
                    vuelo.destino.nombre,
                    vuelo.estado.value,
                    f"{vuelo.asientos_disponibles()} asientos / {vuelo.carga_disponible_kg()} kg"
                ]

                for columna, dato in enumerate(datos):
                    self.tabla.setItem(
                        fila,
                        columna,
                        QTableWidgetItem(str(dato))
                    )

            self.label_total.setText(
                f"Vuelos en servicio: {len(vuelos)}" if solo_en_servicio else f"Vuelos operativos: {len(vuelos)}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudieron consultar los vuelos:\n{error}"
            )

    def anular_venta(self):
        if not self.__validar_conexion():
            return

        if not self.__validar_gerente():
            return

        filas = self.tabla.selectionModel().selectedRows()

        if not filas:
            QMessageBox.warning(
                self,
                "Seleccionar venta",
                "Primero debes seleccionar una venta de la tabla."
            )
            return

        fila = filas[0].row()
        tipo = self.tabla.item(fila, 0).text()

        if tipo != "Venta":
            QMessageBox.warning(
                self,
                "Selección inválida",
                "Solo puedes anular una venta."
            )
            return

        codigo = self.tabla.item(fila, 1).text()

        if self.__controlador.venta_esta_anulada(codigo):
            QMessageBox.information(
                self,
                "Venta anulada",
                "Esta venta ya se encuentra anulada."
            )
            return

        motivo, aceptado = QInputDialog.getText(
            self,
            "Anular venta",
            "Ingresa el motivo de la anulación:"
        )

        if not aceptado:
            return

        if not motivo.strip():
            QMessageBox.warning(
                self,
                "Motivo requerido",
                "Debes ingresar un motivo para anular la venta."
            )
            return

        confirmacion = QMessageBox.question(
            self,
            "Confirmar anulación",
            f"¿Deseas anular la venta {codigo}?\nLa reserva no se cancela y no se realiza una devolución de dinero.",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmacion != QMessageBox.StandardButton.Yes:
            return

        try:
            resultado = self.__controlador.anular_venta(
                codigo,
                self.__gerente,
                motivo
            )

            if resultado:
                QMessageBox.information(
                    self,
                    "Anulación realizada",
                    f"La venta {codigo} fue anulada correctamente."
                )

                self.consultar_ventas()

            else:
                QMessageBox.warning(
                    self,
                    "Anulación no realizada",
                    "La venta ya estaba anulada."
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudo anular la venta:\n{error}"
            )

    def cambiar_estado_emergencia(self):
        if not self.__validar_conexion():
            return

        if not self.__validar_gerente():
            return

        try:
            estado_actual = self.__controlador.estado_emergencia
            nuevo_estado = not estado_actual

            accion = "activar" if nuevo_estado else "desactivar"

            confirmacion = QMessageBox.question(
                self,
                "Estado de emergencia",
                f"¿Confirmas que deseas {accion} el estado de emergencia?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No
            )

            if confirmacion != QMessageBox.StandardButton.Yes:
                return

            self.__controlador.establecer_estado_emergencia(
                nuevo_estado,
                self.__gerente
            )

            self.__actualizar_boton_emergencia()

            QMessageBox.information(
                self,
                "Estado actualizado",
                f"El estado de emergencia ahora está "
                f"{'ACTIVADO' if nuevo_estado else 'DESACTIVADO'}."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudo cambiar el estado de emergencia:\n{error}"
            )
