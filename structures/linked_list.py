"""Singly Linked List untuk mencatat riwayat kunjungan ruangan pemain."""

from models.node import Node


class SinglyLinkedList:
    """Linked list tunggal dengan pointer head dan tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self):
        return self.size == 0

    def append_visit(self, room_id):
        """Tambahkan kunjungan ruangan baru di akhir riwayat."""
        new_node = Node(room_id)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def to_list(self):
        """Konversi isi linked list ke list Python."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def display_history(self, labels=None):
        """Format riwayat kunjungan sebagai teks bernomor."""
        if self.is_empty():
            return "Belum ada riwayat kunjungan."
        lines = []
        current = self.head
        index = 1
        while current is not None:
            label = labels.get(current.data, current.data) if labels else current.data
            lines.append(f"{index}. {label}")
            current = current.next
            index += 1
        return "\n".join(lines)


if __name__ == "__main__":
    ll = SinglyLinkedList()
    assert ll.is_empty() and ll.size == 0
    assert ll.display_history() == "Belum ada riwayat kunjungan."
    ll.append_visit("reception")
    ll.append_visit("main_studio")
    assert ll.to_list() == ["reception", "main_studio"]
    assert ll.size == 2 and not ll.is_empty()
    assert "1. Reception" in ll.display_history({"reception": "Reception"})
    print("SinglyLinkedList OK")
