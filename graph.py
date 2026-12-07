import fetcher
from typing import Dict

def removeDuplicates(lst: list):

    return list(set(lst))


class Graph:


    def __init__(self, initial_url : str) -> None:
        self.adjacency_dictionary : Dict[str, list] = {}

        self.expand(initial_url, allow_isolated_nodes=True)



    def readKey(self, key : str) -> list:
        return self.adjacency_dictionary.get(key, [])



    def expand(self, url : str, allow_isolated_nodes = False) -> None:
        """_summary_

        Args:
            url (str): _description_
        """
        if not allow_isolated_nodes and self.adjacency_dictionary.get(url) == None:
            return

        if len(self.adjacency_dictionary.get(url,[])) != 0:
            return
        
        self.adjacency_dictionary[url] = removeDuplicates(fetcher.getSiteConnections(url))

        for element in self.adjacency_dictionary[url]:
            if self.adjacency_dictionary.get(element, None) == None:
                self.adjacency_dictionary[element] = []



    def readAndExpand(self, key : str) -> list:
        """Returns the list found in the adjacency dictionary at the key. If empty, calls getSiteConnections onthe url and expands the dictionary. 
        If the key does not exist in the dictionary, returns an empty list, as we can only expand from keys that exist.

        Args:
            key (str): The key to get the list from

        Returns:
            list: The adjacent elements after expansion
        """

        result = self.adjacency_dictionary.get(key, [])

        if len(result) != 0:
            return result

        self.expand(key)

        return self.readKey(key)




if __name__ == "__main__":
    graph = Graph("https://en.wikipedia.org/wiki/Philosophy")

    def showGraph(max_connections=5):
        print("\nCurrent graph:")

        for node, connections in graph.adjacency_dictionary.items():
            if connections:
                print(f"\n{node} ({len(connections)} connections):")

                for connection in connections[:max_connections]:
                    print(f"  -> {connection}")

                if len(connections) > max_connections:
                    print(f"  ... and {len(connections) - max_connections} more")

        print(f"\nTotal nodes: {len(graph.adjacency_dictionary)}")
        print(f"Total edges: {sum(len(v) for v in graph.adjacency_dictionary.values())}")

    print("\n1. Initialize graph with Philosophy")
    showGraph()

    print("\n2. Read connections of Philosophy")
    showGraph()

    print("\n3. Read a nonexistent node")
    print(graph.readKey("https://example.com"))
    showGraph()

    print("\n4. Expand an existing isolated node (Science)")
    graph.expand("https://en.wikipedia.org/wiki/Science")
    showGraph()

    print("\n5. Attempt to expand a nonexistent node")
    graph.expand("https://example.com")
    showGraph()

    print("\n6. Expand a nonexistent node with allow_isolated_nodes=True")
    graph.expand("https://example.com", allow_isolated_nodes=True)
    showGraph()

    print("\n7. Read and expand an isolated node")
    print("Returned:", graph.readAndExpand("https://www.geeksforgeeks.org/python/beautifulsoup-scraping-link-from-html/"))
    showGraph()

    print("\n8. Read and expand a nonexistent node")
    print("Returned:", graph.readAndExpand("https://example.org"))
    showGraph()
