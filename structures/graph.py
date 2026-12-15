"""Struktur data Graph (adjacency list) dan pencarian jalur terpendek dengan BFS."""

from structures.queue import Queue


class Graph:
    """Graf tak berarah untuk merepresentasikan koneksi antar ruangan."""

    def __init__(self):
        self.adjacency = {}

    def add_room(self, room_id):
        """Tambahkan simpul ruangan jika belum ada."""
        if room_id not in self.adjacency:
            self.adjacency[room_id] = []

    def add_connection(self, room_a, room_b):
        """Tambahkan koneksi dua arah antar ruangan tanpa duplikat."""
        self.add_room(room_a)
        self.add_room(room_b)
        if room_b not in self.adjacency[room_a]:
            self.adjacency[room_a].append(room_b)
        if room_a not in self.adjacency[room_b]:
            self.adjacency[room_b].append(room_a)

    def get_neighbors(self, room_id):
        """Kembalikan daftar ruangan yang terhubung langsung dengan room_id."""
        return list(self.adjacency.get(room_id, []))

    def is_connected(self, room_a, room_b):
        """Periksa apakah dua ruangan terhubung langsung."""
        return room_b in self.adjacency.get(room_a, [])

    def bfs_path(self, start, goal):
        """Cari jalur terpendek dari start ke goal menggunakan BFS dan Queue buatan sendiri."""
        if start not in self.adjacency or goal not in self.adjacency:
            return None
        if start == goal:
            return [start]

        queue = Queue()
        queue.enqueue(start)
        visited = {start}
        parent = {start: None}

        while not queue.is_empty():
            current = queue.dequeue()
            for neighbor in self.adjacency.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    if neighbor == goal:
                        path = []
                        node = goal
                        while node is not None:
                            path.append(node)
                            node = parent[node]
                        path.reverse()
                        return path
                    queue.enqueue(neighbor)

        return None


if __name__ == "__main__":
    g = Graph()
    g.add_connection("a", "b")
    g.add_connection("b", "c")
    g.add_connection("a", "b")
    assert g.get_neighbors("a") == ["b"]
    assert g.is_connected("b", "a")
    assert g.bfs_path("a", "c") == ["a", "b", "c"]
    assert g.bfs_path("a", "a") == ["a"]
    g.add_room("z")
    assert g.bfs_path("a", "z") is None
    print("Graph OK")
