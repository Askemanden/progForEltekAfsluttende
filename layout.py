
import time
from typing import Dict

import numpy as np
import numpy.typing as npt

from graph import Graph


Vector = npt.NDArray[np.float64]


class Layout:
    def __init__(self, initial_node_url: str) -> None:
        self.graph = Graph(initial_node_url)

        self.positions: Dict[str, Vector] = {
            initial_node_url: np.zeros(2, dtype=np.float64)
        }

        self.node_radius: float = 1000
        self.min_node_distance: float = self.node_radius * 4
        self.search_step: float = self.node_radius*0.1
        self.search_angle_step: float = 0.5

        self.sync(initial_node_url)

    def sync(self, expanded_node: str) -> None:
        """Add newly discovered nodes near their parent without overlap."""

        connections = self.graph.adjacency_dictionary[expanded_node]

        new_nodes = [
            node for node in connections
            if node not in self.positions
        ]

        if not new_nodes:
            return

        center = self.positions[expanded_node]
        existing_positions = list(self.positions.values())

        golden_angle = np.pi * (3.0 - np.sqrt(5.0)) #

        for node in new_nodes:
            start_angle = np.random.uniform(0, 2 * np.pi)
            distance = self.min_node_distance

            while True:
                # Search around a ring, starting at a randomized angle.
                angles = start_angle + np.arange(32) * golden_angle

                offsets = distance * np.column_stack((
                    np.cos(angles),
                    np.sin(angles)
                ))

                candidates = center + offsets

                existing = np.array(existing_positions)

                distances = np.linalg.norm(
                    candidates[:, None, :] - existing[None, :, :],
                    axis=2
                )

                valid = np.all(
                    distances >= self.min_node_distance,
                    axis=1
                )

                if np.any(valid):
                    candidate = candidates[np.argmax(valid)]
                    self.positions[node] = candidate
                    existing_positions.append(candidate)
                    break

                distance += self.search_step

    def expand(self, url: str) -> None:
        self.graph.expand(url)
        self.sync(url)

    def readAndExpand(self, url: str) -> list[str]:
        result = self.graph.readAndExpand(url)
        self.sync(url)
        return result

    



if __name__ == "__main__":
    import matplotlib.pyplot as plt
    import networkx as nx

    layout = Layout(
        "https://www.geeksforgeeks.org/python/introduction-to-graphs-in-python/"
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    def draw() -> None:
        ax.clear()

        G = nx.DiGraph()

        for source, targets in layout.graph.adjacency_dictionary.items():
            G.add_node(source)

            for target in targets:
                G.add_edge(source, target)

        nx.draw_networkx(
            G,
            pos=layout.positions,
            ax=ax,
            with_labels=False,
            node_size=100,
            node_color="lightblue",
            edge_color="gray",
            arrows=True,
            arrowsize=10,
            width=0.7
        )

        ax.set_title(
            f"Nodes: {len(layout.positions)} | "
            f"Edges: {G.number_of_edges()}\n"
            "Click a node to expand it"
        )

        ax.axis("off")
        fig.tight_layout()
        fig.canvas.draw_idle()

    def on_click(event) -> None:
        if event.inaxes != ax or event.xdata is None or event.ydata is None:
            return

        if not layout.positions:
            return

        # Find the closest node to the click.
        clicked_position = np.array([event.xdata, event.ydata])

        node = min(
            layout.positions,
            key=lambda n: np.linalg.norm(
                layout.positions[n] - clicked_position
            )
        )

        distance = np.linalg.norm(
            layout.positions[node] - clicked_position
        )

        if distance > layout.node_radius * 2:
            return

        print(f"Expanding: {node}")

        layout.readAndExpand(node)
        draw()

    import numpy as np

    fig.canvas.mpl_connect("button_press_event", on_click)

    draw()
    plt.show()