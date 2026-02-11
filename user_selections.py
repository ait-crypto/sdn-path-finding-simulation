from typing import Tuple, Callable

from algorithms import PathfindingAlgorithms


class UserSelections:
    @staticmethod
    def select_graph_action() -> str:
        print("\n--- Graph Selection ---")
        print("1. Generate new random graph")
        print("2. Load a saved graph")
        print("3. Quit")
        return input("Select an option: ")

    @staticmethod
    def select_path_action() -> str:
        print("\n--- Path Selection ---")
        print("1. Choose source and destination")
        print("2. Auto generate N")
        print("3. Save graph")
        print("4. Regenerate graph")
        print("5. Quit")
        return input("Choose an option: ")

    @staticmethod
    def choose_algorithms() -> Tuple[Tuple[str, Callable, str], Tuple[str, Callable, str]]:
        algos = {
            "1": ("Dijkstra (Fractional)", PathfindingAlgorithms.dijkstra_fractional, "fr"),
            "2": ("Dijkstra (Linear)", PathfindingAlgorithms.dijkstra_linear, "li"),
            "3": ("Max–Min Algorithm", PathfindingAlgorithms.max_min_algorithm, "mm"),
        }

        print("\n--- Algorithm Selection ---")
        for k, (name, _, _) in algos.items():
            print(f"{k}. {name}")

        first = input("Select first algorithm (1–3): ")
        second = input("Select second algorithm (1–3): ")

        if first not in algos or second not in algos or first == second:
            print("Invalid choice — using default (fr and li).")
            return algos["1"], algos["2"]

        return algos[first], algos[second]