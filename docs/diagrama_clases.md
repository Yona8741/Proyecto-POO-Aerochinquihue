# Diagrama de clases — AeroChinquihue
Avance 3 · Universidad de Los Lagos · Jonathan Paredes, Vicente Aguero y Benjamin Gonzalez.

Diagrama lógico derivado del código de la rama de integración. Se muestran atributos y operaciones representativos; se omiten constructores repetitivos, propiedades de lectura y métodos auxiliares de Qt para favorecer la legibilidad. Las flechas discontinuas indican dependencias, no almacenamiento por propiedad.

## Modelo de dominio
```mermaid
classDiagram
direction TB
class SistemaAeroChinquihue {
  +list destinos
  +list aviones
  +list vuelos
  +registrar_vuelo(vuelo) bool
  +actualizar_vuelo(codigo, fecha, hora) bool
  +eliminar_vuelo(codigo) bool
  +consultar_vuelos(fecha) list
}
class Destino {
  -str nombre
  -int precio_pasaje_clp
  -int precio_encomienda_kg_clp
  -str aerodromo_retiro
  +actualizar_tarifas(pasaje, carga)
  +calcular_costo_encomienda(peso) int
}
class Avion {
  <<abstract>>
  -str matricula
  -str modelo
  -int capacidad_pasajeros
  -Decimal capacidad_carga_kg
  +obtener_capacidad_pasajeros() int
  +obtener_capacidad_carga_kg() Decimal
}
class Cessna310
class Cessna208Caravan
class LET410UVPE20
class Vuelo {
  -str codigo
  -date fecha
  -time hora
  -EstadoVuelo estado
  -bool extraordinario
  -list reservas
  -dict asientos_ocupados
  -dict carga_ocupada
  +acepta_reservas() bool
  +asiento_disponible(asiento) bool
  +asientos_disponibles() int
  +carga_disponible_kg() Decimal
  +reprogramar(fecha, hora)
  +cambiar_estado(estado)
}
class Cliente {
  -str rut
  -str nombre
  -str telefono
  -str correo
  -int vuelos_realizados
  -bool es_personal_emergencias
  +es_cliente_frecuente() bool
  +registrar_vuelo_completado(cantidad)
}
class Reserva {
  <<abstract>>
  -str codigo
  -EstadoReserva estado
  -Decimal precio_congelado
  -Decimal descuento_especial
  -bool estado_emergencia
  +calcular_precio_base()* Decimal
  +calcular_precio_final() Decimal
  +confirmar()
  +cancelar()
  +establecer_descuento_especial(porcentaje)
}
class ReservaPasaje {
  -str asiento
  +calcular_precio_base() Decimal
}
class ReservaEncomienda {
  -Decimal peso_kg
  -str destinatario
  -str tipo_bulto
  -str observacion
  -date fecha_entrega_estimada
  +calcular_precio_base() Decimal
  +ajustar_fecha_entrega()
}
class GestorReservas {
  -dict clientes
  -dict reservas
  -bool estado_emergencia
  +crear_reserva_pasaje()
  +crear_reserva_encomienda()
  +confirmar_reserva(codigo)
  +cancelar_reserva(codigo)
  +listar_reservas() list
}
class EstadoVuelo {
  <<enumeration>>
  PROGRAMADO
  REPROGRAMADO
  EN_SERVICIO
  FINALIZADO
  CANCELADO
}
class EstadoReserva {
  <<enumeration>>
  PENDIENTE
  CONFIRMADA
  CANCELADA
}
Avion <|-- Cessna310
Avion <|-- Cessna208Caravan
Avion <|-- LET410UVPE20
Reserva <|-- ReservaPasaje
Reserva <|-- ReservaEncomienda
SistemaAeroChinquihue "1" o-- "0..*" Destino
SistemaAeroChinquihue "1" o-- "0..*" Avion
SistemaAeroChinquihue "1" o-- "0..*" Vuelo
Vuelo "0..*" --> "1" Destino
Vuelo "0..*" --> "1" Avion
Reserva "0..*" --> "1" Cliente
Reserva "0..*" --> "1" Vuelo
GestorReservas "1" o-- "0..*" Cliente
GestorReservas "1" o-- "0..*" Reserva
Vuelo ..> EstadoVuelo
Reserva ..> EstadoReserva
```

