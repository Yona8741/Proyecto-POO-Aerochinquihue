# Proyecto RA II — AeroChinquihue
## Sistema de gestión de AeroChinquihue — Avance 3
Universidad de Los Lagos · Ingeniería Civil en Informática · Programación Orientada a Objetos  
Jonathan Paredes · Vicente Aguero · Benjamin Gonzalez  
16 de diciembre de 2026 (fecha de entrega)

## 1. Introducción y objetivos
AeroChinquihue representa una empresa regional que conecta comunidades de Los Lagos mediante vuelos desde el aeródromo La Paloma y transporte de encomiendas. El problema consiste en gestionar un catálogo aéreo, asociar reservas a clientes y vuelos, administrar disponibilidad y registrar operaciones comerciales sin perder la información al cerrar la aplicación.

El objetivo general es consolidar una aplicación gráfica funcional basada en Python, PySide6 y la arquitectura Modelo–Vista–Controlador. Los objetivos específicos son gestionar las entidades aéreas, controlar asientos y carga, cotizar y confirmar servicios, registrar pagos y ventas, permitir consultas administrativas y conservar los datos mediante archivos JSON.

## 2. Evolución del proyecto
El Avance 1 estableció el diseño UML, las maquetas y el modelo aéreo inicial. El Avance 2 integró las interfaces gráficas, clientes, reservas, encomiendas, pagos, administración y persistencia. El Avance 3 revisa la consistencia de fechas, capacidad, estados, asociaciones comerciales y presentación de información. Se mantiene el historial de Git sin alterar las contribuciones.

## 3. Diseño e implementación
El Modelo representa destinos, aeronaves, vuelos, clientes, reservas, pagos, ventas y empleados. Las vistas organizan los formularios y las tablas; los controladores coordinan las operaciones; RepositorioJSON serializa y reconstruye las entidades. La ventana comparte un catálogo único, de modo que la reserva se asocia al mismo vuelo que consulta la interfaz.

La abstracción se observa en Reserva y Empleado, que definen contratos comunes. La herencia permite especializar Reserva en ReservaPasaje y ReservaEncomienda, Avion en los tres modelos de aeronave y Empleado en Asistente y Gerente. El encapsulamiento protege los estados, ocupaciones y precios. El polimorfismo permite calcular precios y ocupar capacidad según el tipo de reserva.

**Diagrama de clases:** véase [diagrama_clases.md](diagrama_clases.md), con los diagramas de dominio, operaciones comerciales y arquitectura gráfica.

## 4. Maquetas e interfaces
Véase [maquetas.md](maquetas.md), que contiene las nueve representaciones de las interfaces. Las ocho páginas principales son Inicio, Vuelos, Destinos, Aeronaves, Reservas, Encomiendas, Pagos y Administración. Clientes se administra mediante un diálogo accesible desde reservas y encomiendas. Los registros históricos se conservan en lugar de eliminar reservas canceladas.

## 5. Reglas de negocio
El sistema controla los asientos numéricos según la capacidad de la aeronave. Una reserva pendiente no consume capacidad; la confirmación valida y ocupa el asiento o la carga solicitada. Las encomiendas se cotizan mediante peso por tarifa del destino. La búsqueda sugiere el primer vuelo apto por fecha y hora desde el día indicado, sin crear vuelos automáticamente. Una reprogramación posterior ajusta la entrega activa, sin modificar la fecha histórica de una encomienda cancelada.

Los clientes con más de diez vuelos realizados reciben un descuento del 10 %. El gerente puede autorizar descuentos excepcionales de hasta 100 %. Durante un estado de emergencia, el personal de emergencias puede quedar exento del pago del pasaje. Se aplica el mayor beneficio y se conserva el precio final cuando se confirma la reserva.

Los pagos positivos de servicios confirmados generan ventas; los servicios gratuitos generan ventas exentas. La administración consulta ventas diarias, total vigente y vuelos operativos o en servicio. La anulación comercial conserva el historial y no cancela automáticamente una reserva ni ejecuta una devolución. Los vuelos extraordinarios requieren una autorización del gerente de demostración.

## 6. Persistencia
El archivo local datos/registros.json conserva catálogos, vuelos, clientes, reservas, pagos, ventas, asociaciones y estado administrativo. El guardado utiliza un archivo temporal antes de reemplazar el registro. Al iniciar se reconstruyen los objetos y se verifica la integridad de las asociaciones. Si la carga falla, la aplicación no sobrescribe el archivo. Los datos locales no se publican mediante Git.

## 7. Validación
Se utiliza pytest y pytest-qt para comprobar las reglas del modelo, los controladores y las interfaces. Según la ejecución informada por el equipo, la versión del Avance 2 aprobó 161 pruebas. La rama del Avance 3 incorpora 15 funciones de prueba adicionales. El resultado de la ejecución definitiva debe registrarse con el commit probado y el resultado exacto; no se infiere la aprobación a partir de la cantidad de pruebas escritas.

La guía [validacion_final.md](validacion_final.md) especifica las comprobaciones manuales y las evidencias requeridas. Las maquetas no sustituyen capturas reales. Antes de entregar, incorporar el resultado de pytest y las capturas de la versión definitiva.

## 8. Correspondencia con la rúbrica
| Requisito | Evidencia |
| --- | --- |
| Diagrama de clases | Diagramas del modelo y arquitectura |
| Maquetas de interfaces | Nueve maquetas SVG |
| Clases implementadas | modelo/, controlador/, datos/ |
| GUIs implementadas | vista/ |
| Archivos de texto | RepositorioJSON y registros.json generado localmente |
| Software funcional | main.py; validación final pendiente de confirmar |

## 9. Desarrollo colaborativo
Jonathan: operaciones aéreas, estructura gráfica e integración. Vicente: clientes, pasajes y encomiendas. Benjamin: pagos, ventas, administración y persistencia. El equipo utilizó Git y GitHub para integrar las contribuciones y herramientas de IA generativa como apoyo al código, revisión y documentación. La responsabilidad de verificar y defender el resultado corresponde al equipo.

Repositorio: https://github.com/Yona8741/Proyecto-POO-Aerochinquihue  
Rama de desarrollo final: develop/avance3.

## 10. Conclusiones y límites
La implementación reúne las funcionalidades de gestión aérea, reservas, encomiendas, pagos y administración previstas para el proyecto. La arquitectura separa las responsabilidades y la persistencia conserva las relaciones entre entidades. La validación definitiva debe confirmar la ejecución completa y la demostración gráfica.

La aplicación es un prototipo académico local, sin autenticación real ni integración bancaria. Las capacidades de carga se modelan independientemente de los pasajeros; no constituyen un sistema aeronáutico de cálculo de peso y balance. El RUT se valida por formato, no por dígito verificador. Los vuelos se programan mediante registros individuales y no mediante generación automática de itinerarios.

## Referencias
- Universidad de Los Lagos, enunciado Proyecto RA II — AeroChinquihue.
- Equipo AeroChinquihue, informes de avances 1 y 2.
- Python Software Foundation, documentación de Python 3: https://docs.python.org/3/
- Qt for Python: https://doc.qt.io/qtforpython-6/
- pytest: https://docs.pytest.org/
- Repositorio del proyecto (GitHub).
