import heapq

class BestFirst:
    def __init__(self, grafo, heuristica):
        self.grafo = grafo
        self.h = heuristica

    def buscar(self, inicio, meta):
        cola = [(self.h[inicio], inicio, [inicio])]
        visitados = set()

        while cola:
            _, actual, camino = heapq.heappop(cola)

            if actual == meta:
                return camino

            if actual not in visitados:
                visitados.add(actual)

                for vecino, _ in self.grafo[actual]:
                    heapq.heappush(cola, (self.h[vecino], vecino, camino + [vecino]))

        return None