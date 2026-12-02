import unittest
from datetime import datetime

from modelo.pago import Pago
from modelo.venta import Venta
from modelo.metodo_pago import MetodoPago
from modelo.estado_pago import EstadoPago


class TestPago(unittest.TestCase):

    def crear_pago(self):
        return Pago(
            codigo="PAG001",
            metodo=MetodoPago.EFECTIVO,
            monto_clp=25000
        )

    def test_crear_pago_correctamente(self):
        pago = self.crear_pago()

        self.assertEqual(pago.codigo, "PAG001")
        self.assertEqual(pago.metodo, MetodoPago.EFECTIVO)
        self.assertEqual(pago.monto_clp, 25000)
        self.assertEqual(pago.estado, EstadoPago.PENDIENTE)
        self.assertIsNone(pago.fecha_pago)

    def test_codigo_vacio(self):
        with self.assertRaises(ValueError):
            Pago("", MetodoPago.EFECTIVO, 25000)

    def test_metodo_invalido(self):
        with self.assertRaises(TypeError):
            Pago("PAG001", "Efectivo", 25000)

    def test_monto_no_entero(self):
        with self.assertRaises(TypeError):
            Pago("PAG001", MetodoPago.EFECTIVO, 25000.5)

    def test_monto_cero(self):
        with self.assertRaises(ValueError):
            Pago("PAG001", MetodoPago.EFECTIVO, 0)

    def test_validar_monto_correcto(self):
        pago = self.crear_pago()

        self.assertTrue(pago.validar_monto(25000))

    def test_validar_monto_incorrecto(self):
        pago = self.crear_pago()

        self.assertFalse(pago.validar_monto(30000))

    def test_validar_monto_con_tipo_invalido(self):
        pago = self.crear_pago()

        with self.assertRaises(TypeError):
            pago.validar_monto(25000.5)

    def test_marcar_pagado(self):
        pago = self.crear_pago()
        pago.marcar_pagado()

        self.assertEqual(pago.estado, EstadoPago.PAGADO)
        self.assertIsNotNone(pago.fecha_pago)
        self.assertTrue(pago.esta_pagado())

    def test_no_puede_pagar_dos_veces(self):
        pago = self.crear_pago()
        pago.marcar_pagado()

        with self.assertRaises(ValueError):
            pago.marcar_pagado()

    def test_marcar_rechazado(self):
        pago = self.crear_pago()
        pago.marcar_rechazado()

        self.assertEqual(pago.estado, EstadoPago.RECHAZADO)
        self.assertTrue(pago.esta_rechazado())

    def test_no_puede_pagar_un_pago_rechazado(self):
        pago = self.crear_pago()
        pago.marcar_rechazado()

        with self.assertRaises(ValueError):
            pago.marcar_pagado()

    def test_no_puede_rechazar_un_pago_pagado(self):
        pago = self.crear_pago()
        pago.marcar_pagado()

        with self.assertRaises(ValueError):
            pago.marcar_rechazado()

    def test_convertir_pago_a_diccionario(self):
        pago = self.crear_pago()
        datos = pago.to_dict()

        self.assertEqual(datos["codigo"], "PAG001")
        self.assertEqual(datos["metodo"], "EFECTIVO")
        self.assertEqual(datos["monto_clp"], 25000)
        self.assertEqual(datos["estado"], "PENDIENTE")

    def test_reconstruir_pago_desde_diccionario(self):
        pago = self.crear_pago()
        datos = pago.to_dict()

        pago_reconstruido = Pago.from_dict(datos)

        self.assertEqual(pago_reconstruido.codigo, pago.codigo)
        self.assertEqual(pago_reconstruido.metodo, pago.metodo)
        self.assertEqual(pago_reconstruido.monto_clp, pago.monto_clp)
        self.assertEqual(pago_reconstruido.estado, pago.estado)

    def test_reconstruir_pago_con_datos_invalidos(self):
        with self.assertRaises(TypeError):
            Pago.from_dict("datos incorrectos")

    def test_reconstruir_pago_con_campos_faltantes(self):
        with self.assertRaises(ValueError):
            Pago.from_dict({"codigo": "PAG001"})


class TestVenta(unittest.TestCase):

    def crear_venta(self):
        return Venta(
            codigo="VEN001",
            fecha_venta=datetime(2026, 12, 1, 15, 30),
            monto_clp=50000,
            exenta=False
        )

    def test_crear_venta_correctamente(self):
        venta = self.crear_venta()

        self.assertEqual(venta.codigo, "VEN001")
        self.assertEqual(venta.monto_clp, 50000)
        self.assertFalse(venta.exenta)

    def test_codigo_vacio(self):
        with self.assertRaises(ValueError):
            Venta(
                "",
                datetime.now(),
                50000,
                False
            )

    def test_fecha_invalida(self):
        with self.assertRaises(TypeError):
            Venta("VEN001", "01/12/2026", 50000, False)

    def test_monto_no_entero(self):
        with self.assertRaises(TypeError):
            Venta("VEN001", datetime.now(), 50000.5, False)

    def test_monto_negativo(self):
        with self.assertRaises(ValueError):
            Venta("VEN001", datetime.now(), -1000, False)

    def test_venta_exenta_con_monto_positivo(self):
        with self.assertRaises(ValueError):
            Venta("VEN001", datetime.now(), 50000, True)

    def test_venta_exenta_con_monto_cero(self):
        venta = Venta(
            "VEN002",
            datetime.now(),
            0,
            True
        )

        self.assertTrue(venta.exenta)
        self.assertEqual(venta.obtener_monto(), 0)
        self.assertTrue(venta.esta_exenta())

    def test_obtener_monto(self):
        venta = self.crear_venta()

        self.assertEqual(venta.obtener_monto(), 50000)

    def test_convertir_venta_a_diccionario(self):
        venta = self.crear_venta()
        datos = venta.to_dict()

        self.assertEqual(datos["codigo"], "VEN001")
        self.assertEqual(datos["monto_clp"], 50000)
        self.assertFalse(datos["exenta"])

    def test_reconstruir_venta_desde_diccionario(self):
        venta = self.crear_venta()
        datos = venta.to_dict()

        venta_reconstruida = Venta.from_dict(datos)

        self.assertEqual(venta_reconstruida.codigo, venta.codigo)
        self.assertEqual(
            venta_reconstruida.fecha_venta,
            venta.fecha_venta
        )
        self.assertEqual(
            venta_reconstruida.monto_clp,
            venta.monto_clp
        )
        self.assertEqual(venta_reconstruida.exenta, venta.exenta)

    def test_reconstruir_venta_con_datos_invalidos(self):
        with self.assertRaises(TypeError):
            Venta.from_dict("datos incorrectos")

    def test_reconstruir_venta_con_campos_faltantes(self):
        with self.assertRaises(ValueError):
            Venta.from_dict({"codigo": "VEN001"})


if __name__ == "__main__":
    unittest.main()
