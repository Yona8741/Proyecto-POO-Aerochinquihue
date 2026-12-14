from datetime import date, time
from modelo.destino import Destino
from modelo.avion import Avion
from modelo.vuelo import Vuelo


class SistemaAeroChinquihue:
    def __init__(
        self,
        destinos: list[Destino],
        aviones: list[Avion],
        vuelos: list[Vuelo]
    ):
        self.destinos = destinos.copy()
        self.aviones = aviones.copy()
        self.vuelos = vuelos.copy()
    def consultar_vuelos(self, fecha: date | None = None) -> list[Vuelo]:
        if fecha is None:
            return self.vuelos.copy()
        resultado = []
        for vuelo in self.vuelos:
            if vuelo.fecha == fecha:
                resultado.append(vuelo)
        return resultado
    def consultar_destinos(self) -> list[Destino]:
        return self.destinos.copy()
    def consultar_aviones(self) -> list[Avion]:
        return self.aviones.copy()
    def buscar_vuelo(self, codigo: str) -> Vuelo | None:
        for vuelo in self.vuelos:
            if vuelo.codigo == codigo:
                return vuelo
        return None
    def buscar_destino(self, nombre:str) -> Destino | None:
        for destino in self.destinos:
            if destino.nombre== nombre:
                return destino
        return None
    def buscar_avion(self, matricula: str) -> Avion | None:
        for avion in self.aviones:
            if avion.matricula == matricula:
                return avion
        return None
    def registrar_vuelo(self, vuelo: Vuelo) -> bool:
        if not isinstance(vuelo, Vuelo):
            return False
        if vuelo.destino not in self.destinos:
            return False
        if vuelo.avion not in self.aviones:
            return False
        for vuelo_existente in self.vuelos:
            if vuelo_existente.codigo == vuelo.codigo:
                return False
        self.vuelos.append(vuelo)
        return True
    def actualizar_vuelo(self,codigo: str, fecha: date, hora: time) -> bool:
        vuelo = self.buscar_vuelo(codigo)
        if vuelo is None:
            return False
        try:
            vuelo.reprogramar(fecha, hora)
        except (ValueError, TypeError):
            return False
        return True
    def eliminar_vuelo(self, codigo: str) -> bool:
        vuelo = self.buscar_vuelo(codigo)
        if vuelo is None:
            return False
        if vuelo.obtener_reservas():
            return False
        self.vuelos.remove(vuelo)
        return True
    def registrar_destino(self, destino: Destino) -> bool:
        if not isinstance(destino, Destino):
            return False
        if self.buscar_destino(destino.nombre) is not None:
            return False
        self.destinos.append(destino)
        return True
    def actualizar_destino( self, nombre: str, precio_pasaje_clp: int, precio_encomienda_kg_clp: int) -> bool:
        destino = self.buscar_destino(nombre)
        if destino is None:
            return False
        try:
            destino.actualizar_tarifas(precio_pasaje_clp, precio_encomienda_kg_clp)
        except (ValueError, TypeError):
            return False
        return True
    def eliminar_destino(self, nombre: str) -> bool:
        destino = self.buscar_destino(nombre)
        if destino is None:
            return False
        for vuelo in self.vuelos:
            if vuelo.destino is destino:
                return False
        self.destinos.remove(destino)
        return True
    def registrar_avion(self, avion: Avion) -> bool:
        if not isinstance(avion, Avion):
            return False
        if self.buscar_avion(avion.matricula) is not None:
            return False
        self.aviones.append(avion)
        return True
    def actualizar_avion(self, matricula: str, nuevo_avion: Avion) -> bool:
        avion = self.buscar_avion(matricula)
        if avion is None:
            return False
        if not isinstance(nuevo_avion, Avion):
            return False
        if nuevo_avion.matricula != matricula:
            return False
        for vuelo in self.vuelos:
            if vuelo.avion is avion:
                return False
        indice = self.aviones.index(avion)
        self.aviones[indice] = nuevo_avion
        return True
    def eliminar_avion(self, matricula: str) -> bool:
        avion = self.buscar_avion(matricula)
        if avion is None:
            return False
        for vuelo in self.vuelos:
            if vuelo.avion is avion:
                return False
        self.aviones.remove(avion)
        return True






