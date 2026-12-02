
import unittest
from datetime import date, datetime
from types import SimpleNamespace

from controlador.controlador_administracion import ControladorAdministracion
from modelo.venta import Venta
from modelo.estado_vuelo import EstadoVuelo
from modelo.gerente import Gerente


class TestControladorAdministracion(unittest.TestCase):

    def setUp(self):
        self.fecha = date(2026, 12, 2)
        self.otra_fecha = date(2026, 12, 3)

        self.venta1 = Venta(
            "VEN-001",
            datetime(2026, 12, 2, 10, 30),
            20000,
            False
        )

        self.venta2 = Venta(
            "VEN-002",
            datetime(2026, 12, 2, 12, 0),
            30000,
            False
        )

        self.venta3 = Venta(
            "VEN-003",
            datetime(2026, 12, 3, 9, 0),
            15000,
            False
        )

        self.venta_exenta = Venta(
            "VEN-004",
            datetime(2026, 12, 2, 15, 0),
            0,
            True
        )

        self.vuelo_servicio = SimpleNamespace(
            codigo="CHQ-001",
            estado=EstadoVuelo.EN_SERVICIO
        )

        self.vuelo_programado = SimpleNamespace(
            codigo="CHQ-002",
            estado=EstadoVuelo.PROGRAMADO
        )

        self.vuelo_cancelado = SimpleNamespace(
            codigo="CHQ-003",
            estado=EstadoVuelo.CANCELADO
        )

        self.sistema = SimpleNamespace(
            consultar_vuelos=lambda fecha=None: [
                self.vuelo_servicio,
                self.vuelo_programado,
                self.vuelo_cancelado
            ]
        )

        self.ventas = [
            self.venta1,
            self.venta2,
            self.venta3,
            self.venta_exenta
        ]

        self.controlador = ControladorAdministracion(
            self.sistema,
            self.ventas
        )

        self.gerente = Gerente(
            "GER-001",
            "Gerente de prueba"
        )

        self.reserva_prueba = SimpleNamespace(
            codigo="RES-001",
            calcular_precio_final=lambda: 50000
        )

    
    # Controlador
   

    def test_crear_controlador_correctamente(self):
        self.assertIsNotNone(self.controlador)

    def test_rechazar_sistema_nulo(self):
        with self.assertRaises(ValueError):
            ControladorAdministracion(None)

    def test_rechazar_sistema_invalido(self):
        with self.assertRaises(TypeError):
            ControladorAdministracion(object())

    def test_rechazar_ventas_que_no_sean_lista(self):
        with self.assertRaises(TypeError):
            ControladorAdministracion(
                self.sistema,
                "ventas"
            )

    def test_rechazar_elementos_que_no_sean_ventas(self):
        with self.assertRaises(TypeError):
            ControladorAdministracion(
                self.sistema,
                [object()]
            )

    # Consulta de ventas diarias
    
    def test_consultar_ventas_diarias(self):
        resultado = self.controlador.ventas_diarias(self.fecha)

        self.assertEqual(len(resultado), 3)
        self.assertIn(self.venta1, resultado)
        self.assertIn(self.venta2, resultado)
        self.assertIn(self.venta_exenta, resultado)
        self.assertNotIn(self.venta3, resultado)

    def test_consultar_ventas_sin_resultados(self):
        resultado = self.controlador.ventas_diarias(
            date(2026, 12, 4)
        )

        self.assertEqual(resultado, [])

    def test_rechazar_fecha_invalida_en_ventas(self):
        with self.assertRaises(TypeError):
            self.controlador.ventas_diarias("02/12/2026")

    def test_rechazar_datetime_en_ventas(self):
        with self.assertRaises(TypeError):
            self.controlador.ventas_diarias(
                datetime(2026, 12, 2, 10, 0)
            )

    # Total de ventas diarias
  
    def test_calcular_total_ventas_diarias(self):
        total = self.controlador.total_ventas_diarias(self.fecha)

        self.assertEqual(total, 50000)

    def test_calcular_total_sin_ventas(self):
        total = self.controlador.total_ventas_diarias(
            date(2026, 12, 4)
        )

        self.assertEqual(total, 0)

    # Consulta de vuelos en servicio


    def test_consultar_vuelos_en_servicio(self):
        resultado = self.controlador.vuelos_en_servicio(self.fecha)

        self.assertEqual(len(resultado), 1)
        self.assertIn(self.vuelo_servicio, resultado)
        self.assertNotIn(self.vuelo_programado, resultado)
        self.assertNotIn(self.vuelo_cancelado, resultado)

    def test_rechazar_fecha_invalida_en_vuelos(self):
        with self.assertRaises(TypeError):
            self.controlador.vuelos_en_servicio("02/12/2026")

    def test_rechazar_datetime_en_vuelos(self):
        with self.assertRaises(TypeError):
            self.controlador.vuelos_en_servicio(
                datetime(2026, 12, 2, 10, 0)
            )

 
    # Anulacion de ventas
  

    def test_anular_venta_correctamente(self):
        resultado = self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Error en el registro"
        )

        self.assertTrue(resultado)
        self.assertTrue(
            self.controlador.venta_esta_anulada("VEN-001")
        )

    def test_obtener_motivo_de_anulacion(self):
        self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Solicitud del cliente"
        )

        motivo = self.controlador.obtener_motivo_anulacion(
            "VEN-001"
        )

        self.assertEqual(motivo, "Solicitud del cliente")

    def test_no_anular_venta_dos_veces(self):
        self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Primera anulación"
        )

        resultado = self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Segunda anulación"
        )

        self.assertFalse(resultado)

    def test_rechazar_anulacion_de_venta_inexistente(self):
        with self.assertRaises(ValueError):
            self.controlador.anular_venta(
                "VEN-999",
                self.gerente,
                "Motivo de prueba"
            )

    def test_rechazar_anulacion_sin_gerente(self):
        with self.assertRaises(TypeError):
            self.controlador.anular_venta(
                "VEN-001",
                object(),
                "Motivo de prueba"
            )

    def test_rechazar_anulacion_sin_motivo(self):
        with self.assertRaises(ValueError):
            self.controlador.anular_venta(
                "VEN-001",
                self.gerente,
                " "
            )

    def test_venta_anulada_no_se_suma_al_total(self):
        self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Error de registro"
        )

        total = self.controlador.total_ventas_diarias(self.fecha)

        self.assertEqual(total, 30000)

    def test_venta_anulada_se_conserva_en_historial(self):
        self.controlador.anular_venta(
            "VEN-001",
            self.gerente,
            "Error de registro"
        )

        historial = self.controlador.ventas_diarias(self.fecha)

        self.assertIn(self.venta1, historial)

    # Descuentos especiales
    
    def test_autorizar_descuento_especial(self):
        resultado = self.controlador.aplicar_descuento_especial(
            self.reserva_prueba,
            self.gerente,
            15
        )

        self.assertTrue(resultado)

    def test_consultar_descuento_especial_autorizado(self):
        self.controlador.aplicar_descuento_especial(
            self.reserva_prueba,
            self.gerente,
            15
        )

        descuento = (
            self.controlador.obtener_descuento_especial_autorizado(
                "RES-001"
            )
        )

        self.assertEqual(descuento["porcentaje"], 15)
        self.assertEqual(descuento["gerente"], "GER-001")

    def test_rechazar_descuento_sin_gerente(self):
        with self.assertRaises(TypeError):
            self.controlador.aplicar_descuento_especial(
                self.reserva_prueba,
                object(),
                15
            )

    def test_rechazar_descuento_con_porcentaje_invalido(self):
        with self.assertRaises(ValueError):
            self.controlador.aplicar_descuento_especial(
                self.reserva_prueba,
                self.gerente,
                101
            )

    # Estado de emergencia
  
    def test_estado_emergencia_inicia_desactivado(self):
        self.assertFalse(self.controlador.estado_emergencia)

    def test_activar_estado_emergencia(self):
        resultado = self.controlador.establecer_estado_emergencia(
            True,
            self.gerente
        )

        self.assertTrue(resultado)
        self.assertTrue(self.controlador.estado_emergencia)

    def test_desactivar_estado_emergencia(self):
        self.controlador.establecer_estado_emergencia(
            True,
            self.gerente
        )

        resultado = self.controlador.establecer_estado_emergencia(
            False,
            self.gerente
        )

        self.assertFalse(resultado)
        self.assertFalse(self.controlador.estado_emergencia)

    def test_rechazar_estado_emergencia_sin_gerente(self):
        with self.assertRaises(TypeError):
            self.controlador.establecer_estado_emergencia(
                True,
                object()
            )

    def test_rechazar_estado_emergencia_con_valor_invalido(self):
        with self.assertRaises(TypeError):
            self.controlador.establecer_estado_emergencia(
                "activo",
                self.gerente
            )


if __name__ == "__main__":
    unittest.main()
