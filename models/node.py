"""Model Node untuk struktur data berbasis pointer (Linked List, Stack, Queue)."""


class Node:
    """Satu simpul yang menyimpan data dan referensi ke simpul berikutnya."""

    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node
