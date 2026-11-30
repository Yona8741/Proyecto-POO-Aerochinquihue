from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QStackedWidget
from controlador.controlador_vuelos import ControladorVuelos
from vista.vista_principal import VistaPrincipal
from vista.vista_vuelos import VistaVuelos
from pathlib import Path
from vista.vista_destinos import VistaDestinos
from vista.vista_aviones import VistaAviones

class VentanaPrincipal(QMainWindow):
    def __init__(self, controlador: ControladorVuelos) -> None:
        super().__init__()
        self.controlador = controlador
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
                pagina = VistaVuelos(self.controlador)
            elif opcion == "Destinos":
                pagina = VistaDestinos(self.controlador)
            elif opcion == "Aeronaves":
                pagina = VistaAviones(self.controlador)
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
        self.contenedor_paginas.setCurrentWidget(self.paginas[nombre])
        for opcion, boton in self.botones.items():
            boton.setChecked(opcion == nombre)
    def aplicar_estilos(self) -> None:
        ruta = Path(__file__).parent / "estilos.qss"
        self.setStyleSheet(ruta.read_text(encoding="utf-8"))
    
