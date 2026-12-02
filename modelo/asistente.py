
from modelo.empleado import Empleado


class Asistente(Empleado):
    """
    Representa a un asistente de AeroChinquihue.

    El asistente puede:
    - Cotizar reservas.
    - Solicitar reservas.

    Hereda el código y nombre desde Empleado.
    """

    def __init__(
        self,
        codigo_empleado: str,
        nombre: str
    ):
        super().__init__(codigo_empleado, nombre)

    def obtener_rol(self) -> str:
        """
        Devuelve el rol del empleado.
        """
        return "Asistente"



    def cotizar(self, reserva) -> int:
        """
        Obtiene el precio final de una reserva.

        Recibe una reserva y devuelve su precio final
        en pesos chilenos.
        """

        if reserva is None:
            raise ValueError(
                "No se puede cotizar una reserva inexistente."
            )

        if not hasattr(reserva, "calcular_total"):
            raise TypeError(
                "La reserva no posee el método calcular_total()."
            )

        total = reserva.calcular_total()

        if isinstance(total, bool) or not isinstance(total, int):
            raise TypeError(
                "El total de la reserva debe ser un número entero."
            )

        if total < 0:
            raise ValueError(
                "El total de la reserva no puede ser negativo."
            )

        return total

    def solicitar_reserva(self, reserva) -> bool:
        """ Verifica que exista una reserva válida para solicitar
        su registro.  La incorporación efectiva al sistema corresponde
        al controlador o al sistema principal.
        """

        if reserva is None:
            raise ValueError(
                "No se puede solicitar una reserva inexistente."
            )

        if not hasattr(reserva, "calcular_total"):
            raise TypeError(
                "El objeto proporcionado no es una reserva válida."
            )

        if not hasattr(reserva, "codigo"):
            raise TypeError(
                "La reserva debe poseer un código identificador."
            )

        return True
