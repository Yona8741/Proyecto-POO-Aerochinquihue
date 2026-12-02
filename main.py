#Integrantes: Jonathan Paredes, Vicente Aguero, Benjamin Gonzalez
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QMessageBox
from datos.datos_iniciales import crear_datos_iniciales
from datos.repositorio_json import RepositorioJSON
from modelo.sistema import SistemaAeroChinquihue
from modelo.gestor_reservas import GestorReservas
from controlador.controlador_vuelos import ControladorVuelos
from controlador.controlador_pagos import ControladorPagos
from controlador.controlador_administracion import ControladorAdministracion
from vista.ventana_principal import VentanaPrincipal

def main():
    app = QApplication(sys.argv)
    repositorio = RepositorioJSON(Path(__file__).resolve().parent / "datos" / "registros.json")
    pagos = ControladorPagos()
    try:
        if repositorio.existe():
            resultado = repositorio.cargar()
            sistema, gestor = repositorio.reconstruir_sistema(resultado)
            pagos.restaurar_registros(resultado["pagos"], resultado["ventas"], resultado["enlaces"], gestor)
            administracion = ControladorAdministracion(sistema, controlador_pagos=pagos, gestor=gestor)
            administracion.cargar_estado(resultado["administracion"])
        else:
            destinos, aviones, vuelos = crear_datos_iniciales()
            sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
            gestor = GestorReservas()
            administracion = ControladorAdministracion(sistema, controlador_pagos=pagos, gestor=gestor)
    except Exception as error:
        QMessageBox.critical(None, "Error al cargar datos", f"No se modificará el archivo de registros.\n{error}")
        return 1
    ventana = VentanaPrincipal(ControladorVuelos(sistema), gestor, pagos, administracion, repositorio)
    ventana.show()
    return app.exec()
if __name__ == "__main__":
    sys.exit(main())
