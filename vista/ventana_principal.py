from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QDialog, QDialogButtonBox, QMessageBox
from controlador.controlador_vuelos import ControladorVuelos
from vista.vista_principal import VistaPrincipal
from vista.vista_vuelos import VistaVuelos
from pathlib import Path
from vista.vista_destinos import VistaDestinos
from vista.vista_aviones import VistaAviones
from controlador.controlador_reservas import ControladorReservas
from vista.vista_reservas import VistaReservas
from vista.vista_encomiendas import VistaEncomiendas
from vista.dialogo_clientes import DialogoClientes
from controlador.controlador_pagos import ControladorPagos
from controlador.controlador_administracion import ControladorAdministracion
from modelo.gerente import Gerente
from modelo.estado_reserva import EstadoReserva
from vista.vista_pagos import VistaPagos
from vista.vista_administracion import VistaAdministracion

class VentanaPrincipal(QMainWindow):
    def __init__(self, controlador: ControladorVuelos, gestor=None, pagos=None, administracion=None, repositorio=None) -> None:
        super().__init__()
        self.controlador = controlador
        self.controlador_reservas = ControladorReservas(gestor=gestor, sistema=controlador.sistema)
        self.controlador_pagos = pagos if pagos is not None else ControladorPagos()
        self.controlador_reservas.controlador_pagos = self.controlador_pagos
        self.controlador_administracion = administracion if administracion is not None else ControladorAdministracion(
            controlador.sistema, controlador_pagos=self.controlador_pagos, gestor=self.controlador_reservas.gestor)
        self.gerente = Gerente("GER-001", "Gerencia AeroChinquihue")
        self.repositorio = repositorio
        self.setWindowTitle("AeroChinquihue")
        self.resize(1280, 720)
        self.setMinimumSize(1000, 600)
        self.crear_interfaz()
        self.crear_encabezado()
        self.crear_menu_lateral()
        self.crear_paginas()
        self.aplicar_estilos()
        self.cambiar_pagina("Inicio")
    def crear_interfaz(self) -> None:
#Contenedor principal
        contenedor = QWidget()
        self.setCentralWidget(contenedor)
        distribucion_principal = QVBoxLayout(contenedor)
        distribucion_principal.setContentsMargins(0, 0, 0, 0)
        distribucion_principal.setSpacing(0)
#Encabezado
        self.encabezado = QWidget()
        self.encabezado.setFixedHeight(70)
        self.encabezado.setObjectName("encabezado")
        distribucion_principal.addWidget(self.encabezado)
#Cuerpo de la ventana
        cuerpo = QWidget()
        distribucion_cuerpo = QHBoxLayout(cuerpo)
        distribucion_cuerpo.setContentsMargins(0, 0, 0, 0)
        distribucion_cuerpo.setSpacing(0)
        distribucion_principal.addWidget(cuerpo, 1)
#Menu lateral
        self.menu_lateral = QWidget()
        self.menu_lateral.setFixedWidth(230)
        self.menu_lateral.setObjectName("menu_lateral")
        distribucion_cuerpo.addWidget(self.menu_lateral)
