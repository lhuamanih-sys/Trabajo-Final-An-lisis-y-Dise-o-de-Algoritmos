"""Busca y ordena productos de un catálogo CSV."""

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from unicodedata import normalize


@dataclass(frozen=True)
class Producto:
    codigo: str
    nombre: str
    categoria: str
    precio: Decimal
    cantidad: int


def clave_texto(texto):
    """Ignora mayúsculas, tildes y espacios en los extremos."""
    return normalize('NFC', texto.strip().casefold()).translate(TILDES)


def clave_codigo(codigo):
    return codigo.strip().casefold()


def merge_sort(elementos, clave):
    """Devuelve una lista ordenada, estable y sin modificar la original."""
    if len(elementos) <= 1:
        return list(elementos)

    mitad = len(elementos) // 2
    izquierda = merge_sort(elementos[:mitad], clave)
    derecha = merge_sort(elementos[mitad:], clave)
    return mezclar(izquierda, derecha, clave)


def mezclar(izquierda, derecha, clave):
    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        if clave(izquierda[i]) <= clave(derecha[j]):
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def busqueda_binaria(ordenados, objetivo, clave):
    """Encuentra todas las coincidencias de una clave en una lista ordenada."""
    inicio, fin = 0, len(ordenados)
    while inicio < fin:
        medio = (inicio + fin) // 2
        if clave(ordenados[medio]) < objetivo:
            inicio = medio + 1
        else:
            fin = medio

    primero = inicio
    while inicio < len(ordenados) and clave(ordenados[inicio]) == objetivo:
        inicio += 1
    return ordenados[primero:inicio]


CLAVES = {
    'codigo': lambda producto: clave_codigo(producto.codigo),
    'nombre': lambda producto: clave_texto(producto.nombre),
    'precio': lambda producto: producto.precio,
}
NORMALIZAR_BUSQUEDA = {'codigo': clave_codigo, 'nombre': clave_texto}
TILDES = str.maketrans('áéíóú', 'aeiou')
COLUMNAS = {'codigo', 'nombre', 'categoria', 'precio', 'cantidad'}
CATALOGO_PREDETERMINADO = Path(__file__).resolve().parent / 'datos' / 'productos.csv'


def cargar_productos(ruta):
    productos = []
    codigos = set()
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        filas = csv.DictReader(archivo)
        cabecera = filas.fieldnames or []
        if set(cabecera) != COLUMNAS or len(cabecera) != len(COLUMNAS):
            columnas = 'codigo, nombre, categoria, precio y cantidad'
            raise ValueError(f'El CSV debe contener las columnas {columnas}.')
        for fila in filas:
            try:
                if None in fila or any(not valor or not valor.strip() for valor in fila.values()):
                    raise ValueError('Hay campos vacíos o columnas adicionales.')
                codigo = fila['codigo'].strip()
                normalizado = clave_codigo(codigo)
                if normalizado in codigos:
                    raise ValueError(f'Código duplicado: {codigo}.')
                precio = Decimal(fila['precio'].strip())
                cantidad = int(fila['cantidad'])
                if not precio.is_finite() or precio < 0 or cantidad < 0:
                    raise ValueError('El precio y la cantidad deben ser no negativos y finitos.')
                producto = Producto(
                    codigo, fila['nombre'].strip(), fila['categoria'].strip(), precio, cantidad,
                )
                productos.append(producto)
                codigos.add(normalizado)
            except InvalidOperation as error:
                raise ValueError(f'Línea {filas.line_num}: precio inválido.') from error
            except ValueError as error:
                raise ValueError(f'Línea {filas.line_num}: {error}') from error
    return productos


class Catalogo:
    def __init__(self, productos):
        self._productos = list(productos)
        self._ordenados = {}

    def _ordenar(self, criterio):
        if criterio not in self._ordenados:
            self._ordenados[criterio] = merge_sort(self._productos, CLAVES[criterio])
        return self._ordenados[criterio]

    def listar(self, criterio):
        return self._ordenar(criterio).copy()

    def buscar(self, criterio, consulta):
        objetivo = NORMALIZAR_BUSQUEDA[criterio](consulta)
        if not objetivo:
            raise ValueError('La consulta debe contener un nombre o un código.')
        return busqueda_binaria(self._ordenar(criterio), objetivo, CLAVES[criterio])


def mostrar_productos(productos):
    for producto in productos:
        print(f'{producto.codigo} | {producto.nombre} | {producto.categoria} | '
              f'{producto.precio:f} | {producto.cantidad}')


def main():
    parser = argparse.ArgumentParser(description='BuscaPro: búsqueda y ordenamiento de productos.')
    parser.add_argument('--catalogo', type=Path, default=CATALOGO_PREDETERMINADO,
                        help='ruta a un catálogo CSV, si se quiere usar uno diferente')
    acciones = parser.add_subparsers(dest='accion', required=True)
    buscar = acciones.add_parser('buscar', help='busca coincidencias exactas')
    buscar.add_argument('criterio', choices=NORMALIZAR_BUSQUEDA)
    buscar.add_argument('consulta')
    ordenar = acciones.add_parser('ordenar', help='muestra el catálogo en orden ascendente')
    ordenar.add_argument('criterio', choices=CLAVES)
    args = parser.parse_args()

    try:
        catalogo = Catalogo(cargar_productos(args.catalogo))
        if args.accion == 'buscar':
            productos = catalogo.buscar(args.criterio, args.consulta)
            print(f'Búsqueda por {args.criterio}: {args.consulta}')
            print(f'Coincidencias: {len(productos)}')
            if not productos:
                print('No se encontraron productos.')
        else:
            productos = catalogo.listar(args.criterio)
            print(f'Orden ascendente por {args.criterio} | Productos: {len(productos)}')
        if productos:
            print('Código | Nombre | Categoría | Precio | Cantidad')
            mostrar_productos(productos)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f'Error: {error}\n')


if __name__ == '__main__':
    main()
