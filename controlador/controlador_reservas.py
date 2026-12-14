from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from modelo.cliente import Cliente
from modelo.estado_reserva import EstadoReserva
from modelo.gestor_reservas import GestorReservas
from modelo.vuelo import Vuelo
from modelo.sistema import SistemaAeroChinquihue


class ControladorReservas:
    def __init__(
        self,
        gestor: GestorReservas | None = None,
        vuelos: list[Vuelo] | dict[str, Vuelo] | None = None,
        sistema: SistemaAeroChinquihue | None = None,
    ) -> None:
        self.__gestor = gestor if gestor is not None else GestorReservas()
        self.__vuelos: dict[str, Vuelo] = {}
        self.__sistema = sistema
        self.controlador_pagos = None
        if vuelos is not None:
            self.cargar_vuelos(vuelos)

    @property
    def gestor(self) -> GestorReservas:
        return self.__gestor

    def cargar_vuelos(self, vuelos: list[Vuelo] | dict[str, Vuelo]) -> None:
        if isinstance(vuelos, dict):
            for vuelo in vuelos.values():
                self.registrar_vuelo(vuelo)
        elif isinstance(vuelos, (list, tuple, set)):
            for vuelo in vuelos:
                self.registrar_vuelo(vuelo)
        else:
            raise TypeError("vuelos debe ser una lista, tupla, conjunto o diccionario de Vuelo.")

    def registrar_vuelo(self, vuelo: Vuelo) -> None:
        if not isinstance(vuelo, Vuelo):
            raise TypeError("vuelo debe ser una instancia de Vuelo.")
        codigo = getattr(vuelo, "codigo", None)
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El vuelo debe tener un código válido.")
        if self.__sistema is not None:
            if self.__sistema.buscar_vuelo(codigo) is vuelo:
                return
            if not self.__sistema.registrar_vuelo(vuelo):
                raise ValueError("No fue posible registrar el vuelo en el sistema.")
            return
        self.__vuelos[codigo.strip()] = vuelo

    def buscar_vuelo(self, codigo_vuelo: str) -> Vuelo | None:
        if not isinstance(codigo_vuelo, str) or not codigo_vuelo.strip():
            return None
        if self.__sistema is not None:
            return self.__sistema.buscar_vuelo(codigo_vuelo.strip())
        return self.__vuelos.get(codigo_vuelo.strip())

    def listar_vuelos(self) -> list[Vuelo]:
        if self.__sistema is not None:
            return self.__sistema.consultar_vuelos()
        return list(self.__vuelos.values())

    def buscar_vuelos_para_encomienda(self, destino: str, peso_kg: Decimal | int | float | str, desde: date | None = None) -> list[Vuelo]:
        if not isinstance(destino, str) or not destino.strip():
            raise ValueError("Debe indicar un destino.")
        if isinstance(peso_kg, bool):
            raise ValueError("El peso debe ser numérico y positivo.")
        try:
            peso = Decimal(str(peso_kg))
        except InvalidOperation as error:
            raise ValueError("El peso debe ser numérico y positivo.") from error
        if not peso.is_finite() or peso <= 0:
            raise ValueError("El peso debe ser numérico y positivo.")
        if desde is None:
            desde = date.today()
        if not isinstance(desde, date) or isinstance(desde, datetime):
            raise TypeError("La fecha de búsqueda debe ser de tipo date.")
        vuelos = [vuelo for vuelo in self.listar_vuelos()
                  if vuelo.destino.nombre.casefold() == destino.strip().casefold()
                  and vuelo.fecha >= desde and vuelo.admite_encomienda(peso)]
        return sorted(vuelos, key=lambda vuelo: (vuelo.fecha, vuelo.hora, vuelo.codigo))

    def listar_clientes(self) -> list[Cliente]:
        return self.__gestor.listar_clientes()

    def buscar_cliente(self, rut: str) -> Cliente | None:
        return self.__gestor.buscar_cliente(rut)

    def actualizar_cliente(self, rut: str, datos: dict) -> Cliente:
        return self.__gestor.actualizar_cliente(rut, datos)

    def eliminar_cliente(self, rut: str) -> None:
        self.__gestor.eliminar_cliente(rut)

    def registrar_cliente(
        self,
        rut: str,
        nombre: str,
        telefono: str = "",
        correo: str = "",
        vuelos_realizados: int = 0,
        es_personal_emergencias: bool = False,
    ) -> dict[str, Any]:
        cliente = Cliente(
            rut=rut,
            nombre=nombre,
            telefono=telefono,
            correo=correo,
            vuelos_realizados=vuelos_realizados,
            es_personal_emergencias=es_personal_emergencias,
        )
        self.__gestor.registrar_cliente(cliente)
        return {
            "rut": cliente.rut,
            "nombre": cliente.nombre,
            "frecuente": cliente.es_cliente_frecuente(),
            "emergencias": cliente.es_personal_emergencias,
        }

    def crear_reserva_pasaje(
        self,
        codigo: str,
        rut_cliente: str,
        codigo_vuelo: str,
        asiento: str,
        confirmar_inmediatamente: bool = False,
    ) -> dict[str, Any]:
        vuelo = self.__obtener_vuelo_obligatorio(codigo_vuelo)
        reserva = self.__gestor.crear_reserva_pasaje(
            codigo=codigo,
            rut_cliente=rut_cliente,
            vuelo=vuelo,
            asiento=asiento,
            confirmar_inmediatamente=confirmar_inmediatamente,
        )
        return self._serializar_reserva(reserva)

    def crear_reserva_encomienda(
        self,
        codigo: str,
        rut_cliente: str,
        codigo_vuelo: str,
        peso_kg: Decimal | int | float | str,
        destinatario: str,
        tipo_bulto: str,
        observacion: str = "",
        fecha_entrega_estimada=None,
        confirmar_inmediatamente: bool = False,
    ) -> dict[str, Any]:
        vuelo = self.__obtener_vuelo_obligatorio(codigo_vuelo)
        if fecha_entrega_estimada is not None and fecha_entrega_estimada < vuelo.fecha:
            raise ValueError("La entrega estimada no puede ser anterior al vuelo.")
        reserva = self.__gestor.crear_reserva_encomienda(
            codigo=codigo,
            rut_cliente=rut_cliente,
            vuelo=vuelo,
            peso_kg=peso_kg,
            destinatario=destinatario,
            tipo_bulto=tipo_bulto,
            observacion=observacion,
            fecha_entrega_estimada=fecha_entrega_estimada,
            confirmar_inmediatamente=confirmar_inmediatamente,
        )
        return self._serializar_reserva(reserva)

    def confirmar_reserva(self, codigo_reserva: str) -> dict[str, Any]:
        self.__gestor.confirmar_reserva(codigo_reserva)
        reserva = self.__gestor.buscar_reserva(codigo_reserva)
        if reserva is None:
            raise ValueError(f"No se encontró la reserva {codigo_reserva}.")
        return self._serializar_reserva(reserva)

    def cancelar_reserva(self, codigo_reserva: str) -> dict[str, Any]:
        if self.controlador_pagos is not None and self.controlador_pagos.reserva_facturada(codigo_reserva.strip()):
            raise ValueError("La reserva tiene un pago o venta registrado; requiere gestión administrativa.")
        self.__gestor.cancelar_reserva(codigo_reserva)
        reserva = self.__gestor.buscar_reserva(codigo_reserva)
        if reserva is None:
            raise ValueError(f"No se encontró la reserva {codigo_reserva}.")
        return self._serializar_reserva(reserva)

    def listar_reservas(self, estado: EstadoReserva | None = None) -> list[dict[str, Any]]:
        reservas = self.__gestor.listar_reservas(estado=estado)
        return [self._serializar_reserva(r) for r in reservas]

    def obtener_resumen_ingresos(self, solo_confirmadas: bool = True) -> dict[str, Any]:
        total = self.__gestor.calcular_total_recaudado(solo_confirmadas=solo_confirmadas)
        return {
            "solo_confirmadas": solo_confirmadas,
            "total_clp": total,
            "total_formateado": f"${total:,}".replace(",", "."),
        }

    def _serializar_reserva(self, reserva) -> dict[str, Any]:
        datos: dict[str, Any] = {
            "codigo": reserva.codigo,
            "tipo": type(reserva).__name__,
            "estado": reserva.estado.value,
            "rut_cliente": reserva.cliente.rut,
            "nombre_cliente": reserva.cliente.nombre,
            "codigo_vuelo": getattr(reserva.vuelo, "codigo", ""),
            "descuento_pct": reserva.obtener_porcentaje_descuento() * Decimal("100"),
            "precio_base_clp": reserva.calcular_precio_base(),
            "precio_final_clp": reserva.calcular_precio_final(),
            "precio_congelado_clp": reserva.precio_congelado,
        }
        if hasattr(reserva, "asiento"):
            datos["asiento"] = reserva.asiento
        if hasattr(reserva, "peso_kg"):
            datos["peso_kg"] = reserva.peso_kg
            datos["destinatario"] = reserva.destinatario
            datos["tipo_bulto"] = reserva.tipo_bulto
            datos["observacion"] = reserva.observacion
            datos["fecha_entrega_estimada"] = reserva.fecha_entrega_estimada
        return datos

    def __obtener_vuelo_obligatorio(self, codigo_vuelo: str) -> Vuelo:
        vuelo = self.buscar_vuelo(codigo_vuelo)
        if vuelo is None:
            raise ValueError(f"No existe un vuelo registrado con el código {codigo_vuelo}.")
        return vuelo
