from datetime import date
from decimal import Decimal, InvalidOperation

from modelo.cliente import Cliente
from modelo.reserva import Reserva
from modelo.estado_reserva import EstadoReserva
from modelo.vuelo import Vuelo


class ReservaEncomienda(Reserva):
    def __init__(
        self,
        codigo: str,
        cliente: Cliente,
        vuelo: Vuelo,
        peso_kg: Decimal | int | float | str,
        destinatario: str,
        tipo_bulto: str,
        observacion: str = "",
        fecha_entrega_estimada: date | None = None,
    ) -> None:
        super().__init__(codigo, cliente, vuelo)

        if isinstance(peso_kg, bool) or not isinstance(peso_kg, (Decimal, int, float, str)):
            raise TypeError("peso_kg debe ser un valor numérico o Decimal.")

        try:
            peso_decimal = Decimal(str(peso_kg))
        except InvalidOperation as error:
            raise ValueError("El peso debe ser numérico.") from error
        if peso_decimal.is_nan() or peso_decimal.is_infinite() or peso_decimal <= Decimal("0"):
            raise ValueError("El peso de la encomienda debe ser mayor a 0 kg.")

        if not isinstance(destinatario, str) or not destinatario.strip():
            raise ValueError("El destinatario no puede estar vacío.")
        if not isinstance(tipo_bulto, str) or not tipo_bulto.strip():
            raise ValueError("El tipo de bulto no puede estar vacío.")
        if not isinstance(observacion, str):
            raise TypeError("observacion debe ser una cadena de texto.")
        if fecha_entrega_estimada is not None and not isinstance(fecha_entrega_estimada, date):
            raise TypeError("fecha_entrega_estimada debe ser un objeto date o None.")

        capacidad_max = getattr(vuelo.avion, "capacidad_carga_kg", None)
        if capacidad_max is not None:
            cap_decimal = Decimal(str(capacidad_max))
            if peso_decimal > cap_decimal:
                raise ValueError("El peso excede la capacidad máxima de carga del avión.")

        self.__peso_kg = peso_decimal
        self.__destinatario = destinatario.strip()
        self.__tipo_bulto = tipo_bulto.strip()
        self.__observacion = observacion.strip()
        self.__fecha_entrega_estimada = fecha_entrega_estimada

    @property
    def peso_kg(self) -> Decimal:
        return self.__peso_kg

    @property
    def destinatario(self) -> str:
        return self.__destinatario

    @property
    def tipo_bulto(self) -> str:
        return self.__tipo_bulto

    @property
    def observacion(self) -> str:
        return self.__observacion

    @property
    def fecha_entrega_estimada(self) -> date | None:
        return self.__fecha_entrega_estimada

    def ajustar_fecha_entrega(self) -> None:
        if self.estado == EstadoReserva.CANCELADA:
            return
        if self.__fecha_entrega_estimada is None or self.__fecha_entrega_estimada < self.vuelo.fecha:
            self.__fecha_entrega_estimada = self.vuelo.fecha

    def calcular_precio_base(self) -> Decimal:
        destino = self.vuelo.destino
        if hasattr(destino, "calcular_costo_encomienda") and callable(destino.calcular_costo_encomienda):
            costo = destino.calcular_costo_encomienda(self.__peso_kg)
        else:
            tarifa = Decimal(str(destino.precio_encomienda_kg_clp))
            costo = tarifa * self.__peso_kg

        if not isinstance(costo, Decimal):
            costo = Decimal(str(costo))

        return self._redondear_clp(costo)

    def _ocupar_capacidad(self) -> None:
        self.vuelo.ocupar_carga(self.__peso_kg, self)
    def _liberar_capacidad(self) -> None:
        self.vuelo.liberar_carga(self.__peso_kg, self)
