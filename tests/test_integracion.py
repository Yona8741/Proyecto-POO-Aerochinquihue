from modelo.destino import Destino
from datetime import date, time
from datos.datos_iniciales import crear_datos_iniciales
from modelo.sistema import SistemaAeroChinquihue
from modelo.vuelo import Vuelo
from controlador.controlador_vuelos import ControladorVuelos
from modelo.estado_vuelo import EstadoVuelo
from decimal import Decimal
import pytest
from modelo.avion import Cessna310
from modelo.avion import Cessna310, Cessna208Caravan

def test_consultar_destinos():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    assert sistema.consultar_destinos() == destinos
    assert len(sistema.consultar_destinos()) == 13
def test_consultar_vuelos():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    assert sistema.consultar_vuelos() == vuelos
def test_consultar_vuelos_por_fecha():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    fecha = vuelos[0].fecha
    resultado = sistema.consultar_vuelos(fecha)
    assert len(resultado) > 0
    assert all(vuelo.fecha == fecha for vuelo in resultado)
def test_registrar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    vuelo = Vuelo(
        "TEST-001",
        destinos[0],
        aviones[0],
        date.today(),
        time(12, 0))
    assert sistema.registrar_vuelo(vuelo) is True
    assert vuelo in sistema.consultar_vuelos()
def test_vuelo_duplicado():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    assert sistema.registrar_vuelo(vuelos[0]) is False
def test_controlador():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    assert controlador.listar_destinos() == destinos
    assert controlador.listar_vuelos() == vuelos
def test_sistema_vacio():
    sistema = SistemaAeroChinquihue([], [], [])
    assert sistema.consultar_destinos() == []
    assert sistema.consultar_vuelos() == []
    
    
def test_listar_aviones():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.listar_aviones() == aviones


def test_buscar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.buscar_vuelo("CHQ-002") is vuelos[1]
    assert controlador.buscar_vuelo("INEXISTENTE") is None


def test_buscar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.buscar_destino("Chepu") is destinos[5]
    assert controlador.buscar_destino("INEXISTENTE") is None


def test_buscar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.buscar_avion("CC-DEF") is aviones[1]
    assert controlador.buscar_avion("INEXISTENTE") is None

def test_obtener_reservas():
    destinos, aviones, vuelos = crear_datos_iniciales()
    vuelo = vuelos[0]
    assert vuelo.obtener_reservas() == []
    reservas = vuelo.obtener_reservas()
    reservas.append("Prueba")
    assert vuelo.obtener_reservas() == []


def test_acepta_reservas():
    destinos, aviones, vuelos = crear_datos_iniciales()

    for estado in EstadoVuelo:
        vuelo = Vuelo(
            "TEST-002",
            destinos[0],
            aviones[0],
            date.today(),
            time(12, 0),
            estado
        )

        permitido = estado in (
            EstadoVuelo.PROGRAMADO,
            EstadoVuelo.REPROGRAMADO
        )

        assert vuelo.acepta_reservas() is permitido
        assert vuelo.asiento_disponible("1") is permitido
        assert vuelo.admite_encomienda(Decimal("1")) is permitido

        
def test_actualizar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    nueva_fecha = date(2026, 12, 3)
    nueva_hora = time(10, 0)

    assert sistema.actualizar_vuelo(
        "CHQ-001", nueva_fecha, nueva_hora
    ) is True

    assert vuelos[0].fecha == nueva_fecha
    assert vuelos[0].hora == nueva_hora
    assert vuelos[0].estado == EstadoVuelo.REPROGRAMADO


def test_actualizar_vuelo_inexistente():
    sistema = SistemaAeroChinquihue([], [], [])

    assert sistema.actualizar_vuelo(
        "INEXISTENTE", date.today(), time(10, 0)
    ) is False



