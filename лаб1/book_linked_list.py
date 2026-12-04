class BookNode:
    """Узел односвязного списка книг."""

    def __init__(self, title, author, year, isbn):
        self.data = {
            "title": title,
            "author": author,
            "year": year,
            "isbn": isbn
        }
        self.next = None


class BookLinkedList:
    """Управление списком книг на основе односвязного списка."""

    def __init__(self):
        self.head = None
        self._size = 0

    def _find_node_by_isbn(self, isbn):
        """Внутренний поиск узла по ISBN."""
        current = self.head
        while current is not None:
            if current.data["isbn"] == isbn:
                return current
            current = current.next
        return None

    def append(self, title, author, year, isbn):
        """Добавление книги в конец списка."""
        if self._find_node_by_isbn(isbn) is not None:
            return False
        new_node = BookNode(title, author, year, isbn)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self._size += 1
        return True

    def prepend(self, title, author, year, isbn):
        """Добавление книги в начало списка."""
        if self._find_node_by_isbn(isbn) is not None:
            return False
        new_node = BookNode(title, author, year, isbn)
        new_node.next = self.head
        self.head = new_node
        self._size += 1
        return True

    def prepend_no_check(self, title, author, year, isbn):
        """Вставка в начало без проверки дубликата"""
        new_node = BookNode(title, author, year, isbn)
        new_node.next = self.head
        self.head = new_node
        self._size += 1

    def remove(self, isbn):
        """Удаление книги по ISBN."""
        if self.head is None:
            return False
        if self.head.data["isbn"] == isbn:
            self.head = self.head.next
            self._size -= 1
            return True
        current = self.head
        while current.next is not None:
            if current.next.data["isbn"] == isbn:
                current.next = current.next.next
                self._size -= 1
                return True
            current = current.next
        return False

    def find_by_isbn(self, isbn):
        """Поиск узла по ISBN."""
        return self._find_node_by_isbn(isbn)

    def size(self):
        """Подсчёт количества книг."""
        return self._size

    def display(self):
        """Вывод всех книг."""
        if self.head is None:
            print("Список книг пуст.")
            return
        print(f"{'Название':<30} {'Автор':<20} {'Год':<6} {'ISBN':<20}")
        print("-" * 70)
        current = self.head
        while current is not None:
            book = current.data
            print(f"{book['title']:<30} {book['author']:<20} "
                  f"{book['year']:<6} {book['isbn']:<20}")
            current = current.next


if __name__ == "__main__":
    lst = BookLinkedList()

    print("Добавление в конец:")
    for args in [
        ("Мастер и Маргарита", "Булгаков М.А.", 1967, "978-5-04-118123-4"),
        ("Преступление и наказание", "Достоевский Ф.М.", 1866, "978-5-04-118124-1"),
        ("Война и мир", "Толстой Л.Н.", 1869, "978-5-04-118125-8"),
    ]:
        if lst.append(*args):
            print(f"  Append: {args[0]}")

    print("\nДобавление в начало:")
    for args in [
        ("Анна Каренина", "Толстой Л.Н.", 1878, "978-5-04-118126-5"),
        ("Идиот", "Достоевский Ф.М.", 1869, "978-5-04-118127-2"),
    ]:
        if lst.prepend(*args):
            print(f"  Prepend: {args[0]}")

    print(f"\nТекущий список ({lst.size()} книг):")
    lst.display()

    print("\nУдаление из начала (ISBN 978-5-04-118127-2):")
    if lst.remove("978-5-04-118127-2"):
        print("  Удалена: Идиот")

    print("\nУдаление из середины (ISBN 978-5-04-118123-4):")
    if lst.remove("978-5-04-118123-4"):
        print("  Удалена: Мастер и Маргарита")

    print("\nУдаление из конца (ISBN 978-5-04-118125-8):")
    if lst.remove("978-5-04-118125-8"):
        print("  Удалена: Война и мир")

    print(f"\nСписок после удалений ({lst.size()} книги):")
    lst.display()

    print("\nПоиск по ISBN 978-5-04-118126-5:")
    node = lst.find_by_isbn("978-5-04-118126-5")
    if node:
        print(f"  Найдена: {node.data['title']} — {node.data['author']}")

    print("\nПопытка добавить дубликат ISBN 978-5-04-118126-5:")
    if not lst.prepend("Анна Каренина", "Толстой Л.Н.", 1878, "978-5-04-118126-5"):
        print("  Дубликат отклонён: Анна Каренина")