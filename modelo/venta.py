from datetime import datetime

class Venta:
    """
    Representa una venta realizada por AeroChinquihue.

    Una venta posee:
    - Código identificador.
    - Fecha en que se realizó la venta.
    - Monto total en pesos chilenos.
    - Indicador de venta exenta.

    Las ventas pueden ser normales o exentas.
    Una venta exenta no genera cobro al cliente.
    """

    def __init__(
        self,
        codigo: str,
        fecha_venta: datetime,
        monto_clp: int,
        exenta: bool
    ):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError( "El código de la venta no puede estar vacío." )
        if not isinstance(fecha_venta, datetime):
            raise TypeError("La fecha de venta debe ser un objeto datetime.")
        if isinstance(monto_clp, bool) or not isinstance(monto_clp, int):
            raise TypeError("El monto de la venta debe ser un número entero.")
        if monto_clp < 0:
            raise ValueError( "El monto de la venta no puede ser negativo.   "   )
        if not isinstance(exenta, bool):
            raise TypeError("El indicador de venta exenta debe ser True o False."  )
        if exenta and monto_clp != 0:
            raise ValueError( "Una venta exenta debe tener un monto de cero.")

        self.__codigo = codigo.strip()
        self.__fecha_venta = fecha_venta
        self.__monto_clp = monto_clp
        self.__exenta = exenta

    @property
    def codigo(self) -> str:
        return self.__codigo

    @property
    def fecha_venta(self) -> datetime:
        return self.__fecha_venta

    @property
    def monto_clp(self) -> int:
        return self.__monto_clp

    @property
    def exenta(self) -> bool:
        return self.__exenta


    def obtener_monto(self) -> int:
        """  Devuelve el monto total de la venta en pesos chilenos."""

        return self.__monto_clp

    def esta_exenta(self) -> bool:
        """Indica si la venta está exenta de cobro."""

        return self.__exenta

    def to_dict(self) -> dict:
        """  Convierte la venta en un diccionario preparado para almacenarse en JSON.  """

        return {
            "codigo": self.__codigo,
            "fecha_venta": self.__fecha_venta.isoformat(),
            "monto_clp": self.__monto_clp,
            "exenta": self.__exenta
        }

    @classmethod
    def from_dict(cls, datos: dict) -> "Venta":
        """Reconstruye una venta a partir de un diccionario recuperado desde JSON.
        """

        if not isinstance(datos, dict):
            raise TypeError( "Los datos de la venta deben ser un diccionario." )

        campos_obligatorios = {
            "codigo",
            "fecha_venta",
            "monto_clp",
            "exenta"}
        if not campos_obligatorios.issubset(datos):
            raise ValueError("Faltan campos obligatorios para reconstruir la venta.")
        fecha = datos["fecha_venta"]
        if not isinstance(fecha, str):
            raise TypeError("La fecha almacenada debe ser un texto.")
        try:
            fecha_venta = datetime.fromisoformat(fecha)
        except ValueError as error:
            raise ValueError("La fecha de la venta no tiene un formato válido." ) from error
        return cls(
            codigo=datos["codigo"],
            fecha_venta=fecha_venta,
            monto_clp=datos["monto_clp"],
            exenta=datos["exenta"])

    def __str__(self) -> str:
        fecha = self.__fecha_venta.strftime("%d/%m/%Y %H:%M")

        tipo_venta = "Exenta" if self.__exenta else "Normal"

        return (
            f"Venta: {self.__codigo} | "
            f"Fecha: {fecha} | "
            f"Monto: ${self.__monto_clp:,} CLP | "
            f"Tipo: {tipo_venta}" )
