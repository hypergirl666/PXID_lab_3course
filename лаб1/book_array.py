class BookArray:
    """Управление списком книг на основе встроенного list."""

    def __init__(self):
        self._books = []

    def add(self, title, author, year, isbn):
        """Добавление книги. Возвращает False, если ISBN уже существует."""
        if self.find_by_isbn(isbn) is not None:
            return False
        self._books.append({
            "title": title,
            "author": author,
            "year": year,
            "isbn": isbn
        })
        return True

    def insert_front_no_check(self, title, author, year, isbn):
        """Вставка в начало без проверки дубликата"""
        self._books.insert(0, {
            "title": title,
            "author": author,
            "year": year,
            "isbn": isbn
        })

    def remove(self, isbn):
        """Удаление книги по ISBN. Возвращает False, если не найдена."""
        for i, book in enumerate(self._books):
            if book["isbn"] == isbn:
                del self._books[i]
                return True
        return False

    def find_by_isbn(self, isbn):
        """Поиск книги по ISBN. Возвращает книгу или None."""
        for book in self._books:
            if book["isbn"] == isbn:
                return book
        return None

    def find_by_author(self, author):
        """Поиск всех книг указанного автора."""
        return [book for book in self._books if book["author"] == author]

    def display(self):
        """Вывод всех книг в виде таблицы."""
        if not self._books:
            print("Список книг пуст.")
            return
        print(f"{'Название':<30} {'Автор':<20} {'Год':<6} {'ISBN':<20}")
        print("-" * 70)
        for book in self._books:
            print(f"{book['title']:<30} {book['author']:<20} "
                  f"{book['year']:<6} {book['isbn']:<20}")


if __name__ == "__main__":
    library = BookArray()

    books = [
        ("Мастер и Маргарита", "Булгаков М.А.", 1967, "978-5-04-118123-4"),
        ("Преступление и наказание", "Достоевский Ф.М.", 1866, "978-5-04-118124-1"),
        ("Война и мир", "Толстой Л.Н.", 1869, "978-5-04-118125-8"),
        ("Анна Каренина", "Толстой Л.Н.", 1878, "978-5-04-118126-5"),
        ("Идиот", "Достоевский Ф.М.", 1869, "978-5-04-118127-2"),
    ]

    print("Добавление книг:")
    for title, author, year, isbn in books:
        if library.add(title, author, year, isbn):
            print(f"  Добавлена: {title}")
        else:
            print(f"  Дубликат отклонён: {title}")

    print("\nПопытка добавить дубликат 'Мастер и Маргарита':")
    if library.add("Мастер и Маргарита", "Булгаков М.А.", 1967, "978-5-04-118123-4"):
        print("  Добавлена (ОШИБКА — дубликат не отловлен!)")
    else:
        print("  Дубликат отклонён: Мастер и Маргарита")

    print("\nПосле добавления 5 книг:")
    library.display()

    print("\nУдаление книги с ISBN 978-5-04-118124-1:")
    if library.remove("978-5-04-118124-1"):
        print("  Удалена: Преступление и наказание")
    else:
        print("  Книга не найдена")

    print("\nПоиск по ISBN 978-5-04-118125-8:")
    found = library.find_by_isbn("978-5-04-118125-8")
    if found:
        print(f"  Найдена: {found['title']} — {found['author']}")
    else:
        print("  Книга не найдена")

    print("\nПоиск по автору 'Толстой Л.Н.':")
    found_books = library.find_by_author("Толстой Л.Н.")
    print(f"  Найдено {len(found_books)} книг(и):")
    for book in found_books:
        print(f"    - {book['title']} ({book['year']})")

    print("\nИтоговый список книг:")
    library.display()