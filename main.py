#Integrantes: Jonathan Paredes, Vicente Aguero, Benjamin Gonzalez
import sys
from PySide6.QtWidgets import QApplication
from datos.datos_iniciales import crear_datos_iniciales
from modelo.sistema import SistemaAeroChinquihue
from controlador.controlador_vuelos import ControladorVuelos
from vista.ventana_principal import VentanaPrincipal

def main():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    app = QApplication(sys.argv)
    ventana = VentanaPrincipal(controlador)
    ventana.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
