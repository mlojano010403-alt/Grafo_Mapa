
# Heurística para A*
import heapq

def busqueda_a_estrella(inicio, meta_nombre, grafo, valores_heuristicos):
    # f(n) = g(n) + h(n)
    # lista_abierta guarda: (costo_f, costo_g, nombre_nodo_actual, camino)
    # Usamos un heap (cola de prioridad) para obtener siempre el de menor costo_f
    lista_abierta = [(valores_heuristicos[inicio], 0, inicio, [inicio])]
    lista_cerrada = set() # Nodos ya evaluados [cite: 924]

    while lista_abierta:
        # Extraer el nodo con el costo total (f) más bajo
        costo_f, costo_g, nodo_actual, camino = heapq.heappop(lista_abierta)

        # Si el nodo es el objetivo, retornamos el camino y el costo [cite: 940]
        if nodo_actual == meta_nombre:
            return camino, costo_g

        if nodo_actual in lista_cerrada:
            continue

        # Al expandir un nodo, lo movemos a la lista cerrada [cite: 950]
        lista_cerrada.add(nodo_actual)

        # Explorar vecinos (nodos adyacentes) [cite: 950]
        for vecino, costo_arista in grafo.get(nodo_actual, []):
            if vecino in lista_cerrada:
                continue

            # g(n): distancia total del inicio al nodo actual [cite: 895]
            nuevo_costo_g = costo_g + costo_arista
            # h(n): estimación al objetivo [cite: 896]
            costo_h = valores_heuristicos.get(vecino, 99)
            # f(n) = g(n) + h(n) [cite: 897]
            nuevo_costo_f = nuevo_costo_g + costo_h

            heapq.heappush(lista_abierta, (nuevo_costo_f, nuevo_costo_g, vecino, camino + [vecino]))

    return None, float('inf')
#/////////////////////////////////////////////////////////////////////////////////////////////


class Nodo:
    def __init__(self, nombre, heuristica=0):
        self.nombre = nombre
        #self.valor = valor
        self.heuristica = heuristica
        self.hijos = []
        self.padres = []

    def agregar_hijo(self, nodo, costo=1):
        nueva_arista = Arista(self, nodo, costo)
        self.hijos.append(nueva_arista)
        nodo.padres.append(nueva_arista)

    def mostrar(self, prefijo="", es_ultimo=True):
        conector = "└── " if es_ultimo else "├── "
        print(prefijo + conector + self.nombre)

        nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")

        for i1, arista in enumerate(self.hijos):
            es_ultimo_hijo = (i1 == len(self.hijos) - 1)
            # Ya no mostramos el valor, solo seguimos al hijo
            arista.hijo.mostrar(
                nuevo_prefijo,
                es_ultimo_hijo
            )
    def __lt__(self, otro_nodo):
        return self.nombre < otro_nodo.nombre

    def __repr__(self):
        return f"Nodo({self.nombre}, h={self.heuristica})"


# Clase Arista
class Arista:
    def __init__(self, padre:Nodo, hijo:Nodo, costo):
        self.padre = padre
        self.hijo = hijo
        self.costo = costo

    def _repr_(self):
        return f"El nodo {self.padre.nombre} se unio al nodo {self.hijo.nombre}"

