from visualizer import Visualizer

import matplotlib.pyplot as plt
from tkinter import simpledialog, messagebox, Tk


def main() -> None:
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    while True:
        url = simpledialog.askstring(
            "Graph Visualizer",
            "Enter the starting URL:",
            parent=root
        )

        if not url:
            break

        url = url.strip()

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        try:
            visualizer = Visualizer(url)
            visualizer.run()

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Failed to initialize graph:\n\n{e}",
                parent=root
            )

    root.destroy()


if __name__ == "__main__":
    main()