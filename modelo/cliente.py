import re


class Cliente:
    UMBRAL_FRECUENTE = 10
    _PATRON_RUT = re.compile(r"^\d{7,8}-[\dkK]$")

    def __init__(
        self,
        rut: str,
        nombre: str,
        telefono: str = "",
        correo: str = "",
        vuelos_realizados: int = 0,
        es_personal_emergencias: bool = False,
    ) -> None:
        rut_limpio = self.__validar_rut(rut)
        nombre_limpio = self.__validar_texto_obligatorio(nombre, "El nombre del cliente")
        telefono_limpio = self.__validar_texto_opcional(telefono, "telefono")
        correo_limpio = self.__validar_texto_opcional(correo, "correo")

        if isinstance(vuelos_realizados, bool) or not isinstance(vuelos_realizados, int):
            raise TypeError("vuelos_realizados debe ser un número entero.")
        if vuelos_realizados < 0:
            raise ValueError("vuelos_realizados no puede ser negativo.")
        if not isinstance(es_personal_emergencias, bool):
            raise TypeError("es_personal_emergencias debe ser un valor booleano.")

        self.__rut = rut_limpio
        self.__nombre = nombre_limpio
        self.__telefono = telefono_limpio
        self.__correo = correo_limpio
        self.__vuelos_realizados = vuelos_realizados
        self.__es_personal_emergencias = es_personal_emergencias

    @property
    def rut(self) -> str:
        return self.__rut

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def telefono(self) -> str:
        return self.__telefono

    @property
    def correo(self) -> str:
        return self.__correo

    @property
    def vuelos_realizados(self) -> int:
        return self.__vuelos_realizados

    @property
    def es_personal_emergencias(self) -> bool:
        return self.__es_personal_emergencias

    def es_cliente_frecuente(self) -> bool:
        return self.__vuelos_realizados > self.UMBRAL_FRECUENTE

    def actualizar_datos(self, nombre: str, telefono: str, correo: str, vuelos_realizados: int, es_personal_emergencias: bool) -> None:
        validado = Cliente(self.__rut, nombre, telefono, correo, vuelos_realizados, es_personal_emergencias)
        self.__nombre = validado.nombre
        self.__telefono = validado.telefono
        self.__correo = validado.correo
        self.__vuelos_realizados = validado.vuelos_realizados
        self.__es_personal_emergencias = validado.es_personal_emergencias

    def registrar_vuelo_completado(self, cantidad: int = 1) -> None:
        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            raise TypeError("cantidad debe ser un número entero.")
        if cantidad <= 0:
            raise ValueError("cantidad debe ser mayor que 0.")
        self.__vuelos_realizados += cantidad

    def __validar_rut(self, rut: str) -> str:
        if not isinstance(rut, str):
            raise TypeError("rut debe ser una cadena de texto.")
        limpio = rut.strip().upper()
        if not self._PATRON_RUT.match(limpio):
            raise ValueError("El RUT debe tener formato válido (ej. 12345678-9 o 12345678-K).")
        return limpio

    def __validar_texto_obligatorio(self, valor: str, etiqueta: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{etiqueta} no puede estar vacío.")
        return valor.strip()

    def __validar_texto_opcional(self, valor: str, campo: str) -> str:
        if not isinstance(valor, str):
            raise TypeError(f"{campo} debe ser una cadena de texto.")
        return valor.strip()