def test_controlador_actualizar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    nueva_fecha = date(2026, 12, 4)
    nueva_hora = time(15, 30)

    assert controlador.actualizar_vuelo(
        "CHQ-002", nueva_fecha, nueva_hora
    ) is True

    assert vuelos[1].fecha == nueva_fecha
    assert vuelos[1].hora == nueva_hora
    assert vuelos[1].estado == EstadoVuelo.REPROGRAMADO


def test_eliminar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    assert sistema.eliminar_vuelo("CHQ-001") is True
    assert sistema.buscar_vuelo("CHQ-001") is None
    assert len(sistema.consultar_vuelos()) == 2


def test_eliminar_vuelo_inexistente():
    sistema = SistemaAeroChinquihue([], [], [])

    assert sistema.eliminar_vuelo("INEXISTENTE") is False

def test_controlador_eliminar_vuelo():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.eliminar_vuelo("CHQ-002") is True
    assert controlador.buscar_vuelo("CHQ-002") is None
    assert len(controlador.listar_vuelos()) == 2
    assert controlador.eliminar_vuelo("CHQ-002") is False


def test_registrar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    destino = Destino("Quellón", 30000, 8000, "Quellón")

    assert sistema.registrar_destino(destino) is True
    assert sistema.buscar_destino("Quellón") is destino
    assert len(sistema.consultar_destinos()) == 14


def test_destino_duplicado():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    destino = Destino("Chepu", 30000, 8000, "Chepu")

    assert sistema.registrar_destino(destino) is False
    assert len(sistema.consultar_destinos()) == 13

def test_controlador_registrar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    destino = Destino("Quellón", 30000, 8000, "Quellón")

    assert controlador.registrar_destino(destino) is True
    assert controlador.buscar_destino("Quellón") is destino
    assert controlador.registrar_destino(destino) is False
    assert len(controlador.listar_destinos()) == 14

def test_actualizar_tarifas():
    destino = Destino("Cochamó", 20000, 5000, "Cochamó")

    destino.actualizar_tarifas(25000, 6000)

    assert destino.precio_pasaje_clp == 25000
    assert destino.precio_encomienda_kg_clp == 6000
    assert destino.nombre == "Cochamó"


def test_actualizar_tarifas_invalidas():
    destino = Destino("Cochamó", 20000, 5000, "Cochamó")

    with pytest.raises(ValueError):
        destino.actualizar_tarifas(25000, -1000)

    assert destino.precio_pasaje_clp == 20000
    assert destino.precio_encomienda_kg_clp == 5000
    
    

def test_actualizar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    assert sistema.actualizar_destino(
        "Cochamó", 25000, 6000
    ) is True

    assert destinos[0].precio_pasaje_clp == 25000
    assert destinos[0].precio_encomienda_kg_clp == 6000


def test_actualizar_destino_invalido():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    assert sistema.actualizar_destino(
        "INEXISTENTE", 25000, 6000
    ) is False

    assert sistema.actualizar_destino(
        "Cochamó", 25000, -1000
    ) is False

    assert destinos[0].precio_pasaje_clp == 20000
    assert destinos[0].precio_encomienda_kg_clp == 5000


def test_controlador_actualizar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)

    assert controlador.actualizar_destino(
        "Chepu", 35000, 9000
    ) is True

    assert destinos[5].precio_pasaje_clp == 35000
    assert destinos[5].precio_encomienda_kg_clp == 9000


def test_eliminar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    assert sistema.eliminar_destino("Contao") is True
    assert sistema.buscar_destino("Contao") is None
    assert len(sistema.consultar_destinos()) == 12


def test_eliminar_destino_con_vuelos():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)

    assert sistema.eliminar_destino("Cochamó") is False
    assert sistema.buscar_destino("Cochamó") is destinos[0]
    assert len(sistema.consultar_destinos()) == 13


def test_eliminar_destino_inexistente():
    sistema = SistemaAeroChinquihue([], [], [])

    assert sistema.eliminar_destino("INEXISTENTE") is False


