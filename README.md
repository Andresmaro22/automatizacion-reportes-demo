# Automatización de reportes comerciales

Demo de portafolio escrita desde cero, inspirada en un prototipo de práctica profesional. El ejemplo usa **código independiente y transacciones ficticias**. No contiene datos, código ni reportes de una empresa y no representa un despliegue en producción.

## Qué resuelve

- Valida fechas e importes y normaliza el canal de venta.
- Distingue duplicados exactos de registros contradictorios.
- Resume ventas, transacciones y clientes únicos por día, semana ISO, mes y canal.
- Devuelve totales sin exponer identificadores de clientes ni transacciones.

## Ejecución

Python 3.10 o posterior, sin dependencias adicionales:

```bash
python reportes.py --demo
python -m unittest -v
```

Para probar con otro CSV ficticio: `python reportes.py --entrada datos.csv`. Columnas requeridas: `id,fecha,cliente,canal,importe`. Usa fechas AAAA-MM-DD e importes positivos con hasta dos decimales.

**Resultado esperado:** 4 filas válidas, 1 duplicada y 1 rechazada. El canal web suma 130.00 en enero en 2 transacciones.
