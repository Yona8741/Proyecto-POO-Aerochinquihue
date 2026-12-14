import json
from pathlib import Path
from datetime import date, time
from decimal import Decimal
from modelo.destino import Destino
from modelo.avion import Cessna310, Cessna208Caravan, LET410UVPE20
from modelo.vuelo import Vuelo
from modelo.estado_vuelo import EstadoVuelo
from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.gestor_reservas import GestorReservas
from modelo.reserva_pasaje import ReservaPasaje
from modelo.reserva_encomienda import ReservaEncomienda

from modelo.sistema import SistemaAeroChinquihue
from modelo.pago import Pago
from modelo.venta import Venta


class RepositorioJSON:

    VERSION_ESQUEMA = 1

    def __init__(self, ruta: Path):
        if not isinstance(ruta, Path):
            raise TypeError("La ruta debe ser un objeto Path.")

        self.__ruta = ruta

    def existe(self) -> bool:
        """Comprueba si existe el archivo JSON."""
        return self.__ruta.is_file()

    def guardar(
        self,
        sistema: SistemaAeroChinquihue,
        pagos: list[Pago] | None = None,
        ventas: list[Venta] | None = None,
        administracion: dict | None = None,
        gestor: GestorReservas | None = None,
        enlaces: dict | None = None
    ) -> None:
        """Guarda los datos del sistema y los registros administrativos."""

        if not isinstance(sistema, SistemaAeroChinquihue):
            raise TypeError("Se necesita un SistemaAeroChinquihue.")

        pagos = pagos if pagos is not None else []
        ventas = ventas if ventas is not None else []
        administracion = (
            administracion if administracion is not None else {}
        )

        if not isinstance(pagos, list):
            raise TypeError("Los pagos deben almacenarse en una lista.")

        if not isinstance(ventas, list):
            raise TypeError("Las ventas deben almacenarse en una lista.")

        if not isinstance(administracion, dict):
            raise TypeError(
                "Los datos administrativos deben ser un diccionario."
            )

        if not all(isinstance(pago, Pago) for pago in pagos):
            raise TypeError("La lista contiene pagos inválidos.")

        if not all(isinstance(venta, Venta) for venta in ventas):
            raise TypeError("La lista contiene ventas inválidas.")

        datos = {
            "version_esquema": self.VERSION_ESQUEMA,
            "destinos": [
                {"nombre": destino.nombre, "precio_pasaje_clp": destino.precio_pasaje_clp,
                 "precio_encomienda_kg_clp": destino.precio_encomienda_kg_clp, "aerodromo_retiro": destino.aerodromo_retiro}
                for destino in sistema.consultar_destinos()
            ],
            "aviones": [
                {"matricula": avion.matricula, "modelo": type(avion).__name__}
                for avion in sistema.aviones
            ],
            "vuelos": [
                {"codigo": vuelo.codigo, "destino": vuelo.destino.nombre, "avion": vuelo.avion.matricula,
                 "fecha": vuelo.fecha.isoformat(), "hora": vuelo.hora.isoformat(), "estado": vuelo.estado.name,
                 "extraordinario": vuelo.extraordinario}
                for vuelo in sistema.vuelos
            ],
            "pagos": [
                pago.to_dict()
                for pago in pagos
            ],
            "ventas": [
                venta.to_dict()
                for venta in ventas
            ],
            "administracion": administracion,
            "clientes": [self._cliente_dict(c) for c in gestor.listar_clientes()] if gestor is not None else [],
            "reservas": [self._reserva_dict(r) for r in gestor.listar_reservas()] if gestor is not None else [],
            "enlaces": enlaces or {}
        }

        self.__ruta.parent.mkdir(parents=True, exist_ok=True)

        ruta_temporal = self.__ruta.with_name(
            self.__ruta.name + ".tmp"
        )

        try:
            with ruta_temporal.open("w", encoding="utf-8") as archivo:
                json.dump(
                    datos,
                    archivo,
                    ensure_ascii=False,
                    indent=4
                )

            ruta_temporal.replace(self.__ruta)

        except Exception:
            if ruta_temporal.exists():
                ruta_temporal.unlink()
            raise

    def cargar(self):
        """Carga el JSON y reconstruye pagos y ventas."""

        if not self.existe():
            raise FileNotFoundError(
                f"No se encontró el archivo: {self.__ruta}"
            )

        with self.__ruta.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if not isinstance(datos, dict):
            raise ValueError("El contenido JSON debe ser un objeto.")

        if datos.get("version_esquema") != self.VERSION_ESQUEMA:
            raise ValueError(
                "La versión del archivo JSON no es compatible."
            )

        administracion = datos.get("administracion", {})

        if not isinstance(administracion, dict):
            raise ValueError(
                "Los datos administrativos del JSON no son válidos."
            )

        pagos = [
            Pago.from_dict(item)
            for item in datos.get("pagos", [])
        ]

        ventas = [
            Venta.from_dict(item)
            for item in datos.get("ventas", [])
        ]

        return {
            "datos": datos,
            "pagos": pagos,
            "ventas": ventas,
            "administracion": administracion,
            "enlaces": datos.get("enlaces", {})
        }

    @staticmethod
    def _cliente_dict(cliente: Cliente) -> dict:
        return {"rut": cliente.rut, "nombre": cliente.nombre, "telefono": cliente.telefono,
                "correo": cliente.correo, "vuelos_realizados": cliente.vuelos_realizados,
                "es_personal_emergencias": cliente.es_personal_emergencias}

    @staticmethod
    def _reserva_dict(reserva) -> dict:
        datos = {"codigo": reserva.codigo, "rut_cliente": reserva.cliente.rut,
                 "codigo_vuelo": reserva.vuelo.codigo, "estado": reserva.estado.name,
                 "precio_congelado": str(reserva.precio_congelado) if reserva.precio_congelado is not None else None,
                 "descuento": str(reserva.obtener_porcentaje_descuento()),
                 "descuento_especial": str(reserva.descuento_especial),
                 "estado_emergencia": reserva.estado_emergencia}
        if isinstance(reserva, ReservaPasaje):
            datos.update(tipo="pasaje", asiento=reserva.asiento)
        elif isinstance(reserva, ReservaEncomienda):
            datos.update(tipo="encomienda", peso_kg=str(reserva.peso_kg),
                         destinatario=reserva.destinatario, tipo_bulto=reserva.tipo_bulto,
                         observacion=reserva.observacion,
                         fecha_entrega_estimada=reserva.fecha_entrega_estimada.isoformat() if reserva.fecha_entrega_estimada else None)
        else:
            raise TypeError("Tipo de reserva no persistible.")
        return datos

    def reconstruir_sistema(self, resultado: dict) -> tuple[SistemaAeroChinquihue, GestorReservas]:
        datos = resultado["datos"]
        destinos = [Destino(**item) for item in datos.get("destinos", [])]
        clases = {"Cessna310": Cessna310, "Cessna208Caravan": Cessna208Caravan, "LET410UVPE20": LET410UVPE20}
        aviones = [clases[item["modelo"]](item["matricula"]) for item in datos.get("aviones", [])]
        sistema = SistemaAeroChinquihue([], [], [])
        for destino in destinos:
            if not sistema.registrar_destino(destino):
                raise ValueError("Destino duplicado.")
        for avion in aviones:
            if not sistema.registrar_avion(avion):
                raise ValueError("Aeronave duplicada.")
        estados = {}
        for item in datos.get("vuelos", []):
            vuelo = Vuelo(item["codigo"], sistema.buscar_destino(item["destino"]), sistema.buscar_avion(item["avion"]),
                          date.fromisoformat(item["fecha"]), time.fromisoformat(item["hora"]),
                          extraordinario=item.get("extraordinario", False))
            if not sistema.registrar_vuelo(vuelo):
                raise ValueError("Vuelo duplicado o inválido.")
            estados[vuelo.codigo] = EstadoVuelo[item["estado"]]
        gestor = GestorReservas()
        for item in datos.get("clientes", []):
            gestor.registrar_cliente(Cliente(**item))
        # Reconstruir ocupación usando las mismas reglas de negocio.
        for item in datos.get("reservas", []):
            vuelo = sistema.buscar_vuelo(item["codigo_vuelo"])
            if vuelo is None:
                raise ValueError("Reserva sin vuelo asociado.")
            if item["tipo"] == "pasaje":
                reserva = gestor.crear_reserva_pasaje(item["codigo"], item["rut_cliente"], vuelo, item["asiento"])
            elif item["tipo"] == "encomienda":
                fecha = item.get("fecha_entrega_estimada")
                reserva = gestor.crear_reserva_encomienda(item["codigo"], item["rut_cliente"], vuelo, item["peso_kg"],
                            item["destinatario"], item["tipo_bulto"], item.get("observacion", ""),
                            date.fromisoformat(fecha) if fecha else None)
            else:
                raise ValueError("Tipo de reserva desconocido.")
            reserva.establecer_emergencia(item.get("estado_emergencia", False))
            reserva.establecer_descuento_especial(Decimal(item.get("descuento_especial", "0")) * 100)
            estado = EstadoReserva[item["estado"]]
            if isinstance(reserva, ReservaEncomienda) and estado != EstadoReserva.CANCELADA:
                reserva.ajustar_fecha_entrega()
            if estado == EstadoReserva.CONFIRMADA:
                reserva.confirmar()
            elif estado == EstadoReserva.CANCELADA:
                reserva.cancelar()
            if estado != EstadoReserva.PENDIENTE:
                precio = item.get("precio_congelado")
                descuento = item.get("descuento")
                reserva.restaurar_precio(Decimal(precio) if precio is not None else None,
                                         Decimal(descuento) if precio is not None and descuento is not None else None)
        for codigo, estado in estados.items():
            vuelo = sistema.buscar_vuelo(codigo)
            if estado == EstadoVuelo.CANCELADO and any(reserva.estado != EstadoReserva.CANCELADA for reserva in vuelo.obtener_reservas()):
                raise ValueError("Un vuelo cancelado contiene reservas activas.")
            vuelo.restaurar_estado(estado)
        return sistema, gestor
