# Presentación final — AeroChinquihue
Guion propuesto para los tres integrantes. Ajustar la duración al tiempo que indique el profesor. No utilizar resultados no verificados.

## Estructura de diapositivas
| Nº | Tema | Responsable propuesto | Evidencia |
| --- | --- | --- | --- |
| 1 | Portada y contexto | Jonathan | Aeródromo La Paloma; propósito académico |
| 2 | Problema y objetivos | Jonathan | Gestión de operaciones, reservas y registros |
| 3 | Arquitectura MVC | Jonathan | Diagrama de arquitectura |
| 4 | Clases y pilares de POO | Vicente | Diagrama de dominio y herencia de Reserva |
| 5 | Maquetas y flujo de usuario | Vicente | Maquetas de reservas y encomiendas |
| 6 | Pagos, ventas y administración | Benjamin | Diagrama comercial |
| 7 | Persistencia y validación | Benjamin | JSON ficticio y resultado real de pytest |
| 8 | Demostración y conclusiones | Los tres | Aplicación en ejecución |

## Demostración en vivo (40 %)
1. Jonathan abre la aplicación, consulta un destino y muestra un vuelo con capacidad disponible. Registra o reprograma un vuelo de prueba.
2. Vicente registra un cliente ficticio, crea y confirma un pasaje, muestra el asiento ocupado y cotiza una encomienda. Utiliza Buscar disponible, confirma la encomienda y muestra la fecha estimada.
3. Benjamin registra el pago, consulta la venta y el total diario. Muestra el módulo de administración, guarda los registros y reinicia la aplicación para comprobar su recuperación.

La demostración debe utilizar datos ficticios y un archivo de registros respaldado. Ensayar antes con la misma versión y entorno que se utilizarán durante la exposición. Si no hay conexión a Internet, utilizar la copia local.

## Preguntas de defensa
- ¿Qué responsabilidades separa MVC y por qué se comparten los objetos Vuelo?
- ¿Qué diferencia existe entre una reserva pendiente y una confirmada?
- ¿Cómo se evita la duplicación de asientos y el exceso de carga?
- ¿Cómo se aplica el polimorfismo a pasajes y encomiendas?
- ¿Por qué se utiliza Decimal y cuándo se congela el precio?
- ¿Cómo se reconstruyen las relaciones desde JSON?
- ¿Qué ocurre con una venta anulada y por qué no equivale a devolución?
- ¿Qué limitaciones tiene la aplicación académica?

## Ponderación
Introducción, contexto y problema: 10 %. Solución, UML y maquetas: 30 %. Demostración en vivo: 40 %. Oratoria, conocimiento y uso del material: 20 %. Todos los integrantes deben exponer.