#Area de contenido
        self.area_contenido = QWidget()
        self.area_contenido.setObjectName("area_contenido")
        distribucion_cuerpo.addWidget(self.area_contenido, 1)
    def crear_encabezado(self) -> None:
        distribucion = QHBoxLayout(self.encabezado)
        distribucion.setContentsMargins(25, 0, 25, 0)
        titulo = QLabel("AeroChinquihue")
        titulo.setObjectName("titulo_encabezado")
        subtitulo = QLabel("Sistema de gestión aérea")
        subtitulo.setObjectName("subtitulo_encabezado")
        distribucion.addWidget(titulo)
        distribucion.addStretch()
        distribucion.addWidget(subtitulo)
        if self.repositorio is not None:
            boton_guardar = QPushButton("Guardar datos")
            boton_guardar.setObjectName("boton_menu")
            boton_guardar.clicked.connect(lambda: self.guardar_datos())
            distribucion.addWidget(boton_guardar)
    def crear_menu_lateral(self) -> None:
        distribucion = QVBoxLayout(self.menu_lateral)
        distribucion.setContentsMargins(15, 20, 15, 20)
        distribucion.setSpacing(8)
        titulo = QLabel("MENÚ PRINCIPAL")
        titulo.setObjectName("titulo_menu")
        distribucion.addWidget(titulo)
        self.botones = {}
        opciones = ["Inicio", "Vuelos", "Destinos", "Aeronaves", "Reservas", "Encomiendas", "Pagos", "Administración"]
        for opcion in opciones:
            boton = QPushButton(opcion)
            boton.setFixedHeight(45)
            boton.setObjectName("boton_menu")
            boton.setCheckable(True)
            boton.clicked.connect(lambda checked, nombre=opcion: self.cambiar_pagina(nombre))
            self.botones[opcion] = boton
            distribucion.addWidget(boton)
        distribucion.addStretch()
    def crear_paginas(self) -> None:
        distribucion = QVBoxLayout(self.area_contenido)
        distribucion.setContentsMargins(0, 0, 0, 0)
        self.contenedor_paginas = QStackedWidget()
        distribucion.addWidget(self.contenedor_paginas)
        self.paginas = {}
        for opcion in self.botones:
            if opcion == "Inicio":
                pagina = VistaPrincipal(self.controlador)
            elif opcion == "Vuelos":
                pagina = VistaVuelos(self.controlador, self.controlador_administracion, self.gerente)
            elif opcion == "Destinos":
                pagina = VistaDestinos(self.controlador)
            elif opcion == "Aeronaves":
                pagina = VistaAviones(self.controlador)
            elif opcion == "Reservas":
                pagina = VistaReservas(self.controlador_reservas, self.controlador)
                pagina.btn_clientes.clicked.connect(self.abrir_clientes)
                pagina.solicitar_pago.connect(self.abrir_pago)
            elif opcion == "Encomiendas":
                pagina = VistaEncomiendas(self.controlador_reservas, self.controlador)
                pagina.btn_clientes.clicked.connect(self.abrir_clientes)
                pagina.solicitar_pago.connect(self.abrir_pago)
            elif opcion == "Pagos":
                pagina = VistaPagos(self.controlador_pagos, self.controlador_reservas)
            elif opcion == "Administración":
                pagina = VistaAdministracion(self.controlador_administracion, self.gerente, self.controlador_reservas.gestor)
            else:
                pagina = QWidget()
                distribucion_pagina = QVBoxLayout(pagina)
                distribucion_pagina.setContentsMargins(30, 30, 30, 30)
                titulo = QLabel(opcion)
                titulo.setObjectName("titulo_pagina")
                distribucion_pagina.addWidget(titulo)
                distribucion_pagina.addStretch()
            self.paginas[opcion] = pagina
            self.contenedor_paginas.addWidget(pagina)
    def cambiar_pagina(self, nombre: str) -> None:
        if nombre in ("Inicio", "Vuelos", "Destinos", "Aeronaves"):
            self.paginas[nombre].actualizar_datos()
        elif nombre in ("Reservas", "Encomiendas"):
            self.paginas[nombre].actualizar()
        elif nombre == "Pagos":
            self.paginas[nombre].actualizar_tabla()
        elif nombre == "Administración":
            self.paginas[nombre].actualizar()
        self.contenedor_paginas.setCurrentWidget(self.paginas[nombre])
        for opcion, boton in self.botones.items():
            boton.setChecked(opcion == nombre)
    def abrir_pago(self, codigo: str) -> None:
        reserva = self.controlador_reservas.gestor.buscar_reserva(codigo)
        if reserva is None or reserva.estado != EstadoReserva.CONFIRMADA:
            QMessageBox.warning(self, "Pago", "Debe confirmar la reserva antes de registrar el pago.")
            return
        self.cambiar_pagina("Pagos")
        self.paginas["Pagos"].preparar_reserva(codigo)
    def guardar_datos(self, mostrar: bool = True) -> bool:
        if self.repositorio is None:
            return True
        try:
            self.repositorio.guardar(self.controlador.sistema, self.controlador_pagos.listar_pagos(),
                self.controlador_pagos.listar_ventas(), self.controlador_administracion.exportar_estado(),
                self.controlador_reservas.gestor, self.controlador_pagos.exportar_enlaces())
        except Exception as error:
            QMessageBox.critical(self, "Error de guardado", str(error))
            return False
        if mostrar:
            QMessageBox.information(self, "Datos guardados", "Los registros se guardaron correctamente.")
        return True
    def closeEvent(self, evento) -> None:
        if self.guardar_datos(False):
            evento.accept()
        else:
            evento.ignore()
    def abrir_clientes(self) -> None:
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Gestión de clientes")
        dialogo.resize(850, 520)
        distribucion = QVBoxLayout(dialogo)
        distribucion.addWidget(DialogoClientes(self.controlador_reservas, self.controlador, dialogo))
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        botones.rejected.connect(dialogo.reject)
        distribucion.addWidget(botones)
        dialogo.exec()
        self.paginas["Reservas"].actualizar()
        self.paginas["Encomiendas"].actualizar()
    def aplicar_estilos(self) -> None:
        ruta = Path(__file__).parent / "estilos.qss"
        self.setStyleSheet(ruta.read_text(encoding="utf-8"))
