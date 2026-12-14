
# Proyecto-POO-Aerochinquihue
Sistema de gestión de operaciones aéreas AeroChinquihue, desarrollado para la asignatura de Programación Orientada a Objetos de Ingeniería Civil en Informática de la Universidad de Los Lagos.

## Integrantes
- Jonathan Paredes
- Vicente Aguero
- Benjamin Gonzalez

## Tecnologías utilizadas
- Python 3.12
- PySide6
- Pytest
- Pytest-Qt
- Qt Style Sheets (QSS)
- Git y GitHub

## Arquitectura del sistema
El proyecto utiliza la arquitectura Modelo-Vista-Controlador (MVC).

- Modelo: entidades, atributos, validaciones y lógica de negocio.
- Vista: interfaces gráficas e interacción con el usuario.
- Controlador: comunicación entre el modelo y la vista.
- Datos: inicialización de los datos del sistema.
- Tests: pruebas automatizadas del funcionamiento.

## Programación Orientada a Objetos
El sistema aplica los siguientes principios:

- Abstracción
- Encapsulamiento
- Herencia
- Polimorfismo
- Composición y asociación entre objetos

## Estructura del proyecto
    Proyecto-POO-Aerochinquihue/
    ├── controlador/
    ├── datos/
    ├── modelo/
    ├── tests/
    ├── vista/
    ├── .gitignore
    ├── main.py
    ├── README.md
    └── requirements.txt

## Instalación
Se recomienda utilizar Python 3.12.

Instalar las dependencias desde la raíz del proyecto:

    python -m pip install -r requirements.txt

## Ejecución
Para iniciar la aplicación gráfica:

    python main.py

## Avance 1
- Implementación del modelo aéreo.
- Creación de destinos, aeronaves y vuelos.
- Integración de la arquitectura MVC.
- Consulta de vuelos y destinos por consola.
- Pruebas de integración.

## Avance 2

### Operaciones aéreas
- Registro, consulta, reprogramación y eliminación de vuelos.
- Registro, consulta, actualización y eliminación de destinos.
- Registro, consulta, actualización y eliminación de aeronaves.
- Validación de identificadores duplicados.
- Validación de dependencias entre entidades.
- Gestión de estados de vuelos.

### Interfaz gráfica
- Ventana principal desarrollada con PySide6.
- Menú lateral y sistema de navegación.
- Panel principal con resumen de operaciones.
- Tablas de vuelos, destinos y aeronaves.
- Formularios de registro y actualización.
- Confirmaciones de eliminación.
- Mensajes de información y advertencia.
- Estilos gráficos centralizados en estilos.qss.

### Búsqueda y filtrado
- Filtro de vuelos por fecha.
- Búsqueda de vuelos por código o destino.
- Búsqueda de destinos por nombre o aeródromo.
- Búsqueda de aeronaves por matrícula o modelo.
- Normalización de tildes, mayúsculas y espacios.
- Contadores dinámicos de resultados.

### Clientes, reservas y encomiendas
- Gestión de clientes y asociación de reservas con vuelos.
- Confirmación y cancelación de pasajes y encomiendas.
- Control de asientos numéricos y capacidad de carga, con liberación al cancelar.
- Catálogo aéreo compartido por ambos controladores.
- Protección de vuelos y clientes con historial de reservas.
- Las reservas pendientes no consumen capacidad; la capacidad se valida al confirmar.

## Pruebas automatizadas
El módulo aéreo cuenta con 52 pruebas originales, complementadas por pruebas del módulo de reservas y pruebas de integración gráfica.

Las pruebas verifican las operaciones CRUD, validaciones, navegación, búsquedas, filtros y formularios.

Para ejecutar todas las pruebas:

    python -m pytest -q

Para ejecutar las pruebas gráficas:

    python -m pytest tests/test_gui.py -q

## Organización del desarrollo
- main: rama principal.
- develop/avance2: rama de integración.
- feature/avance2-vuelos-gui: desarrollo de operaciones aéreas e interfaz gráfica.

## Estado del proyecto
Integración de operaciones aéreas, clientes, reservas, encomiendas, pagos y administración.

### Pagos y administración
- Registro de pagos de reservas confirmadas, ventas normales y exentas, y consulta diaria.
- Autorización de descuentos excepcionales antes de confirmar y estado de emergencia.
- Registro de vuelos extraordinarios y consulta de disponibilidad.
- Anulación administrativa de ventas con historial; no se ejecutan devoluciones monetarias.
- El gerente de demostración no constituye un mecanismo de autenticación.

### Persistencia
- Los datos se guardan en `datos/registros.json` al pulsar Guardar datos y al cerrar la aplicación.
- Se restauran destinos, aeronaves, vuelos, clientes, reservas, ocupación, precios históricos, pagos, ventas y registros administrativos.
- El archivo se excluye de Git para no publicar información de clientes.
- No eliminar el archivo para resolver errores sin crear antes una copia de respaldo.

### Verificación pendiente
- Ejecutar la suite completa y probar el flujo gráfico de principio a fin antes de fusionar.
- Actualizar diagrama de clases, maquetas e informe para el Avance 3.

## Avance 3: revisión de consistencia
- Al reprogramar un vuelo, la entrega estimada de las encomiendas activas no puede quedar antes de la nueva fecha del vuelo. Las fechas posteriores y las reservas canceladas se conservan.
- No se permite cancelar una reserva confirmada una vez iniciado o finalizado el vuelo.
- Contraste de formularios y diferenciación visual de acciones de registro y anulación.
- La anulación comercial no cancela una reserva ni representa una devolución monetaria.
- La suite del Avance 2 (161 pruebas) fue aprobada según la ejecución local informada por el equipo. Los nuevos casos de regresión deben ejecutarse antes de la entrega final.
- Búsqueda del primer vuelo disponible para una encomienda según destino, fecha y peso. Se consideran vuelos programados o reprogramados desde la fecha indicada, ordenados por fecha y hora. La interfaz permite conservar la selección manual y muestra la fecha estimada de entrega en la tabla. La sugerencia no reserva capacidad; la confirmación vuelve a validarla.
- Las vistas muestran los datos del registro seleccionado, el precio de la reserva y los asientos libres. Los filtros de reservas incluyen el nombre del cliente. Encomiendas valida el tipo de reserva antes de confirmar, cancelar o enviar a pago. Se rechazan descuentos no finitos.
- Administración diferencia vuelos operativos y vuelos en servicio, muestra la disponibilidad con encabezados específicos y presenta el total vigente de ventas. La anulación se deshabilita en consultas de vuelos.
- Guía de comprobación manual para la entrega: [docs/validacion_final.md](docs/validacion_final.md).
- Validación de asociaciones y referencias durante la restauración de datos: pagos, ventas, anulaciones, descuentos y vuelos cancelados. Un archivo inconsistente no se sobrescribe al iniciar.

## Entrega final
- [Diagrama de clases y arquitectura](docs/diagrama_clases.md)
- [Maquetas de interfaces](docs/maquetas.md)
- [Borrador de informe final](docs/informe_avance3.md)
- [Guion de exposición y demostración](docs/presentacion_final.md)
- [Comprobación manual](docs/validacion_final.md)

La rama de trabajo es `develop/avance3`. La entrega anterior se conserva en `feature/integracion-final-avance2`. La suite contiene 176 funciones de prueba según el recuento de la versión anterior y los 15 casos nuevos. La ejecución local y las capturas reales de la versión final siguen pendientes de confirmación.
