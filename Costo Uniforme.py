import heapq

class CostoUniforme:
    def __init__(self, grafo):
        self.grafo = grafo

    def buscar(self, inicio, meta):
        cola = [(0, inicio, [inicio])]  # (costo, nodo, camino)
        visitados = set()

        while cola:
            costo, actual, camino = heapq.heappop(cola)

            if actual == meta:
                return camino, costo

            if actual not in visitados:
                visitados.add(actual)

                for vecino, peso in self.grafo[actual]:
                    heapq.heappush(cola, (costo + peso, vecino, camino + [vecino]))

        return None, float('inf')