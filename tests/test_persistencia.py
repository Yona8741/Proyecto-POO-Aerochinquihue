
import unittest
import tempfile
import json

from pathlib import Path
from datetime import datetime

from datos.repositorio_json import RepositorioJSON
from modelo.sistema import SistemaAeroChinquihue
from modelo.pago import Pago
from modelo.venta import Venta
from modelo.metodo_pago import MetodoPago
from modelo.estado_pago import EstadoPago
from modelo.gerente import Gerente
from controlador.controlador_administracion import ControladorAdministracion


class TestRepositorioJSON(unittest.TestCase):

    def setUp(self):
        # Crea una carpeta temporal para las pruebas.
        self.directorio_temporal = tempfile.TemporaryDirectory()

        self.ruta = (
            Path(self.directorio_temporal.name)
            / "datos"
            / "registros.json"
        )

        self.repositorio = RepositorioJSON(self.ruta)

        # Sistema vacío para no depender de otros modelos.
        self.sistema = SistemaAeroChinquihue(
            destinos=[],
            aviones=[],
            vuelos=[]
        )

        self.pago = Pago(
            codigo="PAG001",
            metodo=MetodoPago.EFECTIVO,
            monto_clp=25000
        )

        self.venta = Venta(
            codigo="VEN001",
            fecha_venta=datetime(2026, 12, 1, 15, 30),
            monto_clp=25000,
            exenta=False
        )

    def tearDown(self):
        self.directorio_temporal.cleanup()


    # Pruebas de creacion y validacion


    def test_crear_repositorio(self):
        self.assertIsInstance(
            self.repositorio,
            RepositorioJSON
        )

    def test_ruta_invalida(self):
        with self.assertRaises(TypeError):
            RepositorioJSON("datos/registros.json")

    def test_archivo_no_existe_inicialmente(self):
        self.assertFalse(self.repositorio.existe())

    def test_guardar_crea_archivo_json(self):
        self.repositorio.guardar(self.sistema)

        self.assertTrue(self.repositorio.existe())

    def test_guardar_crea_directorios_necesarios(self):
        self.repositorio.guardar(self.sistema)

        self.assertTrue(self.ruta.parent.exists())
        self.assertTrue(self.ruta.exists())

    # --------------------------------------------------
    # PRUEBAS DE PAGOS Y VENTAS
    # --------------------------------------------------

    def test_guardar_pagos_y_ventas(self):
        self.repositorio.guardar(
            self.sistema,
            pagos=[self.pago],
            ventas=[self.venta]
        )

        with self.ruta.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        self.assertEqual(datos["version_esquema"], 1)
        self.assertEqual(len(datos["pagos"]), 1)
        self.assertEqual(len(datos["ventas"]), 1)

    def test_guardar_sistema_invalido(self):
        with self.assertRaises(TypeError):
            self.repositorio.guardar(None)

    def test_guardar_pago_invalido(self):
        with self.assertRaises(TypeError):
            self.repositorio.guardar(
                self.sistema,
                pagos=["pago incorrecto"]
            )

    def test_guardar_venta_invalida(self):
        with self.assertRaises(TypeError):
            self.repositorio.guardar(
                self.sistema,
                ventas=["venta incorrecta"]
            )

    def test_cargar_pagos_y_ventas(self):
        self.repositorio.guardar(
            self.sistema,
            pagos=[self.pago],
            ventas=[self.venta]
        )

        resultado = self.repositorio.cargar()

        self.assertIn("datos", resultado)
        self.assertIn("pagos", resultado)
        self.assertIn("ventas", resultado)

        self.assertEqual(len(resultado["pagos"]), 1)
        self.assertEqual(len(resultado["ventas"]), 1)

        pago_cargado = resultado["pagos"][0]
        venta_cargada = resultado["ventas"][0]

        self.assertEqual(pago_cargado.codigo, "PAG001")
        self.assertEqual(pago_cargado.monto_clp, 25000)

        self.assertEqual(venta_cargada.codigo, "VEN001")
        self.assertEqual(venta_cargada.monto_clp, 25000)

    def test_cargar_pago_y_venta_desde_json(self):
        self.repositorio.guardar(
            self.sistema,
            pagos=[self.pago],
            ventas=[self.venta]
        )

        resultado = self.repositorio.cargar()

        self.assertIsInstance(
            resultado["pagos"][0],
            Pago
        )

        self.assertIsInstance(
            resultado["ventas"][0],
            Venta
        )
    # Pruebas validacion

    def test_cargar_archivo_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            self.repositorio.cargar()

    def test_cargar_version_incompatible(self):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

        datos = {
            "version_esquema": 99,
            "pagos": [],
            "ventas": []
        }

        with self.ruta.open("w", encoding="utf-8") as archivo:
            json.dump(datos, archivo)

        with self.assertRaises(ValueError):
            self.repositorio.cargar()

    def test_cargar_json_invalido(self):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

        self.ruta.write_text(
            "contenido incorrecto",
            encoding="utf-8"
        )

        with self.assertRaises(json.JSONDecodeError):
            self.repositorio.cargar()

    # Pruebas de persistencia


    def test_guardar_y_recuperar_anulacion(self):
        controlador = ControladorAdministracion(
            self.sistema,
            [self.venta]
        )

        gerente = Gerente(
            "GER-001",
            "Gerente de prueba"
        )

        controlador.anular_venta(
            "VEN001",
            gerente,
            "Error en el registro"
        )

        self.repositorio.guardar(
            self.sistema,
            ventas=[self.venta],
            administracion=controlador.exportar_estado()
        )

        resultado = self.repositorio.cargar()

        nuevo_controlador = ControladorAdministracion(
            self.sistema,
            resultado["ventas"]
        )

        nuevo_controlador.cargar_estado(
            resultado["administracion"]
        )

        self.assertTrue(
            nuevo_controlador.venta_esta_anulada("VEN001")
        )

        self.assertEqual(
            nuevo_controlador.obtener_motivo_anulacion("VEN001"),
            "Error en el registro"
        )

        self.assertEqual(
            nuevo_controlador.total_ventas_diarias(
                self.venta.fecha_venta.date()
            ),
            0
        )

    def test_recuperar_codigo_gerente_y_fecha_anulacion(self):
        controlador = ControladorAdministracion(
            self.sistema,
            [self.venta]
        )

        gerente = Gerente(
            "GER-001",
            "Gerente de prueba"
        )

        controlador.anular_venta(
            "VEN001",
            gerente,
            "Solicitud del cliente"
        )

        estado = controlador.exportar_estado()

        registro = estado["ventas_anuladas"]["VEN001"]

        self.assertEqual(
            registro["gerente"],
            "GER-001"
        )

        self.assertIsInstance(
            registro["fecha_anulacion"],
            str
        )

    def test_guardar_y_recuperar_estado_emergencia(self):
        controlador = ControladorAdministracion(
            self.sistema
        )

        gerente = Gerente(
            "GER-001",
            "Gerente de prueba"
        )

        controlador.establecer_estado_emergencia(
            True,
            gerente
        )

        self.repositorio.guardar(
            self.sistema,
            administracion=controlador.exportar_estado()
        )

        resultado = self.repositorio.cargar()

        nuevo_controlador = ControladorAdministracion(
            self.sistema
        )

        nuevo_controlador.cargar_estado(
            resultado["administracion"]
        )

        self.assertTrue(
            nuevo_controlador.estado_emergencia
        )

    def test_cargar_json_antiguo_sin_administracion(self):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

        datos = {
            "version_esquema": 1,
            "destinos": [],
            "aviones": [],
            "vuelos": [],
            "pagos": [],
            "ventas": []
        }

        with self.ruta.open("w", encoding="utf-8") as archivo:
            json.dump(datos, archivo)

        resultado = self.repositorio.cargar()

        self.assertEqual(
            resultado["administracion"],
            {}
        )


if __name__ == "__main__":
    unittest.main()
