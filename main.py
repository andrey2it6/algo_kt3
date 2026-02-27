from transport_graph import TransportGraph
from network_optimizer import NetworkOptimizer


def print_separator(title: str = ""):
    """Печатает разделитель для красивого вывода"""
    if title:
        print(f"\n{'='*80}")
        print(f"{title.center(80)}")
        print(f"{'='*80}\n")
    else:
        print(f"{'='*80}\n")


def create_city_transport_network() -> TransportGraph:
    """
    Создаёт транспортную сеть города с 8 узлами разных типов.
    
    Узлы:
    - Центр. вокзал (ж/д)
    - Пл. Ленина (метро)
    - Автостанция-1 (авт.)
    - Университет (метро)
    - Вокзал-Северный (ж/д)
    - Автостанция-2 (авт.)
    - Парковая (метро)
    - Портовая (авт.)
    
    Returns:
        Граф транспортной сети
    """
    graph = TransportGraph()
    
    # Определяем станции
    stations = [
        "Центр. вокзал",
        "Пл. Ленина",
        "Автостанция-1",
        "Университет",
        "Вокзал-Северный",
        "Автостанция-2",
        "Парковая",
        "Портовая"
    ]
    
    # Добавляем станции
    for station in stations:
        graph.add_station(station)
    
    # Добавляем маршруты согласно матрице смежности
    # Формат: (от, до, расстояние в км)
    routes = [
        ("Центр. вокзал", "Пл. Ленина", 1.2),
        ("Центр. вокзал", "Автостанция-1", 3.5),
        ("Центр. вокзал", "Вокзал-Северный", 4.0),
        
        ("Пл. Ленина", "Автостанция-1", 2.1),
        ("Пл. Ленина", "Университет", 0.8),
        ("Пл. Ленина", "Автостанция-2", 3.0),
        ("Пл. Ленина", "Парковая", 1.5),
        
        ("Автостанция-1", "Автостанция-2", 5.4),
        ("Автостанция-1", "Портовая", 4.2),
        
        ("Университет", "Вокзал-Северный", 2.7),
        ("Университет", "Автостанция-2", 1.9),
        
        ("Вокзал-Северный", "Парковая", 3.3),
        ("Вокзал-Северный", "Портовая", 6.0),
        
        ("Автостанция-2", "Парковая", 2.5),
    ]
    
    for from_station, to_station, distance in routes:
        graph.add_route(from_station, to_station, distance)
    
    return graph


def demonstrate_dijkstra(graph: TransportGraph, start_station: str):
    """
    Демонстрирует работу алгоритма Дейкстры.
    
    Args:
        graph: Граф транспортной сети
        start_station: Начальная станция
    """
    print_separator("АЛГОРИТМ ДЕЙКСТРЫ")
    print(f"Поиск кратчайших путей от станции '{start_station}'")
    print("(для маршрутов с положительными весами)\n")
    
    distances = graph.shortest_path_dijkstra(start_station)
    
    print(f"{'Станция':<25} {'Расстояние (км)':<20}")
    print("-" * 45)
    
    for station, distance in distances.items():
        if distance is None:
            dist_str = "Недостижима"
        elif distance == 0:
            dist_str = "0 (начальная)"
        else:
            dist_str = f"{distance:.1f}"
        print(f"{station:<25} {dist_str:<20}")


def demonstrate_bellman_ford(graph: TransportGraph, start_station: str):
    """
    Демонстрирует работу алгоритма Беллмана-Форда.
    
    Args:
        graph: Граф транспортной сети
        start_station: Начальная станция
    """
    print_separator("АЛГОРИТМ БЕЛЛМАНА-ФОРДА")
    print(f"Поиск кратчайших путей от станции '{start_station}'")
    print("(с проверкой отрицательных циклов)\n")
    
    distances, has_negative_cycle = graph.shortest_path_bellman_ford(start_station)
    
    if has_negative_cycle:
        print("⚠️  ВНИМАНИЕ: Обнаружен отрицательный цикл!")
        print("Это означает, что есть маршрут, который при повторении уменьшает стоимость.\n")
    else:
        print("✓ Отрицательных циклов не обнаружено\n")
    
    print(f"{'Станция':<25} {'Расстояние (км)':<20}")
    print("-" * 45)
    
    for station, distance in distances.items():
        if distance is None:
            dist_str = "Недостижима"
        elif distance == 0:
            dist_str = "0 (начальная)"
        else:
            dist_str = f"{distance:.1f}"
        print(f"{station:<25} {dist_str:<20}")


