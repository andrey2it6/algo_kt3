import heapq
from typing import Dict, List, Tuple, Optional


class TransportGraph:
    """
    Класс для представления транспортной сети города.
    Реализует алгоритмы поиска кратчайших путей:
    - Дейкстра (для положительных весов)
    - Беллман-Форд (с проверкой отрицательных циклов)
    - Флойд-Уоршелл (для всех пар вершин)
    """

    def __init__(self):
        """Инициализация графа транспортной сети"""
        self.stations: Dict[str, int] = {}  # Словарь: название станции -> индекс
        self.station_names: List[str] = []  # Список названий станций по индексам
        self.adjacency_list: Dict[int, List[Tuple[int, float]]] = {}  # Список смежности
        self.edges: List[Tuple[int, int, float]] = []  # Список всех рёбер
        self.station_count = 0

    def add_station(self, name: str) -> None:
        """
        Добавляет станцию в граф.
        
        Args:
            name: Название станции
        """
        if name not in self.stations:
            self.stations[name] = self.station_count
            self.station_names.append(name)
            self.adjacency_list[self.station_count] = []
            self.station_count += 1

    def add_route(self, from_station: str, to_station: str, weight: float) -> None:
        """
        Добавляет маршрут (ребро) между двумя станциями.
        Граф неориентированный, поэтому добавляем ребро в обе стороны.
        
        Args:
            from_station: Начальная станция
            to_station: Конечная станция
            weight: Вес ребра (расстояние в км)
        """
        # Добавляем станции, если их нет
        self.add_station(from_station)
        self.add_station(to_station)

        from_idx = self.stations[from_station]
        to_idx = self.stations[to_station]

        # Добавляем рёбра в обе стороны (неориентированный граф)
        self.adjacency_list[from_idx].append((to_idx, weight))
        self.adjacency_list[to_idx].append((from_idx, weight))
        
        # Сохраняем рёбра для алгоритмов
        self.edges.append((from_idx, to_idx, weight))
        self.edges.append((to_idx, from_idx, weight))

    def shortest_path_dijkstra(self, start: str) -> Dict[str, float]:
        """
        Алгоритм Дейкстры для поиска кратчайших путей от начальной станции.
        Работает только с положительными весами.
        Сложность: O((V + E) log V)
        
        Args:
            start: Начальная станция
            
        Returns:
            Словарь {станция: минимальное расстояние}
        """
        if start not in self.stations:
            return {}

        start_idx = self.stations[start]
        distances = [float('inf')] * self.station_count
        distances[start_idx] = 0
        
        # Приоритетная очередь: (расстояние, индекс вершины)
        priority_queue = [(0, start_idx)]
        visited = set()

        while priority_queue:
            current_dist, current_idx = heapq.heappop(priority_queue)

            if current_idx in visited:
                continue
            
            visited.add(current_idx)

            # Релаксация рёбер
            for neighbor_idx, weight in self.adjacency_list[current_idx]:
                if neighbor_idx not in visited:
                    new_dist = current_dist + weight
                    if new_dist < distances[neighbor_idx]:
                        distances[neighbor_idx] = new_dist
                        heapq.heappush(priority_queue, (new_dist, neighbor_idx))

        # Преобразуем результат в словарь с названиями станций
        result = {}
        for i, dist in enumerate(distances):
            result[self.station_names[i]] = dist if dist != float('inf') else None
        
        return result

    def shortest_path_bellman_ford(self, start: str) -> Tuple[Optional[Dict[str, float]], bool]:
        """
        Алгоритм Беллмана-Форда для поиска кратчайших путей.
        Работает с отрицательными весами и обнаруживает отрицательные циклы.
        Сложность: O(V * E)
        
        Args:
            start: Начальная станция
            
        Returns:
            Кортеж (словарь расстояний, флаг наличия отрицательного цикла)
        """
        if start not in self.stations:
            return None, False

        start_idx = self.stations[start]
        distances = [float('inf')] * self.station_count
        distances[start_idx] = 0

        # Релаксация всех рёбер (V-1) раз
        for _ in range(self.station_count - 1):
            for from_idx, to_idx, weight in self.edges:
                if distances[from_idx] != float('inf'):
                    if distances[from_idx] + weight < distances[to_idx]:
                        distances[to_idx] = distances[from_idx] + weight

        # Проверка на отрицательные циклы
        has_negative_cycle = False
        for from_idx, to_idx, weight in self.edges:
            if distances[from_idx] != float('inf'):
                if distances[from_idx] + weight < distances[to_idx]:
                    has_negative_cycle = True
                    break

        # Преобразуем результат в словарь с названиями станций
        result = {}
        for i, dist in enumerate(distances):
            result[self.station_names[i]] = dist if dist != float('inf') else None
        
        return result, has_negative_cycle

    def all_pairs_shortest_paths_floyd_warshall(self) -> List[List[Optional[float]]]:
        """
        Алгоритм Флойда-Уоршелла для поиска кратчайших путей между всеми парами вершин.
        Сложность: O(V^3)
        
        Returns:
            Матрица расстояний между всеми парами станций
        """
        n = self.station_count
        
        # Инициализация матрицы расстояний
        dist = [[float('inf')] * n for _ in range(n)]
        
        # Расстояние от вершины до самой себя = 0
        for i in range(n):
            dist[i][i] = 0
        
        # Заполняем начальные расстояния из списка смежности
        for from_idx in range(n):
            for to_idx, weight in self.adjacency_list[from_idx]:
                dist[from_idx][to_idx] = min(dist[from_idx][to_idx], weight)
        
        # Основной алгоритм Флойда-Уоршелла
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] != float('inf') and dist[k][j] != float('inf'):
                        dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
        
        # Преобразуем inf в None для удобства
        result = []
        for i in range(n):
            row = []
            for j in range(n):
                row.append(dist[i][j] if dist[i][j] != float('inf') else None)
            result.append(row)
        
        return result

    def get_station_names(self) -> List[str]:
        """Возвращает список всех станций"""
        return self.station_names.copy()

    def get_edges(self) -> List[Tuple[str, str, float]]:
        """Возвращает список всех рёбер с названиями станций"""
        result = []
        seen = set()
        for from_idx, to_idx, weight in self.edges:
            # Избегаем дублирования (т.к. граф неориентированный)
            edge = tuple(sorted([from_idx, to_idx]))
            if edge not in seen:
                seen.add(edge)
                result.append((
                    self.station_names[from_idx],
                    self.station_names[to_idx],
                    weight
                ))
        return result
