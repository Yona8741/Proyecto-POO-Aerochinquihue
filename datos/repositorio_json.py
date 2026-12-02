
import json
from pathlib import Path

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
        administracion: dict | None = None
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
                destino.to_dict()
                for destino in sistema.consultar_destinos()
            ],
            "aviones": [
                avion.to_dict()
                for avion in sistema.aviones
            ],
            "vuelos": [
                vuelo.to_dict()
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
            "administracion": administracion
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
            "administracion": administracion
        }
