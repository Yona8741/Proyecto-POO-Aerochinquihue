
import unittest
from datetime import date, time
from decimal import Decimal

from modelo.cliente import Cliente
from modelo.destino import Destino
from modelo.avion import Cessna310
from modelo.vuelo import Vuelo
from modelo.estado_vuelo import EstadoVuelo
from modelo.estado_reserva import EstadoReserva
from modelo.estado_pago import EstadoPago
from modelo.metodo_pago import MetodoPago
from modelo.reserva import Reserva
from modelo.reserva_pasaje import ReservaPasaje
from modelo.pago import Pago

from controlador.controlador_pagos import ControladorPagos


class ReservaGratuitaPrueba(Reserva):
    """Reserva de prueba cuyo precio es cero."""

    def calcular_precio_base(self) -> Decimal:
        return Decimal("0")

    def _ocupar_capacidad(self) -> None:
        pass

    def _liberar_capacidad(self) -> None:
        pass


class TestControladorPagos(unittest.TestCase):

    def setUp(self):
        self.controlador = ControladorPagos()

        self.cliente = Cliente(
            rut="12345678-9",
            nombre="Juan Pérez"
        )

        self.destino = Destino(
            nombre="Chaitén",
            precio_pasaje_clp=50000,
            precio_encomienda_kg_clp=1000,
            aerodromo_retiro="Aeródromo de Chaitén"
        )

        self.avion = Cessna310("CC-ABC")

        self.vuelo = Vuelo(
            codigo="V-001",
            destino=self.destino,
            avion=self.avion,
            fecha=date(2026, 12, 15),
            hora=time(10, 0),
            estado=EstadoVuelo.PROGRAMADO
        )

    def crear_reserva(self, codigo="R-001", confirmar=True):
        reserva = ReservaPasaje(
            codigo=codigo,
            cliente=self.cliente,
            vuelo=self.vuelo,
            asiento="1"
        )

        if confirmar:
            reserva.confirmar()

        return reserva

    def crear_pago(self, codigo="P-001", monto=50000):
        return Pago(
            codigo=codigo,
            metodo=MetodoPago.TRANSFERENCIA,
            monto_clp=monto
        )

    def test_registrar_pago_correctamente(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago()

        resultado = self.controlador.registrar_pago(reserva, pago)

        self.assertTrue(resultado)
        self.assertEqual(pago.estado, EstadoPago.PAGADO)
        self.assertEqual(len(self.controlador.listar_pagos()), 1)

    def test_no_registrar_pago_reserva_pendiente(self):
        reserva = self.crear_reserva(confirmar=False)
        pago = self.crear_pago()

        resultado = self.controlador.registrar_pago(reserva, pago)

        self.assertFalse(resultado)
        self.assertEqual(len(self.controlador.listar_pagos()), 0)

    def test_no_registrar_pago_duplicado(self):
        reserva = self.crear_reserva()

        primer_pago = self.crear_pago("P-001")
        segundo_pago = self.crear_pago("P-002")

        self.assertTrue(
            self.controlador.registrar_pago(reserva, primer_pago)
        )

        self.assertFalse(
            self.controlador.registrar_pago(reserva, segundo_pago)
        )

        self.assertEqual(len(self.controlador.listar_pagos()), 1)

    def test_no_registrar_codigo_pago_duplicado(self):
        primera_reserva = self.crear_reserva("R-001")
        segunda_reserva = self.crear_reserva("R-002")

        primer_pago = self.crear_pago("P-001")
        segundo_pago = self.crear_pago("P-001")

        self.assertTrue(
            self.controlador.registrar_pago(primera_reserva, primer_pago)
        )

        self.assertFalse(
            self.controlador.registrar_pago(segunda_reserva, segundo_pago)
        )

    def test_no_registrar_pago_con_monto_incorrecto(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago(monto=40000)

        resultado = self.controlador.registrar_pago(reserva, pago)

        self.assertFalse(resultado)
        self.assertEqual(len(self.controlador.listar_pagos()), 0)

    def test_no_generar_venta_sin_pago(self):
        reserva = self.crear_reserva()

        resultado = self.controlador.registrar_venta(reserva)

        self.assertFalse(resultado)
        self.assertEqual(len(self.controlador.listar_ventas()), 0)

    def test_generar_venta_despues_del_pago(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago()

        self.controlador.registrar_pago(reserva, pago)

        resultado = self.controlador.registrar_venta(reserva)

        self.assertTrue(resultado)
        self.assertEqual(len(self.controlador.listar_ventas()), 1)

        venta = self.controlador.listar_ventas()[0]

        self.assertEqual(venta.monto_clp, 50000)
        self.assertFalse(venta.exenta)

    def test_generar_venta_exenta(self):
        reserva = ReservaGratuitaPrueba(
            codigo="R-GRATIS",
            cliente=self.cliente,
            vuelo=self.vuelo
        )

        reserva.confirmar()

        resultado = self.controlador.registrar_venta(reserva)

        self.assertTrue(resultado)
        self.assertEqual(len(self.controlador.listar_ventas()), 1)

        venta = self.controlador.listar_ventas()[0]

        self.assertEqual(venta.monto_clp, 0)
        self.assertTrue(venta.exenta)

    def test_no_generar_venta_duplicada(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago()

        self.controlador.registrar_pago(reserva, pago)
        self.controlador.registrar_venta(reserva)

        resultado = self.controlador.registrar_venta(reserva)

        self.assertFalse(resultado)
        self.assertEqual(len(self.controlador.listar_ventas()), 1)

    def test_buscar_pago(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago()

        self.controlador.registrar_pago(reserva, pago)

        encontrado = self.controlador.buscar_pago("P-001")

        self.assertIsNotNone(encontrado)
        self.assertEqual(encontrado.codigo, "P-001")

    def test_buscar_pago_inexistente(self):
        resultado = self.controlador.buscar_pago("P-999")

        self.assertIsNone(resultado)

    def test_buscar_venta(self):
        reserva = self.crear_reserva()
        pago = self.crear_pago()

        self.controlador.registrar_pago(reserva, pago)
        self.controlador.registrar_venta(reserva)

        venta = self.controlador.buscar_venta("VEN-R-001")

        self.assertIsNotNone(venta)
        self.assertEqual(venta.monto_clp, 50000)

    def test_buscar_venta_inexistente(self):
        resultado = self.controlador.buscar_venta("VEN-999")

        self.assertIsNone(resultado)


if __name__ == "__main__":
    unittest.main()
