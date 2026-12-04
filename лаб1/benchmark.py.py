import random
import time
from book_array import BookArray
from book_linked_list import BookLinkedList


def generate_books(n):
    """Генерация n книг со случайными данными и уникальными ISBN."""
    authors = [
        "Толстой Л.Н.", "Достоевский Ф.М.", "Булгаков М.А.",
        "Пушкин А.С.", "Чехов А.П.", "Гоголь Н.В.",
        "Тургенев И.С.", "Гончаров И.А.", "Лермонтов М.Ю.",
        "Некрасов Н.А."
    ]
    titles = [
        "Война и мир", "Анна Каренина", "Преступление и наказание",
        "Идиот", "Мастер и Маргарита", "Евгений Онегин",
        "Капитанская дочка", "Вишнёвый сад", "Мёртвые души",
        "Отцы и дети", "Обломов", "Герой нашего времени"
    ]
    books = []
    for i in range(n):
        books.append((
            random.choice(titles),
            random.choice(authors),
            random.randint(1800, 2024),
            f"978-0-{i:06d}"
        ))
    return books


def measure(func):
    """Замер времени выполнения функции (в миллисекундах)."""
    start = time.perf_counter()
    func()
    end = time.perf_counter()
    return (end - start) * 1000


def run_benchmark(n_values):
    """Запуск бенчмарка для всех n."""
    results = []

    for n in n_values:
        books = generate_books(n)

        # Заполнение структур начальными данными
        arr = BookArray()
        for b in books:
            arr.add(*b)

        lst = BookLinkedList()
        for b in books:
            lst.append(*b)

        # Партия из 100 новых книг для операций добавления
        new_books = [
            (b[0], b[1], b[2], f"978-1-{i:06d}")
            for i, b in enumerate(generate_books(100))
        ]

        # --- Добавление в конец (100 книг) ---
        t_arr = measure(lambda: [arr.add(*b) for b in new_books])
        t_lst = measure(lambda: [lst.append(*b) for b in new_books])

        results.append(("Добавление в конец (100 книг)", "Массив", n, t_arr))
        results.append(("Добавление в конец (100 книг)", "Связный список", n, t_lst))

        # --- Добавление в начало (100 книг) ---
        # Обе структуры — БЕЗ проверки дубликата, чтобы сравнение было честным
        t_arr = measure(lambda: [
            arr.insert_front_no_check(b[0], b[1], b[2], f"978-2-{i:06d}")
            for i, b in enumerate(new_books)
        ])

        t_lst = measure(lambda: [
            lst.prepend_no_check(b[0], b[1], b[2], f"978-3-{i:06d}")
            for i, b in enumerate(new_books)
        ])

        results.append(("Добавление в начало (100 книг)", "Массив", n, t_arr))
        results.append(("Добавление в начало (100 книг)", "Связный список", n, t_lst))

        # --- Поиск по ISBN (середина) ---
        mid_isbn = books[n // 2][3]
        t_arr = measure(lambda: arr.find_by_isbn(mid_isbn))
        t_lst = measure(lambda: lst.find_by_isbn(mid_isbn))

        results.append(("Поиск по ISBN (середина)", "Массив", n, t_arr))
        results.append(("Поиск по ISBN (середина)", "Связный список", n, t_lst))

        # --- Удаление из середины ---
        t_arr = measure(lambda: arr.remove(mid_isbn))
        t_lst = measure(lambda: lst.remove(mid_isbn))

        results.append(("Удаление из середины", "Массив", n, t_arr))
        results.append(("Удаление из середины", "Связный список", n, t_lst))

    return results


def print_table(results, n_values):
    """Вывод таблицы результатов."""
    operations = [
        "Добавление в конец (100 книг)",
        "Добавление в начало (100 книг)",
        "Поиск по ISBN (середина)",
        "Удаление из середины",
    ]
    structures = ["Массив", "Связный список"]

    header = f"{'Операция':<32} {'Структура':<18}"
    for n in n_values:
        header += f" {'n=' + str(n):>10}"
    print(header)
    print("-" * len(header))

    for op in operations:
        for struct in structures:
            row = f"{op:<32} {struct:<18}"
            for n in n_values:
                for r in results:
                    if r[0] == op and r[1] == struct and r[2] == n:
                        row += f" {r[3]:>10.4f}"
                        break
            print(row)
        print()


if __name__ == "__main__":
    n_values = [100, 500, 1000, 2000, 5000]
    print("Запуск бенчмарка...\n")
    results = run_benchmark(n_values)
    print("Результаты (время в миллисекундах):\n")
    print_table(results, n_values)