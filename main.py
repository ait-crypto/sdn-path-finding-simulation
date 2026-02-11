import networkx as nx
import os

from graph_utils import GraphManager
from user_selections import UserSelections


class PathfinderApp:
    def __init__(self):
        self.G = None
        self.iteration = 0

    def run(self):
        self._graph_selection_menu()
        self._path_menu()

    def _graph_selection_menu(self):
        while True:
            choice = UserSelections.select_graph_action()
            if choice == "1":
                N = int(input("Enter number of nodes: "))
                self.G = GraphManager.generate_mesh_graph(N)
                print("\nNew graph generated successfully.")
                break
            elif choice == "2":
                saved = GraphManager.list_saved_graphs()
                if not saved:
                    print("No saved graphs found.")
                    continue
                for i, f in enumerate(saved):
                    print(f"{i + 1}. {f}")
                sel = int(input("Select graph to load: ")) - 1
                if 0 <= sel < len(saved):
                    self.G = GraphManager.load_graph(saved[sel])
                    print(f"Loaded graph: {saved[sel]}")
                    break
                else:
                    print("Invalid selection.")
            elif choice == "3":
                print("Goodbye.")
                exit()
            else:
                print("Invalid choice. Try again.")

        GraphManager.draw_graph(self.G)

    def _path_menu(self):
        while True:
            action = UserSelections.select_path_action()
            if action == "1":
                self._select_and_compare_paths()
            elif action == "2":
                self._auto_repeat_n()
            elif action == "3":
                filename = input("Enter filename (no extension): ") + ".graphml"
                GraphManager.save_graph(self.G, filename)
            elif action == "4":
                print("Regenerating graph...")
                self.run()
            elif action == "5":
                print("Exiting program.")
                break
            else:
                print("Invalid option. Try again.")

    def _select_and_compare_paths(self):
        self.iteration += 1
        A = str(input(f"Source node (0–{len(self.G.nodes) - 1}): "))
        B = str(input(f"Destination node (0–{len(self.G.nodes) - 1}): "))
        if A not in self.G.nodes or B not in self.G.nodes or A == B:
            print("Invalid node selection.")
            return
        if not nx.has_path(self.G, A, B):
            print("No path exists between the selected nodes.")
            return

        (algo1_name, algo1_func, code1), (algo2_name, algo2_func, code2) = UserSelections.choose_algorithms()

        print("\nComparing selected algorithms:")
        print(f"  Purple (solid)  -> {algo1_name}")
        print(f"  Orange (dashed) -> {algo2_name}")

        path1 = algo1_func(self.G, A, B)
        path2 = algo2_func(self.G, A, B)

        print(f"\nAlgorithm 1 ({algo1_name}) Path: {path1}")
        print(f"Algorithm 2 ({algo2_name}) Path: {path2}")

        GraphManager.update_graph_usage(self.G, path1, code1, path2, code2)
        GraphManager.draw_graph(self.G, path1, path2, algo1_name, algo2_name, iteration=self.iteration)

    def _auto_repeat_n(self):
        """Repeat the same selection (source/dest & algorithms) N times, saving images each iteration."""
        A = str(input(f"Source node (0–{len(self.G.nodes) - 1}): "))
        B = str(input(f"Destination node (0–{len(self.G.nodes) - 1}): "))
        if A not in self.G.nodes or B not in self.G.nodes or A == B:
            print("Invalid node selection.")
            return
        if not nx.has_path(self.G, A, B):
            print("No path exists between the selected nodes.")
            return

        (algo1_name, algo1_func, code1), (algo2_name, algo2_func, code2) = UserSelections.choose_algorithms()
        print(f"Selected algorithms: {algo1_name} ({code1}), {algo2_name} ({code2})")

        try:
            N = int(input("How many repetitions (N): "))
            if N <= 0:
                print("N must be > 0.")
                return
        except ValueError:
            print("Invalid number.")
            return

        out_dir = input("Enter output directory where PNGs will be stored: ").strip()
        if not out_dir:
            print("Invalid directory.")
            return
        if not os.path.exists(out_dir):
            try:
                os.makedirs(out_dir)
            except Exception as e:
                print(f"Could not create directory: {e}")
                return

        # perform same selection N times on the same graph
        for i in range(1, N + 1):
            self.iteration += 1
            path1 = algo1_func(self.G, A, B)
            path2 = algo2_func(self.G, A, B)

            GraphManager.update_graph_usage(self.G, path1, code1, path2, code2)

            filename = f"graph_{code1}_{code2}_{i}.png"
            save_path = os.path.join(out_dir, filename)
            GraphManager.draw_graph(self.G, path1, path2, algo1_name, algo2_name, iteration=self.iteration, save_path=save_path)
            print(f"Saved {save_path}")

        print(f"Auto-repeat complete: {N} images written to {out_dir}")


if __name__ == "__main__":
    PathfinderApp().run()