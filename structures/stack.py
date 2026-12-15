"""Struktur data Stack (LIFO) untuk mendukung perintah back."""

from models.node import Node


class Stack:
    """Stack berbasis linked node."""

    def __init__(self):
        self._top = None
        self._size = 0

    def push(self, item):
        """Masukkan item ke puncak stack."""
        self._top = Node(item, self._top)
        self._size += 1

    def pop(self):
        """Ambil dan hapus item dari puncak stack. Kembalikan None jika kosong."""
        if self._top is None:
            return None
        data = self._top.data
        self._top = self._top.next
        self._size -= 1
        return data

    def peek(self):
        """Lihat item di puncak stack tanpa menghapus. Kembalikan None jika kosong."""
        return self._top.data if self._top is not None else None

    def is_empty(self):
        return self._size == 0

    def size(self):
        return self._size


if __name__ == "__main__":
    s = Stack()
    assert s.is_empty() and s.pop() is None and s.peek() is None and s.size() == 0
    s.push("reception")
    s.push("main_studio")
    assert s.peek() == "main_studio" and s.size() == 2
    assert s.pop() == "main_studio"
    assert s.pop() == "reception"
    assert s.pop() is None and s.is_empty()
    print("Stack OK")
