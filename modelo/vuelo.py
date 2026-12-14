from datetime import date, time
from decimal import Decimal
from modelo.destino import Destino
from modelo.avion import Avion
from modelo.estado_vuelo import EstadoVuelo
class Vuelo:
    def __init__(
        self,
        codigo: str,
        destino: Destino,
        avion: Avion,
        fecha: date,
        hora: time,
        estado: EstadoVuelo = EstadoVuelo.PROGRAMADO,
        extraordinario: bool = False) -> None:
#Validación datos entrada
        if not codigo.strip():
            raise ValueError("El código no puede estar vacío.")
        if not isinstance(destino, Destino):
            raise TypeError("El destino debe ser de tipo Destino.")
        if not isinstance(avion, Avion):
            raise TypeError("La aeronave debe ser de tipo Avion.")
        if not isinstance(fecha, date):
            raise TypeError("La fecha debe ser de tipo date.")
        if not isinstance(hora, time):
            raise TypeError("La hora debe ser de tipo time.")
        if not isinstance(estado, EstadoVuelo):
            raise TypeError("El estado debe ser de tipo EstadoVuelo.")
        if not isinstance(extraordinario, bool):
            raise TypeError("Extraordinario debe ser de tipo bool.")
#Inicialización atributos privados
        self.__codigo = codigo
        self.__origen = "La Paloma"
        self.__destino = destino
        self.__avion = avion
        self.__fecha = fecha
        self.__hora = hora
        self.__estado = estado
        self.__extraordinario = extraordinario
        self.__reservas: list[object] = []
        self.__asientos_ocupados: dict[int, object] = {}
        self.__carga_ocupada: dict[object, Decimal] = {}

#Propiedades de solo lectura
    @property
    def codigo(self) -> str:
        return self.__codigo
    @property
    def origen(self) -> str:
        return self.__origen
    @property
    def destino(self) -> Destino:
        return self.__destino
    @property
    def avion(self) -> Avion:
        return self.__avion
    @property
    def fecha(self) -> date:
        return self.__fecha
    @property
    def hora(self) -> time:
        return self.__hora
    @property
    def estado(self) -> EstadoVuelo:
        return self.__estado
    @property
    def extraordinario(self) -> bool:
        return self.__extraordinario

#disponibilidad de pasajeros

    def acepta_reservas(self) -> bool:
        return self.__estado in (EstadoVuelo.PROGRAMADO, EstadoVuelo.REPROGRAMADO)
    def asientos_disponibles(self) -> int:
        return self.__avion.capacidad_pasajeros - len(self.__asientos_ocupados)
    def asiento_disponible(self, asiento: str) -> bool:
        if not self.acepta_reservas():
            return False
        if not isinstance(asiento, str) or not asiento.isascii() or not asiento.isdigit():
            return False
        numero = int(asiento)
        return 1 <= numero <= self.__avion.capacidad_pasajeros and numero not in self.__asientos_ocupados
    def ocupar_asiento(self, asiento: str, reserva: object) -> None:
        if getattr(reserva, "vuelo", None) is not self or getattr(reserva, "asiento", None) != asiento:
            raise ValueError("La reserva no corresponde al asiento y vuelo.")
        if not self.asiento_disponible(asiento):
            raise ValueError(f"El asiento {asiento} no está disponible.")
        self.__asientos_ocupados[int(asiento)] = reserva
    def liberar_asiento(self, asiento: str, reserva: object) -> None:
        numero = int(asiento)
        if self.__asientos_ocupados.get(numero) is reserva:
            del self.__asientos_ocupados[numero]

#Métodos disponibilidad de carga
    def carga_disponible_kg(self) -> Decimal:
        return self.__avion.capacidad_carga_kg - sum(self.__carga_ocupada.values(), Decimal("0"))
    def admite_encomienda(self, peso_kg: Decimal) -> bool:
        if not self.acepta_reservas():
            return False
        if not isinstance(peso_kg, Decimal) or not peso_kg.is_finite() or peso_kg <= 0:
            return False
        return peso_kg <= self.carga_disponible_kg()
    def ocupar_carga(self, peso_kg: Decimal, reserva: object) -> None:
        if getattr(reserva, "vuelo", None) is not self or getattr(reserva, "peso_kg", None) != peso_kg:
            raise ValueError("La reserva no corresponde a la carga y vuelo.")
        if reserva in self.__carga_ocupada or not self.admite_encomienda(peso_kg):
            raise ValueError("La carga solicitada no está disponible.")
        self.__carga_ocupada[reserva] = peso_kg
    def liberar_carga(self, peso_kg: Decimal, reserva: object) -> None:
        if self.__carga_ocupada.get(reserva) == peso_kg:
            del self.__carga_ocupada[reserva]

#Gestión de vuelos
    def reprogramar(self, fecha: date, hora: time) -> None:
        if not isinstance(fecha, date):
            raise TypeError("La fecha debe ser de tipo date.")
        if not isinstance(hora, time):
            raise TypeError("La hora debe ser de tipo time.")
        if self.__estado not in (
            EstadoVuelo.PROGRAMADO,
            EstadoVuelo.REPROGRAMADO):
            raise ValueError("El vuelo no puede ser reprogramado.")
        self.__fecha = fecha
        self.__hora = hora
        self.__estado = EstadoVuelo.REPROGRAMADO
        from modelo.reserva_encomienda import ReservaEncomienda
        for reserva in self.__reservas:
            if isinstance(reserva, ReservaEncomienda):
                reserva.ajustar_fecha_entrega()
    def cambiar_estado(self, estado: EstadoVuelo) -> None:
        from modelo.estado_reserva import EstadoReserva
        if not isinstance(estado, EstadoVuelo):
            raise TypeError("El estado no es válido.")
        transiciones = {
            EstadoVuelo.PROGRAMADO: (EstadoVuelo.EN_SERVICIO, EstadoVuelo.CANCELADO),
            EstadoVuelo.REPROGRAMADO: (EstadoVuelo.EN_SERVICIO, EstadoVuelo.CANCELADO),
            EstadoVuelo.EN_SERVICIO: (EstadoVuelo.FINALIZADO,),
        }
        if estado not in transiciones.get(self.__estado, ()):
            raise ValueError("La transición de estado no está permitida.")
        if estado == EstadoVuelo.CANCELADO and any(r.estado != EstadoReserva.CANCELADA for r in self.__reservas):
            raise ValueError("El vuelo tiene reservas activas.")
        if estado == EstadoVuelo.FINALIZADO:
            from modelo.reserva_pasaje import ReservaPasaje
            clientes = {reserva.cliente for reserva in self.__reservas
                        if isinstance(reserva, ReservaPasaje) and reserva.estado == EstadoReserva.CONFIRMADA}
            for cliente in clientes:
                cliente.registrar_vuelo_completado()
        self.__estado = estado
    def restaurar_estado(self, estado: EstadoVuelo) -> None:
        # Exclusivo para reconstrucción desde el archivo persistente.
        if not isinstance(estado, EstadoVuelo):
            raise TypeError("El estado no es válido.")
        self.__estado = estado
    def agregar_reserva(self, reserva: object) -> bool:
        from modelo.reserva import Reserva
        if not isinstance(reserva, Reserva) or reserva.vuelo is not self:
            return False
        if reserva in self.__reservas:
            return True
        if not self.acepta_reservas() or any(r.codigo == reserva.codigo for r in self.__reservas):
            return False
        self.__reservas.append(reserva)
        return True
    def obtener_reservas(self) -> list[object]:
        return self.__reservas.copy()
