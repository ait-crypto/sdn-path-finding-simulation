import os
import random
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import matplotlib.pyplot as plt

SAVE_DIR = "saved_graphs"


class GraphManager:
    """Graph creation, persistence and visualization utilities."""

    @staticmethod
    def ensure_save_dir() -> None:
        if not os.path.exists(SAVE_DIR):
            os.makedirs(SAVE_DIR)

    @staticmethod
    def save_graph(G: nx.Graph, filename: str) -> None:
        GraphManager.ensure_save_dir()
        path = os.path.join(SAVE_DIR, filename)
        nx.write_graphml(G, path)
        print(f"Graph saved as '{filename}' in '{SAVE_DIR}'.")

    @staticmethod
    def load_graph(filename: str) -> Optional[nx.Graph]:
        path = os.path.join(SAVE_DIR, filename)
        if os.path.exists(path):
            return nx.read_graphml(path)
        else:
            print(f"File '{filename}' not found.")
            return None

    @staticmethod
    def list_saved_graphs() -> List[str]:
        GraphManager.ensure_save_dir()
        return [f for f in os.listdir(SAVE_DIR) if f.endswith(".graphml")]

    @staticmethod
    def generate_connected_graph(N: int, k: int, p: float, kav_range: Tuple[int, int]) -> nx.Graph:
        while True:
            G = nx.connected_watts_strogatz_graph(N, k, p)
            for u, v in G.edges():
                G[u][v]['kav'] = random.randint(*kav_range)
                G[u][v]['li_usage'] = 0
                G[u][v]['fr_usage'] = 0
                G[u][v]['mm_usage'] = 0
            mapping = {i: str(i) for i in G.nodes()}
            G = nx.relabel_nodes(G, mapping)
            return G

    @staticmethod
    def generate_mesh_graph(N: int, k: int = 2, p: float = 0.6, kav_range: Tuple[int, int] = (1, 10)) -> nx.Graph:
        G = GraphManager.generate_connected_graph(N, k, p, kav_range)
        low_degree_nodes = [n for n in G.nodes() if G.degree[n] == 2]
        for node in low_degree_nodes:
            neighbors = list(G.neighbors(node))
            if len(neighbors) == 2 and not G.has_edge(neighbors[0], neighbors[1]):
                G.add_edge(neighbors[0], neighbors[1],
                           kav=random.randint(*kav_range),
                           li_usage=0, fr_usage=0, mm_usage=0)
        return G

    @staticmethod
    def get_all_paths(G: nx.Graph, A: Any, B: Any) -> List[List[Any]]:
        return list(nx.all_simple_paths(G, source=A, target=B))

    @staticmethod
    def path_score(kav: float, usage: float, hops: int, c1: float = 3, c2: float = 2, c3: float = 1) -> float:
        return c1 * kav - c2 * usage - c3 * hops

    @staticmethod
    def evaluate_paths(G: nx.Graph, paths: List[List[Any]]) -> List[Tuple[float, float, float, int, List[Any]]]:
        ranking = []
        for path in paths:
            bottleneck_kav = float('inf')
            total_usage = 0
            total_hops = len(path) - 1
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                edge_kav = G[u][v]['kav']
                edge_usage = G[u][v].get('li_usage', 0)
                bottleneck_kav = min(bottleneck_kav, edge_kav)
                total_usage += edge_usage
            score = GraphManager.path_score(bottleneck_kav, total_usage, total_hops)
            ranking.append((score, bottleneck_kav, total_usage, total_hops, path))
        ranking.sort(key=lambda x: -x[0])
        return ranking

    @staticmethod
    def update_graph_usage(G: nx.Graph, path1: List[Any], code1: str,
                           path2: List[Any], code2: str) -> None:
        def inc_edge_usage(path: List[Any], code: str) -> None:
            if not path:
                return
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                if code == 'li':
                    G[u][v]['li_usage'] = G[u][v].get('li_usage', 0) + 1
                elif code == 'fr':
                    G[u][v]['fr_usage'] = G[u][v].get('fr_usage', 0) + 1
                elif code == 'mm':
                    G[u][v]['mm_usage'] = G[u][v].get('mm_usage', 0) + 1

        inc_edge_usage(path1, code1)
        inc_edge_usage(path2, code2)

    @staticmethod
    def _generate_dynamic_edge_legend(G: nx.Graph, algo1_name: Optional[str], algo2_name: Optional[str]):
        edge_info = {}
        edge_info2 = {}
        include_lin = 'Dijkstra (Linear)' in {algo1_name, algo2_name}
        include_frac = 'Dijkstra (Fractional)' in {algo1_name, algo2_name}
        include_mm = 'Max–Min Algorithm' in {algo1_name, algo2_name}

        for i, (u, v) in enumerate(G.edges()):
            details = [f"KAV = {G[u][v].get('kav', '?')}"]
            if include_lin:
                details.append(f"li_usage = {G[u][v].get('li_usage', 0)}")
            if include_frac:
                details.append(f"fr_usage = {G[u][v].get('fr_usage', 0)}")
            if include_mm:
                details.append(f"mm_usage = {G[u][v].get('mm_usage', 0)}")
            if include_lin and 'weight_lin' in G[u][v]:
                details.append(f"w_lin = {round(G[u][v]['weight_lin'], 2)}")
            if include_frac and 'weight_frac' in G[u][v]:
                details.append(f"w_frac = {round(G[u][v]['weight_frac'], 2)}")

            label_text = "\n".join(details)
            if i % 2 == 0:
                edge_info[(u, v)] = label_text
            else:
                edge_info2[(u, v)] = label_text

        return edge_info, edge_info2

    @staticmethod
    def draw_graph(G: nx.Graph, path1: Optional[List[Any]] = None, path2: Optional[List[Any]] = None,
                   algo1_name: Optional[str] = None, algo2_name: Optional[str] = None,
                   iteration: Optional[int] = None, save_path: Optional[str] = None):
        # condensed layout adaptive
        k_value = max(0.1, 1 / (len(G.nodes) ** 0.5))
        pos = nx.spring_layout(G, seed=42, k=k_value, iterations=100, weight=None)

        fig, ax = plt.subplots(figsize=(7, 4.1))
        ax.set_axis_off()

        nx.draw(G, pos, ax=ax, with_labels=True,
                node_color='lightblue', node_size=800, edge_color='gray', font_size=12)

        # KAV labels below edges with ":" separator
        edge_labels_only_kav = {(u, v): f"\n\n:\n{G[u][v]['kav']}" for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels_only_kav,
                                     font_size=13, font_family='monospace')

        # dynamic edge legends
        edge_labels_1, edge_labels_2 = GraphManager._generate_dynamic_edge_legend(G, algo1_name, algo2_name)
        text_block_1 = "\n\n".join([f"Edge {edge}:\n{label}" for edge, label in edge_labels_1.items()])
        text_block_2 = "\n\n".join([f"Edge {edge}:\n{label}" for edge, label in edge_labels_2.items()])

        box_props = dict(alpha=0.5, facecolor='white', edgecolor='black', boxstyle='round,pad=0.5')
        ax.text(1.02, 0.5, text_block_1, transform=ax.transAxes, fontsize=10,
                verticalalignment='center', bbox=box_props, fontfamily='monospace')
        ax.text(1.48, 0.5, text_block_2, transform=ax.transAxes, fontsize=10,
                verticalalignment='center', bbox=box_props, fontfamily='monospace')

        # draw overlays
        if path1:
            edges1 = [(path1[i], path1[i + 1]) for i in range(len(path1) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=edges1, edge_color='mediumpurple', width=3, style='solid')
        if path2:
            edges2 = [(path2[i], path2[i + 1]) for i in range(len(path2) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=edges2, edge_color='darkorange', width=2.5, style='dashed')

        # algorithm legend bottom-left, short and non-bold, left-aligned below axes
        legend_lines = []
        if algo1_name:
            legend_lines.append(f"Purple (solid): {algo1_name}")
        if algo2_name:
            legend_lines.append(f"Orange (dashed): {algo2_name}")

        iteration_text = f"Algorithms (N={iteration})" if iteration is not None else ""
        legend_text = f"{iteration_text}\n" + "; ".join(legend_lines)

        ax.text(0, 0, legend_text, transform=ax.transAxes, fontsize=9,
                ha='left', va='top', fontfamily='sans-serif')

        # tidy layout and ensure right margin
        plt.tight_layout(pad=0.4)
        plt.subplots_adjust(left=0.00, right=0.53, top=1, bottom=0.15)

        if save_path:
            plt.savefig(save_path, dpi=200, bbox_inches='tight')
            plt.close(fig)
        else:
            plt.show()
