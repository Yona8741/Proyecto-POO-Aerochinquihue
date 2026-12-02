from datetime import datetime

from modelo.metodo_pago import MetodoPago
from modelo.estado_pago import EstadoPago


class Pago:
    """"" Un pago posee:
    - Código identificador.
    - Método de pago.
    - Monto en pesos chilenos.
    - Fecha de pago.
    - Estado del pago.
    - Referencia opcional de la transacción.  """""
    def __init__(
        self,
        codigo: str,
        metodo: MetodoPago,
        monto_clp: int,
        fecha_pago: datetime | None = None,
        estado: EstadoPago = EstadoPago.PENDIENTE,
        referencia: str | None = None
    ):

       
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código del pago no puede estar vacío.")

        if not isinstance(metodo, MetodoPago):
            raise TypeError("El método de pago debe ser un MetodoPago.")

        if isinstance(monto_clp, bool) or not isinstance(monto_clp, int):
            raise TypeError("El monto debe ser un número entero.")

        if monto_clp <= 0:
            raise ValueError("El monto debe ser mayor que cero.")

        if fecha_pago is not None and not isinstance(fecha_pago, datetime):
            raise TypeError("La fecha de pago debe ser datetime o None.")

        if not isinstance(estado, EstadoPago):
            raise TypeError("El estado debe ser un EstadoPago.")

        if referencia is not None:
            if not isinstance(referencia, str):
                raise TypeError("La referencia debe ser un texto o None.")

            if not referencia.strip():
                raise ValueError("La referencia no puede estar vacía.")

        if estado == EstadoPago.PAGADO and fecha_pago is None:
            raise ValueError("Un pago pagado debe tener una fecha de pago.")

        self.__codigo = codigo.strip()
        self.__metodo = metodo
        self.__monto_clp = monto_clp
        self.__fecha_pago = fecha_pago
        self.__estado = estado
        self.__referencia = (  referencia.strip() if referencia is not None else None)

    @property
    def codigo(self) -> str:
        return self.__codigo

    @property
    def metodo(self) -> MetodoPago:
        return self.__metodo

    @property
    def monto_clp(self) -> int:
        return self.__monto_clp

    @property
    def fecha_pago(self) -> datetime | None:
        return self.__fecha_pago

    @property
    def estado(self) -> EstadoPago:
        return self.__estado

    @property
    def referencia(self) -> str | None:
        return self.__referencia



    def validar_monto(self, total_esperado: int) -> bool:
        """Comprueba si el monto del pago coincide con el monto que debe cancelar el cliente."""

        if isinstance(total_esperado, bool) or not isinstance(total_esperado, int):
            raise TypeError("El total esperado debe ser un número entero.")
        if total_esperado <= 0:
            raise ValueError("El total esperado debe ser mayor que cero.")
        return self.__monto_clp == total_esperado


    def marcar_pagado(self) -> None:
        """ Marca el pago como PAGADO y registra automáticamente la fecha de pago. Solamente permite pasar desde PENDIENTE a PAGADO. """

        if self.__estado == EstadoPago.PAGADO:
            raise ValueError("El pago ya se encuentra registrado como pagado.")

        if self.__estado == EstadoPago.RECHAZADO:
            raise ValueError(  "No se puede marcar como pagado un pago rechazado." )

        self.__estado = EstadoPago.PAGADO
        self.__fecha_pago = datetime.now()

    def marcar_rechazado(self) -> None:
        """Marca el pago como RECHAZADO Solamente permite rechazar un pago pendiente """

        if self.__estado != EstadoPago.PENDIENTE:
            raise ValueError( "Solamente se pueden rechazar pagos pendientes."  )
        self.__estado = EstadoPago.RECHAZADO

    def esta_pagado(self) -> bool:
        """Indica si el pago fue realizado correctamente."""
        return self.__estado == EstadoPago.PAGADO

    def esta_pendiente(self) -> bool:
        """Indica si el pago todavía está pendiente."""
        return self.__estado == EstadoPago.PENDIENTE

    def esta_rechazado(self) -> bool:
        """Indica si el pago fue rechazado."""
        return self.__estado == EstadoPago.RECHAZADO

    def to_dict(self) -> dict:
        """ Convierte el pago a un diccionario preparado para almacenarse en JSON."""
        return {
            "codigo": self.__codigo,
            "metodo": self.__metodo.name,
            "monto_clp": self.__monto_clp,
            "fecha_pago": (
                self.__fecha_pago.isoformat()
                if self.__fecha_pago is not None
                else None
            ),
            "estado": self.__estado.name,
            "referencia": self.__referencia
        }

    @classmethod
    def from_dict(cls, datos: dict) -> "Pago":
        """ Reconstruye un objeto Pago a partir de un diccionario recuperado desde JSON.  """
        if not isinstance(datos, dict):
            raise TypeError("Los datos del pago deben ser un diccionario.")
        campos_obligatorios = {
            "codigo",
            "metodo",
            "monto_clp",
            "estado"
        }
        if not campos_obligatorios.issubset(datos):
            raise ValueError(
                "Faltan campos obligatorios para reconstruir el pago."
            )
        fecha_pago = datos.get("fecha_pago")

        if fecha_pago is not None:
            if not isinstance(fecha_pago, str):
                raise TypeError("La fecha almacenada debe ser un texto.")

            try:
                fecha_pago = datetime.fromisoformat(fecha_pago)
            except ValueError as error:
                raise ValueError("La fecha del pago no es válida.") from error

        try:
            metodo = MetodoPago[datos["metodo"]]
            estado = EstadoPago[datos["estado"]]
        except KeyError as error:
            raise ValueError(
                "El método o estado del pago no existe."
            ) from error

        return cls(
            codigo=datos["codigo"],
            metodo=metodo,
            monto_clp=datos["monto_clp"],
            fecha_pago=fecha_pago,
            estado=estado,
            referencia=datos.get("referencia")
        )
    def __str__(self) -> str:
        fecha = (
            self.__fecha_pago.strftime("%d/%m/%Y %H:%M")
            if self.__fecha_pago is not None
            else "Pendiente"
        )
        referencia = (
            self.__referencia
            if self.__referencia is not None
            else "Sin referencia"
        )
        return (
            f"Pago: {self.__codigo} | "
            f"Método: {self.__metodo.value} | "
            f"Monto: ${self.__monto_clp:,} CLP | "
            f"Estado: {self.__estado.value} | "
            f"Fecha: {fecha} | "
            f"Referencia: {referencia}"
        )
