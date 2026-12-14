# Validación final de AeroChinquihue
Guía para verificar la versión del Avance 3. Los resultados se deben registrar después de ejecutar cada comprobación; esta guía no certifica que las pruebas hayan aprobado.

## Preparación
- Utilizar Python 3.12 y la rama `develop/avance3`.
- Comprobar `git status --short` y `git log -1 --oneline`.
- Instalar dependencias con `python -m pip install -r requirements.txt`.
- Ejecutar `python -m pytest -q`. Registrar el resultado exacto.
- Si existe `datos/registros.json`, crear una copia fuera del repositorio antes de realizar pruebas manuales. Utilizar únicamente datos ficticios.
- Iniciar con `python main.py`.

## Comprobaciones manuales
| Caso | Acción | Resultado esperado |
| --- | --- | --- |
| 1. Inicio | Abrir las ocho páginas. | No aparecen errores y la navegación funciona. |
| 2. CRUD | Registrar, modificar y eliminar un destino y aeronave sin referencias. | Cambios visibles en las tablas. |
| 3. Vuelo | Registrar un vuelo futuro y reprogramarlo. | Se actualizan fecha, hora y estado. |
| 4. Cliente | Crear un cliente ficticio. | Se encuentra disponible en reservas y encomiendas. |
| 5. Pasaje | Crear y confirmar un pasaje. | Se ocupa exactamente un asiento. |
| 6. Conflicto | Intentar confirmar otro pasaje para el mismo asiento. | Se rechaza la confirmación. |
| 7. Encomienda | Elegir destino mediante un vuelo, indicar peso y buscar disponible. | Se sugiere el vuelo apto más próximo por fecha y hora. |
| 8. Carga | Confirmar una encomienda e intentar superar la capacidad restante con otra. | Se descuenta el peso confirmado y se rechaza el exceso. |
| 9. Reprogramación | Mover un vuelo con una encomienda activa a una fecha posterior a su entrega estimada. | La entrega se ajusta a la nueva fecha; una encomienda cancelada conserva su historial. |
| 10. Descuento | Autorizar un descuento a una reserva pendiente y confirmarla. | Se aplica el descuento y el precio queda congelado. |
| 11. Pago | Enviar una reserva confirmada a Pagos y registrar el pago. | Aparece una venta por el importe correcto; no se permite duplicarla. |
| 12. Emergencia | Activar emergencia y confirmar el pasaje de un cliente identificado como personal de emergencias. | Precio cero y registro de venta exenta sin pago. |
| 13. Administración | Consultar ventas del día, total vigente, vuelos operativos y en servicio. | Cada tabla muestra sus datos y encabezados correspondientes. |
| 14. Anulación | Anular una venta con un motivo. | Se excluye del total vigente; se conserva la reserva y el historial comercial. |
| 15. Vuelo finalizado | Cambiar un vuelo a EN_SERVICIO y FINALIZADO. | Se impide cancelar reservas confirmadas después del inicio; se contabiliza el vuelo completado. |
| 16. Persistencia | Guardar, cerrar y volver a abrir. | Se restauran registros, asociaciones, fechas, estados y capacidad ocupada. |

## Evidencias para el informe y presentación
Capturas de inicio, vuelos, destinos, aeronaves, clientes, reservas, encomiendas, pagos, administración, registro JSON ficticio y resultado de pytest. Anotar el commit exacto probado y cualquier incidencia.

## Límites
Aplicación académica local: no realiza pagos bancarios, devoluciones automáticas ni autenticación real. La capacidad de carga corresponde al modelo simplificado del enunciado. La búsqueda de vuelos para encomiendas considera los registros programados o reprogramados desde el día indicado y no crea vuelos automáticamente.
