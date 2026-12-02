from abc import ABC, abstractmethod

class Empleado(ABC):
    """
    Clase base abstracta que representa a un empleado
    de AeroChinquihue.

    Los empleados poseen:
    - Código identificador.
    - Nombre.

    Esta clase sirve como base para Asistente y Gerente.
    """

    def __init__(
        self,
        codigo_empleado: str,
        nombre: str
    ):

        if not isinstance(codigo_empleado, str) or not codigo_empleado.strip():
            raise ValueError(
                "El código del empleado no puede estar vacío."
            )

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError(
                "El nombre del empleado no puede estar vacío."
            )


        self.__codigo_empleado = codigo_empleado.strip()
        self.__nombre = nombre.strip()

    @property
    def codigo_empleado(self) -> str:
        return self.__codigo_empleado

    @property
    def nombre(self) -> str:
        return self.__nombre


    @abstractmethod
    def obtener_rol(self) -> str:
        """
        Devuelve el rol que desempeña el empleado.

        Cada subclase debe implementar este método.
        """
        pass

    def __str__(self) -> str:
        return (
            f"Empleado: {self.__nombre} | "
            f"Código: {self.__codigo_empleado} | "
            f"Rol: {self.obtener_rol()}"
        )
