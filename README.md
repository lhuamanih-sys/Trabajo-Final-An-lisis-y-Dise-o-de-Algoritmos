# BuscaPro

Avance 2 del proyecto. BuscaPro carga un catálogo CSV y permite buscar coincidencias exactas por código o nombre y ordenar productos por código, nombre o precio. Usa búsqueda binaria y Merge Sort, implementados en Python sin dependencias externas.

## Ejecución

Requiere Python 3.10 o posterior. Desde la raíz del proyecto, ejecuta:

```bash
python buscapro.py buscar codigo p-104
python buscapro.py buscar nombre "lapiz hb"
python buscapro.py buscar codigo P-999
python buscapro.py ordenar precio
python -m unittest -v
```

El catálogo de ejemplo está en `datos/productos.csv`. Para cargar otro CSV con las columnas `codigo,nombre,categoria,precio,cantidad`, usa `python buscapro.py --catalogo ruta.csv buscar codigo P-104`. Los códigos son únicos y se comparan sin distinguir mayúsculas. Los nombres se comparan sin distinguir mayúsculas ni tildes. Los espacios en los extremos se ignoran. Los precios se leen como decimales y las cantidades como enteros.

## Algoritmos

- **Merge Sort.** Divide la lista, ordena ambas mitades recursivamente y las combina. Es estable y cuesta O(n log n) en tiempo y O(n) en espacio auxiliar, suponiendo costo constante por comparación.
- **Búsqueda binaria.** Con el catálogo ordenado por el mismo criterio de la consulta, encuentra la primera posición que podría coincidir y recorre las coincidencias contiguas. Cuesta O(log n + k), donde k es el número de coincidencias. El catálogo conserva el orden por criterio durante su vida. Cada invocación independiente de la consola vuelve a cargar el CSV y paga el costo de ordenar el criterio utilizado.

Quedan pendientes el registro y la edición de productos, la persistencia de los cambios, los filtros por categoría y precio y la interfaz de usuario.
