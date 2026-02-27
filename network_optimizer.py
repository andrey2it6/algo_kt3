import heapq
from typing import List, Tuple, Set
from transport_graph import TransportGraph


class UnionFind:
    """
    Структура данных Система непересекающихся множеств (Disjoint Set Union).
    Используется в алгоритме Крускала для проверки циклов.
    """

    def __init__(self, size: int):
        """
        Инициализация структуры.
        
        Args:
            size: Количество элементов
        """
        self.parent = list(range(size))  # Родитель каждого элемента
        self.rank = [0] * size  # Ранг (глубина) дерева

    def find(self, x: int) -> int:
        """
        Находит корень множества, к которому принадлежит элемент.
        Использует сжатие пути для оптимизации.
        
        Args:
            x: Элемент
            
        Returns:
            Корень множества
        """
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # Сжатие пути
        return self.parent[x]

    def union(self, x: int, y: int) -> bool:
        """
        Объединяет два множества.
        Использует объединение по рангу для оптимизации.
        
        Args:
            x: Первый элемент
            y: Второй элемент
            
        Returns:
            True, если множества были разными, False иначе
        """
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return False  # Элементы уже в одном множестве

        # Объединение по рангу
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

        return True


class NetworkOptimizer:
    """
    Класс для оптимизации транспортной сети.
    Реализует алгоритмы построения минимального остовного дерева (МОД):
    - Алгоритм Крускала
    - Алгоритм Прима
    """

    def __init__(self, graph: TransportGraph):
        """
        Инициализация оптимизатора.
        
        Args:
            graph: Граф транспортной сети
        """
        self.graph = graph

    def minimum_spanning_tree_kruskal(self) -> Tuple[List[Tuple[str, str, float]], float]:
        """
        Алгоритм Крускала для построения МОД.
        Сортирует рёбра по весу и добавляет их без циклов.
        Сложность: O(E log E)
        
        Returns:
            Кортеж (список рёбер МОД, суммарный вес)
        """
        # Получаем все рёбра и сортируем по весу
        edges = self.graph.get_edges()
        edges.sort(key=lambda x: x[2])  # Сортировка по весу

        # Инициализация Union-Find
        uf = UnionFind(self.graph.station_count)
        mst_edges = []
        total_weight = 0.0

        # Перебираем рёбра в порядке возрастания веса
        for from_station, to_station, weight in edges:
            from_idx = self.graph.stations[from_station]
            to_idx = self.graph.stations[to_station]

            # Добавляем ребро, если оно не создаёт цикл
            if uf.union(from_idx, to_idx):
                mst_edges.append((from_station, to_station, weight))
                total_weight += weight

                # МОД содержит V-1 рёбер
                if len(mst_edges) == self.graph.station_count - 1:
                    break

        return mst_edges, total_weight

    def minimum_spanning_tree_prim(self, start_station: str = None) -> Tuple[List[Tuple[str, str, float]], float]:
        """
        Алгоритм Прима для построения МОД.
        Постепенно наращивает дерево от начальной вершины.
        Сложность: O((V + E) log V)
        
        Args:
            start_station: Начальная станция (если None, берётся первая)
            
        Returns:
            Кортеж (список рёбер МОД, суммарный вес)
        """
        if self.graph.station_count == 0:
            return [], 0.0

        # Выбираем начальную станцию
        if start_station is None:
            start_idx = 0
        else:
            if start_station not in self.graph.stations:
                return [], 0.0
            start_idx = self.graph.stations[start_station]

        mst_edges = []
        total_weight = 0.0
        visited: Set[int] = set()
        
        # Приоритетная очередь: (вес, откуда, куда)
        priority_queue = []
        
        # Начинаем с начальной вершины
        visited.add(start_idx)
        for neighbor_idx, weight in self.graph.adjacency_list[start_idx]:
            heapq.heappush(priority_queue, (weight, start_idx, neighbor_idx))

        # Построение МОД
        while priority_queue and len(visited) < self.graph.station_count:
            weight, from_idx, to_idx = heapq.heappop(priority_queue)

            # Пропускаем, если вершина уже в дереве
            if to_idx in visited:
                continue

            # Добавляем ребро в МОД
            visited.add(to_idx)
            from_station = self.graph.station_names[from_idx]
            to_station = self.graph.station_names[to_idx]
            mst_edges.append((from_station, to_station, weight))
            total_weight += weight

            # Добавляем все рёбра из новой вершины
            for neighbor_idx, edge_weight in self.graph.adjacency_list[to_idx]:
                if neighbor_idx not in visited:
                    heapq.heappush(priority_queue, (edge_weight, to_idx, neighbor_idx))

        return mst_edges, total_weight