def test_controlador_eliminar_destino():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    assert controlador.eliminar_destino("Contao") is True
    assert controlador.buscar_destino("Contao") is None
    assert controlador.eliminar_destino("Cochamó") is False
    assert len(controlador.listar_destinos()) == 12
def test_registrar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    avion = Cessna310("CC-XYZ")
    assert sistema.registrar_avion(avion) is True
    assert sistema.buscar_avion("CC-XYZ") is avion
    assert len(sistema.consultar_aviones()) == 4
def test_avion_duplicado():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    avion = Cessna310("CC-ABC")
    assert sistema.registrar_avion(avion) is False
    assert len(sistema.consultar_aviones()) == 3
def test_controlador_registrar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    avion = Cessna310("CC-XYZ")
    assert controlador.registrar_avion(avion) is True
    assert controlador.buscar_avion("CC-XYZ") is avion
    assert controlador.registrar_avion(avion) is False
    assert len(controlador.listar_aviones()) == 4
def test_actualizar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    sistema.registrar_avion(Cessna310("CC-XYZ"))
    nuevo_avion = Cessna208Caravan("CC-XYZ")
    assert sistema.actualizar_avion("CC-XYZ", nuevo_avion) is True
    assert sistema.buscar_avion("CC-XYZ") is nuevo_avion
    assert nuevo_avion.capacidad_pasajeros == 9
    assert len(sistema.consultar_aviones()) == 4
def test_actualizar_avion_con_vuelos():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    nuevo_avion = Cessna208Caravan("CC-ABC")
    assert sistema.actualizar_avion("CC-ABC", nuevo_avion) is False
    assert sistema.buscar_avion("CC-ABC") is aviones[0]
def test_actualizar_avion_invalido():
    sistema = SistemaAeroChinquihue([], [], [])
    avion = Cessna310("CC-XYZ")
    assert sistema.actualizar_avion("CC-XYZ", avion) is False
    sistema.registrar_avion(avion)
    assert sistema.actualizar_avion("CC-XYZ", Cessna310("CC-DEF")) is False
    assert sistema.buscar_avion("CC-XYZ") is avion
def test_controlador_actualizar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    controlador.registrar_avion(Cessna310("CC-XYZ"))
    nuevo_avion = Cessna208Caravan("CC-XYZ")
    assert controlador.actualizar_avion("CC-XYZ", nuevo_avion) is True
    assert controlador.buscar_avion("CC-XYZ") is nuevo_avion
    assert controlador.buscar_avion("CC-XYZ").capacidad_pasajeros == 9
    assert len(controlador.listar_aviones()) == 4
def test_eliminar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    sistema.registrar_avion(Cessna310("CC-XYZ"))
    assert sistema.eliminar_avion("CC-XYZ") is True
    assert sistema.buscar_avion("CC-XYZ") is None
    assert len(sistema.consultar_aviones()) == 3
def test_eliminar_avion_con_vuelos():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    assert sistema.eliminar_avion("CC-ABC") is False
    assert sistema.buscar_avion("CC-ABC") is aviones[0]
    assert len(sistema.consultar_aviones()) == 3
def test_eliminar_avion_inexistente():
    sistema = SistemaAeroChinquihue([], [], [])
    assert sistema.eliminar_avion("INEXISTENTE") is False
def test_controlador_eliminar_avion():
    destinos, aviones, vuelos = crear_datos_iniciales()
    sistema = SistemaAeroChinquihue(destinos, aviones, vuelos)
    controlador = ControladorVuelos(sistema)
    controlador.registrar_avion(Cessna310("CC-XYZ"))
    assert controlador.eliminar_avion("CC-XYZ") is True
    assert controlador.buscar_avion("CC-XYZ") is None
    assert controlador.eliminar_avion("CC-ABC") is False
    assert controlador.eliminar_avion("INEXISTENTE") is False
    assert len(controlador.listar_aviones()) == 3