## Pagos, administración y persistencia
```mermaid
classDiagram
direction TB
class Empleado {
  <<abstract>>
  -str codigo_empleado
  -str nombre
  +obtener_rol()* str
}
class Asistente {
  +cotizar(reserva) int
  +solicitar_reserva(reserva) bool
}
class Gerente {
  +autorizar_vuelo_extraordinario(vuelo) bool
  +autorizar_descuento_especial(reserva, porcentaje) bool
  +autorizar_anulacion_venta(codigo, motivo) bool
  +autorizar_estado_emergencia(activo) bool
}
class Pago {
  -str codigo
  -MetodoPago metodo
  -int monto_clp
  -datetime fecha_pago
  -EstadoPago estado
  -str referencia
  +validar_monto(total) bool
  +marcar_pagado()
  +to_dict() dict
}
class Venta {
  -str codigo
  -datetime fecha_venta
  -int monto_clp
  -bool exenta
  +obtener_monto() int
  +to_dict() dict
}
class MetodoPago {
  <<enumeration>>
  EFECTIVO
  TRANSFERENCIA
  TARJETA
}
class EstadoPago {
  <<enumeration>>
  PENDIENTE
  PAGADO
  RECHAZADO
}
class ControladorPagos {
  -list pagos
  -list ventas
  -dict pagos_por_reserva
  -dict ventas_por_reserva
  +cobrar_reserva(reserva, pago) Venta
  +registrar_pago(reserva, pago) bool
  +registrar_venta(reserva) bool
  +restaurar_registros()
}
class ControladorAdministracion {
  -dict ventas_anuladas
  -dict descuentos_especiales
  -bool estado_emergencia
  +total_ventas_diarias(fecha) int
  +vuelos_en_servicio(fecha) list
  +registrar_vuelo_extraordinario(vuelo, gerente) bool
  +anular_venta(codigo, gerente, motivo) bool
  +aplicar_descuento_especial(reserva, gerente, porcentaje) bool
  +establecer_estado_emergencia(activo, gerente) bool
}
class RepositorioJSON {
  -Path ruta
  +guardar()
  +cargar() dict
  +reconstruir_sistema(resultado)
}
class Reserva
class GestorReservas
class SistemaAeroChinquihue
Empleado <|-- Asistente
Empleado <|-- Gerente
Pago ..> MetodoPago
Pago ..> EstadoPago
ControladorPagos "1" o-- "0..*" Pago
ControladorPagos "1" o-- "0..*" Venta
ControladorPagos ..> Reserva : relacion por codigo
ControladorAdministracion --> ControladorPagos
ControladorAdministracion --> SistemaAeroChinquihue
ControladorAdministracion --> GestorReservas
ControladorAdministracion ..> Gerente
Asistente ..> Reserva
RepositorioJSON ..> SistemaAeroChinquihue
RepositorioJSON ..> GestorReservas
RepositorioJSON ..> Pago
RepositorioJSON ..> Venta
```

## Arquitectura e interfaces
```mermaid
classDiagram
direction TB
class VentanaPrincipal
class VistaPrincipal
class VistaVuelos
class VistaDestinos
class VistaAviones
class VistaReservas
class VistaEncomiendas
class DialogoClientes
class VistaPagos
class VistaAdministracion
class ControladorVuelos
class ControladorReservas
class ControladorPagos
class ControladorAdministracion
class SistemaAeroChinquihue
class GestorReservas
class RepositorioJSON
VentanaPrincipal *-- VistaPrincipal
VentanaPrincipal *-- VistaVuelos
VentanaPrincipal *-- VistaDestinos
VentanaPrincipal *-- VistaAviones
VentanaPrincipal *-- VistaReservas
VentanaPrincipal *-- VistaEncomiendas
VentanaPrincipal *-- VistaPagos
VentanaPrincipal *-- VistaAdministracion
VentanaPrincipal ..> DialogoClientes
VentanaPrincipal --> RepositorioJSON
VistaPrincipal --> ControladorVuelos
VistaVuelos --> ControladorVuelos
VistaVuelos --> ControladorAdministracion
VistaDestinos --> ControladorVuelos
VistaAviones --> ControladorVuelos
VistaReservas --> ControladorReservas
VistaEncomiendas --> ControladorReservas
DialogoClientes --> ControladorReservas
VistaPagos --> ControladorPagos
VistaPagos --> ControladorReservas
VistaAdministracion --> ControladorAdministracion
ControladorVuelos --> SistemaAeroChinquihue
ControladorReservas --> SistemaAeroChinquihue
ControladorReservas --> GestorReservas
ControladorReservas --> ControladorPagos
ControladorAdministracion --> SistemaAeroChinquihue
ControladorAdministracion --> ControladorPagos
ControladorAdministracion --> GestorReservas
```

La ventana principal y las vistas comparten los controladores; las reservas referencian los mismos objetos Vuelo del catálogo. Pago y Venta se enlazan con la reserva mediante identificadores administrados por ControladorPagos, no mediante un atributo de referencia directa en las clases Pago y Venta. Las capacidades de pasajeros y encomiendas se representan de forma independiente en este modelo académico.
