
from datetime import date, datetime
from math import isfinite
from decimal import Decimal

from modelo.gerente import Gerente
from modelo.venta import Venta
from modelo.estado_vuelo import EstadoVuelo


class ControladorAdministracion:

    def __init__(self, sistema, ventas: list[Venta] | None = None, controlador_pagos=None, gestor=None):
        if sistema is None:
            raise ValueError("El sistema no puede ser nulo.")

        if not hasattr(sistema, "consultar_vuelos"):
            raise TypeError(
                "El objeto debe ser un SistemaAeroChinquihue válido."
            )

        if ventas is not None:
            if not isinstance(ventas, list):
                raise TypeError("Las ventas deben almacenarse en una lista.")

            if not all(isinstance(venta, Venta) for venta in ventas):
                raise TypeError("La lista contiene objetos que no son ventas.")

        self.__sistema = sistema
        self.__controlador_pagos = controlador_pagos
        self.__gestor = gestor
        self.__ventas = ventas if ventas is not None else []

        self.__ventas_anuladas = {}
        self.__descuentos_especiales = {}
        self.__estado_emergencia = False

    def listar_ventas(self) -> list[Venta]:
        if self.__controlador_pagos is not None:
            return self.__controlador_pagos.listar_ventas()
        return self.__ventas.copy()

    @staticmethod
    def __validar_fecha(fecha: date) -> None:
        if not isinstance(fecha, date) or isinstance(fecha, datetime):
            raise TypeError("La fecha debe ser un objeto date.")

    @staticmethod
    def __validar_gerente(gerente: Gerente) -> None:
        if not isinstance(gerente, Gerente):
            raise TypeError(
                "La operación requiere autorización de un gerente."
            )

    def ventas_diarias(self, fecha: date) -> list[Venta]:
        """Devuelve las ventas del día, incluidas las anuladas."""

        self.__validar_fecha(fecha)

        return [
            venta for venta in self.listar_ventas()
            if venta.fecha_venta.date() == fecha
        ]

    def ventas_vigentes_diarias(self, fecha: date) -> list[Venta]:
        """Devuelve las ventas del día que no han sido anuladas."""

        return [
            venta for venta in self.ventas_diarias(fecha)
            if venta.codigo not in self.__ventas_anuladas
        ]

    def total_ventas_diarias(self, fecha: date) -> int:
        """Calcula el total de ventas no anuladas de una fecha."""

        ventas = self.ventas_vigentes_diarias(fecha)

        return sum(venta.obtener_monto() for venta in ventas)

    def vuelos_en_servicio(self, fecha: date) -> list:
        """Obtiene los vuelos que están en servicio en una fecha."""

        self.__validar_fecha(fecha)

        vuelos = self.__sistema.consultar_vuelos(fecha)

        return [
            vuelo for vuelo in vuelos
            if vuelo.estado == EstadoVuelo.EN_SERVICIO
        ]

    def autorizar_vuelo_extraordinario(
        self,
        vuelo,
        gerente: Gerente
    ) -> bool:
        self.__validar_gerente(gerente)

        return gerente.autorizar_vuelo_extraordinario(vuelo)

    def registrar_vuelo_extraordinario(self, vuelo, gerente: Gerente) -> bool:
        if not self.autorizar_vuelo_extraordinario(vuelo, gerente):
            return False
        if not vuelo.extraordinario:
            raise ValueError("El vuelo debe identificarse como extraordinario.")
        return self.__sistema.registrar_vuelo(vuelo)

    def vuelos_operativos(self, fecha: date) -> list:
        self.__validar_fecha(fecha)
        return [vuelo for vuelo in self.__sistema.consultar_vuelos(fecha)
                if vuelo.estado in (EstadoVuelo.PROGRAMADO, EstadoVuelo.REPROGRAMADO, EstadoVuelo.EN_SERVICIO)]

    def anular_venta(
        self,
        codigo: str,
        gerente: Gerente,
        motivo: str
    ) -> bool:
        """Registra la anulación de una venta sin eliminar su historial."""

        self.__validar_gerente(gerente)

        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de venta no puede estar vacío.")

        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError("El motivo de anulación no puede estar vacío.")

        codigo = codigo.strip()
        motivo = motivo.strip()

        venta_encontrada = None

        for venta in self.listar_ventas():
            if venta.codigo == codigo:
                venta_encontrada = venta
                break

        if venta_encontrada is None:
            raise ValueError("No existe una venta con ese código.")

        if codigo in self.__ventas_anuladas:
            return False

        gerente.autorizar_anulacion_venta(codigo, motivo)

        self.__ventas_anuladas[codigo] = {
            "motivo": motivo,
            "gerente": gerente.codigo_empleado,
            "fecha_anulacion": datetime.now()
        }

        return True

    def venta_esta_anulada(self, codigo: str) -> bool:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de venta no puede estar vacío.")

        return codigo.strip() in self.__ventas_anuladas

    def obtener_motivo_anulacion(self, codigo: str) -> str | None:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de venta no puede estar vacío.")

        registro = self.__ventas_anuladas.get(codigo.strip())

        if registro is None:
            return None

        return registro["motivo"]

    def ventas_anuladas(self) -> list[Venta]:
        """Devuelve las ventas que tienen una anulación registrada."""

        return [
            venta for venta in self.listar_ventas()
            if venta.codigo in self.__ventas_anuladas
        ]

    def aplicar_descuento_especial(
        self,
        reserva,
        gerente: Gerente,
        porcentaje: float
    ) -> bool:
        """Registra la autorización de un descuento especial."""

        self.__validar_gerente(gerente)

        if reserva is None:
            raise ValueError("La reserva no puede ser nula.")

        if not hasattr(reserva, "codigo"):
            raise TypeError("La reserva debe tener un código.")

        gerente.autorizar_descuento_especial(reserva, porcentaje)
        if hasattr(reserva, "establecer_descuento_especial"):
            reserva.establecer_descuento_especial(porcentaje)

        self.__descuentos_especiales[reserva.codigo] = {
            "porcentaje": porcentaje,
            "gerente": gerente.codigo_empleado
        }

        return True

    def obtener_descuento_especial_autorizado(
        self,
        codigo_reserva: str
    ) -> dict | None:
        if not isinstance(codigo_reserva, str) or not codigo_reserva.strip():
            raise ValueError(
                "El código de reserva no puede estar vacío."
            )

        registro = self.__descuentos_especiales.get(
            codigo_reserva.strip()
        )

        if registro is None:
            return None

        return registro.copy()

    def establecer_estado_emergencia(
        self,
        activo: bool,
        gerente: Gerente
    ) -> bool:
        """Activa o desactiva el estado de emergencia con autorización."""

        self.__validar_gerente(gerente)

        gerente.autorizar_estado_emergencia(activo)

        self.__estado_emergencia = activo
        if self.__gestor is not None:
            self.__gestor.establecer_estado_emergencia(activo)

        return self.__estado_emergencia

    @property
    def estado_emergencia(self) -> bool:
        return self.__estado_emergencia

    def exportar_estado(self) -> dict:
        """
        Devuelve los registros administrativos en formato serializable
        para almacenarlos en JSON.
        """

        ventas_anuladas = {}

        for codigo, registro in self.__ventas_anuladas.items():
            ventas_anuladas[codigo] = {
                "motivo": registro["motivo"],
                "gerente": registro["gerente"],
                "fecha_anulacion": (
                    registro["fecha_anulacion"].isoformat()
                )
            }

        descuentos = {
            codigo: registro.copy()
            for codigo, registro in self.__descuentos_especiales.items()
        }

        return {
            "ventas_anuladas": ventas_anuladas,
            "descuentos_especiales": descuentos,
            "estado_emergencia": self.__estado_emergencia
        }

    def cargar_estado(self, estado: dict) -> None:
        """
        Restaura los registros administrativos desde un diccionario
        previamente obtenido del repositorio JSON.
        """

        if not isinstance(estado, dict):
            raise TypeError(
                "Los datos administrativos deben ser un diccionario."
            )

        ventas_anuladas = estado.get("ventas_anuladas", {})
        descuentos = estado.get("descuentos_especiales", {})
        emergencia = estado.get("estado_emergencia", False)

        if not isinstance(ventas_anuladas, dict):
            raise TypeError(
                "Los registros de ventas anuladas deben ser un diccionario."
            )

        if not isinstance(descuentos, dict):
            raise TypeError(
                "Los descuentos especiales deben ser un diccionario."
            )

        if not isinstance(emergencia, bool):
            raise TypeError(
                "El estado de emergencia debe ser True o False."
            )

        anulaciones_restauradas = {}

        for codigo, registro in ventas_anuladas.items():
            if not isinstance(codigo, str) or not codigo.strip():
                raise ValueError("Existe un código de venta inválido.")

            if not isinstance(registro, dict):
                raise TypeError(
                    "El registro de anulación debe ser un diccionario."
                )

            motivo = registro.get("motivo")
            gerente = registro.get("gerente")
            fecha_texto = registro.get("fecha_anulacion")

            if not isinstance(motivo, str) or not motivo.strip():
                raise ValueError("Existe un motivo de anulación inválido.")

            if not isinstance(gerente, str) or not gerente.strip():
                raise ValueError("Existe un código de gerente inválido.")

            if not isinstance(fecha_texto, str):
                raise TypeError(
                    "La fecha de anulación debe ser un texto ISO."
                )

            try:
                fecha_anulacion = datetime.fromisoformat(fecha_texto)
            except ValueError as error:
                raise ValueError(
                    "La fecha de anulación no tiene un formato válido."
                ) from error

            anulaciones_restauradas[codigo] = {
                "motivo": motivo,
                "gerente": gerente,
                "fecha_anulacion": fecha_anulacion
            }

        descuentos_restaurados = {}

        for codigo, registro in descuentos.items():
            if not isinstance(codigo, str) or not codigo.strip():
                raise ValueError("Existe un código de reserva inválido.")

            if not isinstance(registro, dict):
                raise TypeError(
                    "El descuento debe estar almacenado en un diccionario."
                )

            porcentaje = registro.get("porcentaje")
            gerente = registro.get("gerente")

            if (
                isinstance(porcentaje, bool)
                or not isinstance(porcentaje, (int, float))
                or not isfinite(porcentaje)
                or porcentaje <= 0
                or porcentaje > 100
            ):
                raise ValueError("Existe un porcentaje de descuento inválido.")

            if not isinstance(gerente, str) or not gerente.strip():
                raise ValueError("Existe un código de gerente inválido.")

            descuentos_restaurados[codigo] = {
                "porcentaje": porcentaje,
                "gerente": gerente
            }

        if self.__controlador_pagos is not None:
            codigos_ventas = {venta.codigo for venta in self.listar_ventas()}
            if not set(anulaciones_restauradas).issubset(codigos_ventas):
                raise ValueError("Existe una anulación sin venta asociada.")
        if self.__gestor is not None:
            for codigo, registro in descuentos_restaurados.items():
                reserva = self.__gestor.buscar_reserva(codigo)
                if reserva is None or reserva.descuento_especial * 100 != Decimal(str(registro["porcentaje"])):
                    raise ValueError("Existe un descuento sin reserva asociada o con porcentaje inconsistente.")
        self.__ventas_anuladas = anulaciones_restauradas
        self.__descuentos_especiales = descuentos_restaurados
        self.__estado_emergencia = emergencia
        if self.__gestor is not None:
            self.__gestor.establecer_estado_emergencia(emergencia)
