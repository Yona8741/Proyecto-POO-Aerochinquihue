from datetime import date, time
from modelo.sistema import SistemaAeroChinquihue
from modelo.vuelo import Vuelo
from modelo.destino import Destino
from modelo.avion import Avion

class ControladorVuelos:
    def __init__(self, sistema: SistemaAeroChinquihue):
        self.sistema = sistema
    def listar_vuelos(self, fecha: date | None = None) -> list[Vuelo]:
        return self.sistema.consultar_vuelos(fecha)
    def listar_destinos(self) -> list[Destino]:
        return self.sistema.consultar_destinos()
    def listar_aviones(self) -> list[Avion]:
        return self.sistema.consultar_aviones()
    def buscar_vuelo (self, codigo: str) -> Vuelo | None:
        return self.sistema.buscar_vuelo(codigo)
    def buscar_destino(self, nombre: str) -> Destino | None:
        return self.sistema.buscar_destino(nombre)
    def buscar_avion(self, matricula: str) -> Avion | None:
        return self.sistema.buscar_avion(matricula)
    def registrar_vuelo(self, vuelo: Vuelo) -> bool:
        return self.sistema.registrar_vuelo(vuelo)
    def actualizar_vuelo(self, codigo: str, fecha: date, hora: time) -> bool:
        return self.sistema.actualizar_vuelo(codigo, fecha, hora)
    def eliminar_vuelo(self, codigo: str) -> bool:
        return self.sistema.eliminar_vuelo(codigo)
    def registrar_destino(self, destino: Destino) -> bool:
        return self.sistema.registrar_destino(destino)
    def actualizar_destino(self, nombre: str, precio_pasaje_clp: int, precio_encomienda_kg_clp: int) -> bool:
        return self.sistema.actualizar_destino( nombre, precio_pasaje_clp, precio_encomienda_kg_clp)
    def eliminar_destino(self, nombre: str) -> bool:
        return self.sistema.eliminar_destino(nombre)
    def registrar_avion(self, avion: Avion) -> bool:
        return self.sistema.registrar_avion(avion)
    def actualizar_avion(self, matricula: str, nuevo_avion: Avion) -> bool:
        return self.sistema.actualizar_avion(matricula, nuevo_avion)
    def eliminar_avion(self, matricula: str) -> bool:
        return self.sistema.eliminar_avion(matricula)


