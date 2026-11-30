from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from controlador.controlador_vuelos import ControladorVuelos

class VistaPrincipal(QWidget):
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
        titulo = QLabel("Panel principal")
        titulo.setObjectName("titulo_pagina")
        subtitulo = QLabel("Bienvenido al sistema de gestión aérea.")
        subtitulo.setObjectName("subtitulo_pagina")
        distribucion.addWidget(titulo)
        distribucion.addWidget(subtitulo)
#Tarjetas de información
        tarjetas = QHBoxLayout()
        tarjetas.setSpacing(15)
        self.tarjeta_vuelos, self.total_vuelos = self.crear_tarjeta("Vuelos")
        self.tarjeta_destinos, self.total_destinos = self.crear_tarjeta("Destinos")
        self.tarjeta_aviones, self.total_aviones = self.crear_tarjeta("Aeronaves")
        tarjetas.addWidget(self.tarjeta_vuelos)
        tarjetas.addWidget(self.tarjeta_destinos)
        tarjetas.addWidget(self.tarjeta_aviones)
        distribucion.addLayout(tarjetas)
#Resumen de vuelos
        titulo_vuelos = QLabel("Resumen de vuelos")
        titulo_vuelos.setObjectName("titulo_seccion")
        distribucion.addWidget(titulo_vuelos)
        self.tabla_vuelos = self.crear_tabla_vuelos()
        distribucion.addWidget(self.tabla_vuelos, 1)

    def crear_tarjeta(self, nombre: str) -> tuple[QFrame, QLabel]:
        tarjeta = QFrame()
        tarjeta.setObjectName("tarjeta")
        tarjeta.setMinimumHeight(140)
        distribucion = QVBoxLayout(tarjeta)
        distribucion.setContentsMargins(20, 20, 20, 20)
        titulo = QLabel(nombre)
        titulo.setObjectName("titulo_tarjeta")
        cantidad = QLabel("0")
        cantidad.setObjectName("cantidad_tarjeta")
        distribucion.addWidget(titulo)
        distribucion.addWidget(cantidad)
        return tarjeta, cantidad
    def actualizar_datos(self) -> None:
        vuelos = self.controlador.listar_vuelos()
        self.total_vuelos.setText(str(len(vuelos)))
        self.total_destinos.setText(str(len(self.controlador.listar_destinos())))
        self.total_aviones.setText(str(len(self.controlador.listar_aviones())))
#Actualizar tabla de vuelos
        self.tabla_vuelos.setRowCount(len(vuelos))
        for fila, vuelo in enumerate(vuelos):
            self.tabla_vuelos.setItem(fila, 0, QTableWidgetItem(vuelo.codigo))
            self.tabla_vuelos.setItem(fila, 1, QTableWidgetItem(vuelo.destino.nombre))
            self.tabla_vuelos.setItem(fila, 2, QTableWidgetItem(vuelo.fecha.strftime("%d/%m/%Y")))
            self.tabla_vuelos.setItem(fila, 3, QTableWidgetItem(vuelo.avion.matricula))
    def crear_tabla_vuelos(self) -> QTableWidget:
        tabla = QTableWidget()
        tabla.setObjectName("tabla_vuelos")
        tabla.setColumnCount(4)
        tabla.setHorizontalHeaderLabels(["Código", "Destino", "Fecha", "Aeronave"])
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tabla.verticalHeader().setVisible(False)
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabla.setAlternatingRowColors(True)
        return tabla
