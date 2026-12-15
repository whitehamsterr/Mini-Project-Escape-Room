"""Struktur data Queue (FIFO) untuk antrean petunjuk dan traversal BFS."""

from models.node import Node


class Queue:
    """Queue berbasis linked node dengan operasi enqueue/dequeue O(1)."""

    def __init__(self):
        self._front = None
        self._rear = None
        self._size = 0

    def enqueue(self, item):
        """Tambahkan item di belakang antrean."""
        new_node = Node(item)
        if self._rear is None:
            self._front = new_node
            self._rear = new_node
        else:
            self._rear.next = new_node
            self._rear = new_node
        self._size += 1

    def dequeue(self):
        """Ambil dan hapus item dari depan antrean. Kembalikan None jika kosong."""
        if self._front is None:
            return None
        data = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return data

    def front(self):
        """Lihat item paling depan tanpa menghapus. Kembalikan None jika kosong."""
        return self._front.data if self._front is not None else None

    def is_empty(self):
        return self._size == 0

    def size(self):
        return self._size


if __name__ == "__main__":
    q = Queue()
    assert q.is_empty() and q.dequeue() is None and q.front() is None
    q.enqueue("a")
    q.enqueue("b")
    assert q.front() == "a" and q.size() == 2
    assert q.dequeue() == "a"
    assert q.dequeue() == "b"
    assert q.dequeue() is None and q.is_empty()
    print("Queue OK")
