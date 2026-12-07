
import matplotlib.pyplot as plt
import networkx as nx
from layout import Layout
import numpy as np

from urllib.parse import urlparse


class Visualizer:
    def __init__(self, initial_node : str) -> None:
        self.layout = Layout(initial_node)
        self.max_connections: int = 6
        self.selected_node: str | None = None
        self.pan_start = None

        self.fig, self.ax = plt.subplots(figsize=(14, 9))

        self.fig.canvas.mpl_connect(
            "button_press_event",
            self.on_click
        )

        self.fig.canvas.mpl_connect("scroll_event", self.on_scroll)

        self.draw(True)

    def node_name_truncated(self, url: str, max_length: int = 24) -> str:
        parsed = urlparse(url)

        name = parsed.netloc.removeprefix("www.") + parsed.path.rstrip("/")

        if len(name) <= max_length:
            return name

        # Preserve the beginning and end.
        available = max_length - 3
        prefix_length = available // 3
        suffix_length = available - prefix_length

        return (
            name[:prefix_length]
            + "..."
            + name[-suffix_length:]
        )

    def node_name(self, url: str) -> str:
        parsed = urlparse(url)

        name = parsed.netloc.removeprefix("www.") + parsed.path.rstrip("/")

        return name



    def draw(self, first_draw = False) -> None:
        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()

        self.ax.clear()

        graph = nx.DiGraph()

        for source, targets in self.layout.graph.adjacency_dictionary.items():
            graph.add_node(source)

            for target in targets:
                graph.add_edge(source, target)

        edges = list(graph.edges)

        edge_colors = [
            "red" if source == self.selected_node else "gray"
            for source, target in edges
        ]

        nx.draw_networkx_edges(
            graph,
            pos=self.layout.positions,
            ax=self.ax,
            edgelist=edges,
            edge_color=edge_colors,
            arrows=True,
            arrowsize=10,
            width=0.7
        )

        nx.draw_networkx_nodes(
            graph,
            pos=self.layout.positions,
            ax=self.ax,
            node_size=self.layout.node_radius,
            node_color=[
                "orange" if node == self.selected_node else "lightblue"
                for node in graph.nodes
            ]
        )

        labels = {
            node: self.node_name_truncated(node)
            for node in graph.nodes
        }

        nx.draw_networkx_labels(
            graph,
            pos=self.layout.positions,
            labels=labels,
            ax=self.ax,
            font_size=7
        )

        self.ax.set_title(
            f"Nodes: {len(self.layout.positions)} | "
            f"Edges: {graph.number_of_edges()}\n"
            "Middle mouse button: inspect | Right click: expand"
        )

        self.draw_info()

        self.ax.axis("off")
        self.fig.tight_layout()
        if not first_draw:
            self.ax.set_xlim(xlim)
            self.ax.set_ylim(ylim)
        self.fig.canvas.draw_idle()

    def draw_info(self) -> None:
        """Display information about the selected node."""

        if self.selected_node is None:
            return

        node = self.selected_node
        connections = self.layout.graph.adjacency_dictionary.get(node, [])

        visible = connections[:self.max_connections]

        lines = [
            f"Selected: {node}",
            f"Outgoing connections ({len(connections)}):"
        ]

        lines.extend(
            f"  {self.node_name(connection)}"
            for connection in visible
        )

        remaining = len(connections) - len(visible)

        if remaining > 0:
            lines.append(f"  ... and {remaining} more")

        self.ax.text(
            0.02, 0.98,
            "\n".join(lines),
            transform=self.ax.transAxes,
            verticalalignment="top",
            horizontalalignment="left",
            fontsize=8,
            family="monospace",
            bbox=dict(
                boxstyle="round",
                facecolor="white",
                alpha=0.9
            )
        )

    def get_clicked_node(self, event) -> str | None:
        """Find the node closest to the mouse click."""

        if event.xdata is None or event.ydata is None:
            return None

        clicked_position = np.array([event.xdata, event.ydata])

        if not self.layout.positions:
            return None

        node = min(
            self.layout.positions,
            key=lambda n: np.linalg.norm(
                self.layout.positions[n] - clicked_position
            )
        )

        distance = np.linalg.norm(
            self.layout.positions[node] - clicked_position
        )

        if distance > self.layout.node_radius * 2:
            return None

        return node

    def on_click(self, event) -> None:
        if event.inaxes != self.ax:
            return

        node = self.get_clicked_node(event)

        if node is None:
            return

        if event.button == 2:
            # MMB: inspect node.
            self.selected_node = node
            self.draw()

        elif event.button == 3:
            # Right click: expand node.
            print(f"Expanding: {node}")

            self.layout.readAndExpand(node)
            self.selected_node = node
            self.draw()

    def on_scroll(self, event) -> None:
        if event.inaxes != self.ax:
            return

        zoom_factor = 1.2

        if event.button == "up":
            scale = 1 / zoom_factor
        else:
            scale = zoom_factor

        x = event.xdata
        y = event.ydata

        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()

        self.ax.set_xlim(
            x - (x - xlim[0]) * scale,
            x + (xlim[1] - x) * scale
        )

        self.ax.set_ylim(
            y - (y - ylim[0]) * scale,
            y + (ylim[1] - y) * scale
        )

        self.fig.canvas.draw_idle()


    def run(self) -> None:
        plt.show()


if __name__ == "__main__":

    visualizer = Visualizer("https://www.geeksforgeeks.org/python/introduction-to-graphs-in-python/")
    visualizer.run()
