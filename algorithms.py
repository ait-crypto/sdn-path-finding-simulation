import networkx as nx
from typing import Any, List


class PathfindingAlgorithms:
    """Encapsulates pathfinding algorithms."""

    @staticmethod
    def dijkstra_fractional(graph: nx.Graph, src: Any, dst: Any) -> List[Any]:
        # ensure fr_usage exists
        for u, v in graph.edges():
            if 'fr_usage' not in graph[u][v]:
                graph[u][v]['fr_usage'] = 0

        fr_values = [graph[u][v]['fr_usage'] for u, v in graph.edges()]
        fr_min, fr_max = min(fr_values), max(fr_values)
        empty_usage = (fr_max == fr_min)

        for u, v in graph.edges():
            if empty_usage:
                scaled_usage = 0
            elif fr_max > 10:
                scaled_usage = round(1 + (graph[u][v]['fr_usage'] - fr_min) * (9 / (fr_max - fr_min)))
            else:
                scaled_usage = graph[u][v]['fr_usage']

            divisor = (1.5 * graph[u][v]['kav'] + scaled_usage)
            divisor = max(divisor, 1)
            graph[u][v]['weight'] = 1 / divisor

        path = nx.dijkstra_path(graph, src, dst)
        for u, v in graph.edges():
            graph[u][v]['weight_frac'] = graph[u][v]['weight']
        return path

    @staticmethod
    def dijkstra_linear(graph: nx.Graph, src: Any, dst: Any) -> List[Any]:
        # ensure li_usage exists
        for u, v in graph.edges():
            if 'li_usage' not in graph[u][v]:
                graph[u][v]['li_usage'] = 0

        li_values = [graph[u][v]['li_usage'] for u, v in graph.edges()]
        li_min, li_max = min(li_values), max(li_values)
        empty_usage = (li_max == li_min)

        for u, v in graph.edges():
            if empty_usage:
                scaled_usage = 0
            elif li_max > 10:
                scaled_usage = round(10 - (graph[u][v]['li_usage'] - li_min) * (9 / (li_max - li_min)))
            else:
                scaled_usage = graph[u][v]['li_usage']

            weight = 1.33 * (11 - graph[u][v]['kav']) - scaled_usage
            if weight < 0:
                weight = 11
            graph[u][v]['weight'] = weight

        path = nx.dijkstra_path(graph, src, dst)
        for u, v in graph.edges():
            graph[u][v]['weight_lin'] = graph[u][v]['weight']
        return path

    @staticmethod
    def max_min_algorithm(graph: nx.Graph, src: Any, dst: Any) -> List[Any]:
        # ensure mm_usage exists
        for u, v in graph.edges():
            if 'mm_usage' not in graph[u][v]:
                graph[u][v]['mm_usage'] = 0

        all_paths = list(nx.all_simple_paths(graph, src, dst))
        if not all_paths:
            return []

        def edge_score(u, v, hops: int) -> float:
            kav = graph[u][v]['kav']
            mmu = graph[u][v]['mm_usage']
            return 3 * kav - 2 * mmu - 1 * hops

        ranked = []
        for path in all_paths:
            hops = len(path) - 1
            scores = [edge_score(path[i], path[i + 1], hops) for i in range(hops)]
            scores_sorted = sorted(scores)  # worst first
            ranked.append((scores_sorted, path))

        ranked.sort(key=lambda x: x[0], reverse=True)
        return ranked[0][1]