def demonstrate_floyd_warshall(graph: TransportGraph):
    """
    Демонстрирует работу алгоритма Флойда-Уоршелла.
    
    Args:
        graph: Граф транспортной сети
    """
    print_separator("АЛГОРИТМ ФЛОЙДА-УОРШЕЛЛА")
    print("Матрица кратчайших расстояний между всеми парами станций\n")
    
    distances = graph.all_pairs_shortest_paths_floyd_warshall()
    station_names = graph.get_station_names()
    
    # Печатаем заголовок
    print(f"{'От \\ До':<20}", end="")
    for name in station_names:
        short_name = name[:8]  # Сокращаем для красоты
        print(f"{short_name:>10}", end="")
    print("\n" + "-" * (20 + 10 * len(station_names)))
    
    # Печатаем матрицу
    for i, from_station in enumerate(station_names):
        short_from = from_station[:18]
        print(f"{short_from:<20}", end="")
        for j, to_station in enumerate(station_names):
            dist = distances[i][j]
            if dist is None:
                print(f"{'∞':>10}", end="")
            elif dist == 0:
                print(f"{'—':>10}", end="")
            else:
                print(f"{dist:>10.1f}", end="")
        print()


def demonstrate_kruskal(graph: TransportGraph):
    """
    Демонстрирует работу алгоритма Крускала.
    
    Args:
        graph: Граф транспортной сети
    """
    print_separator("АЛГОРИТМ КРУСКАЛА")
    print("Построение минимального остовного дерева (МОД)")
    print("(минимизация длины путей при обеспечении связности)\n")
    
    optimizer = NetworkOptimizer(graph)
    mst_edges, total_weight = optimizer.minimum_spanning_tree_kruskal()
    
    print(f"{'От станции':<25} {'До станции':<25} {'Расстояние (км)':<20}")
    print("-" * 70)
    
    for from_station, to_station, weight in mst_edges:
        print(f"{from_station:<25} {to_station:<25} {weight:<20.1f}")
    
    print(f"\n{'='*70}")
    print(f"Суммарная длина МОД: {total_weight:.1f} км")
    print(f"Количество рёбер: {len(mst_edges)}")
    print(f"{'='*70}")


def demonstrate_prim(graph: TransportGraph, start_station: str):
    """
    Демонстрирует работу алгоритма Прима.
    
    Args:
        graph: Граф транспортной сети
        start_station: Начальная станция
    """
    print_separator("АЛГОРИТМ ПРИМА")
    print("Построение минимального остовного дерева (МОД)")
    print(f"(начиная от станции '{start_station}')\n")
    
    optimizer = NetworkOptimizer(graph)
    mst_edges, total_weight = optimizer.minimum_spanning_tree_prim(start_station)
    
    print(f"{'От станции':<25} {'До станции':<25} {'Расстояние (км)':<20}")
    print("-" * 70)
    
    for from_station, to_station, weight in mst_edges:
        print(f"{from_station:<25} {to_station:<25} {weight:<20.1f}")
    
    print(f"\n{'='*70}")
    print(f"Суммарная длина МОД: {total_weight:.1f} км")
    print(f"Количество рёбер: {len(mst_edges)}")
    print(f"{'='*70}")


def print_network_info(graph: TransportGraph):
    """
    Выводит информацию о транспортной сети.
    
    Args:
        graph: Граф транспортной сети
    """
    print_separator("ИНФОРМАЦИЯ О ТРАНСПОРТНОЙ СЕТИ")
    
    stations = graph.get_station_names()
    edges = graph.get_edges()
    
    print(f"Количество станций: {len(stations)}")
    print(f"Количество маршрутов: {len(edges)}\n")
    
    print("Станции:")
    for i, station in enumerate(stations, 1):
        print(f"  {i}. {station}")
    
    print(f"\nМаршруты (всего {len(edges)}):")
    for from_station, to_station, weight in edges:
        print(f"  {from_station} ↔ {to_station}: {weight} км")


def main():
    """
    Главная функция программы.
    Демонстрирует работу всех алгоритмов на транспортной сети города.
    """
    print("\n" + "*" * 80)
    print("СИСТЕМА ПЛАНИРОВАНИЯ ГОРОДСКОЙ ТРАНСПОРТНОЙ СЕТИ".center(80))
    print("*" * 80)
    
    # Создаём транспортную сеть
    graph = create_city_transport_network()
    
    # Выводим информацию о сети
    print_network_info(graph)
    
    # Демонстрируем алгоритмы поиска кратчайших путей
    start_station = "Центр. вокзал"
    
    demonstrate_dijkstra(graph, start_station)
    demonstrate_bellman_ford(graph, start_station)
    demonstrate_floyd_warshall(graph)
    
    # Демонстрируем алгоритмы построения МОД
    demonstrate_kruskal(graph)
    demonstrate_prim(graph, start_station)
    
    print("\n" + "*" * 80)
    print("РАБОТА ЗАВЕРШЕНА".center(80))
    print("*" * 80 + "\n")


if __name__ == "__main__":
    main()
