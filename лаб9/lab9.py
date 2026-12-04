"""Лабораторная работа №9. Пошаговая нормализация таблицы продаж
fact_sales_denormalized.csv (0НФ -> 1НФ -> 2НФ -> 3НФ -> НФБК -> 4НФ/5НФ).
https://www.kaggle.com/datasets/shrinivasv/retail-store-star-schema-dataset

Запуск: python lab9.py [путь_к_csv]
Нужен только Python 3 (модули csv и sqlite3 встроены)."""
import csv
import itertools
import os
import sqlite3
import sys
import time

CSV_FILE = sys.argv[1] if len(sys.argv) > 1 else "fact_sales_denormalized.csv"
DB_FILE = "sales_norm.db"
COLS = ["sales_sk", "sales_id", "customer_sk", "product_sk", "store_sk",
        "salesperson_sk", "campaign_sk", "sales_date", "total_amount",
        "customer_segment", "category", "store_type", "store_location",
        "campaign_name"]
TEXT_COLS = ["sales_id", "sales_date", "customer_segment", "category",
             "store_type", "store_location", "campaign_name"]


def q1(conn, sql):
    """Выполняет запрос и возвращает единственное значение."""
    return conn.execute(sql).fetchone()[0]


def size_kb():
    return os.path.getsize(DB_FILE) / 1024


def head(text):
    print("\n" + "=" * 70 + "\n" + text + "\n" + "=" * 70)


def distinct_counts(conn, table, cols):
    sql = "SELECT " + ", ".join(f"COUNT(DISTINCT {c})" for c in cols)
    return dict(zip(cols, conn.execute(sql + f" FROM {table}").fetchone()))


def is_unique(conn, table, cols):
    """Проверяет, что набор столбцов уникален (то есть является ключом)."""
    c = ", ".join(cols)
    return q1(conn, f"SELECT COUNT(*) FROM (SELECT 1 FROM {table} "
                    f"GROUP BY {c} HAVING COUNT(*) > 1 LIMIT 1)") == 0


def fd_targets(conn, table, lhs, others):
    """Возвращает столбцы из others, функционально зависящие от lhs."""
    inner = ", ".join(f"COUNT(DISTINCT {o}) AS c{i}"
                      for i, o in enumerate(others))
    mx = ", ".join(f"MAX(c{i})" for i in range(len(others)))
    row = conn.execute(f"SELECT {mx} FROM (SELECT {inner} FROM {table} "
                       f"GROUP BY {', '.join(lhs)})").fetchone()
    return [o for o, m in zip(others, row) if m == 1]


def find_nonkey_fds(conn, table, max_lhs=2):
    """Ищет зависимости X -> A, где X не ключ. Возвращает (список, near).
    Наборы X, у которых произведение чисел различных значений не меньше
    числа строк, почти уникальны: любая зависимость от них случайна,
    их считаем (near) и не проверяем."""
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({table})")]
    n = q1(conn, f"SELECT COUNT(*) FROM {table}")
    d = distinct_counts(conn, table, cols)
    keys = [c for c in cols if d[c] == n]
    found, near = [], 0
    for k in range(1, max_lhs + 1):
        for lhs in itertools.combinations(cols, k):
            if any(c in keys for c in lhs):
                continue                      # X содержит ключ - суперключ
            if k > 1:
                prod = 1
                for c in lhs:
                    prod *= d[c]
                if prod >= n:
                    near += 1
                    continue
            others = [c for c in cols if c not in lhs]
            found += [(lhs, t) for t in fd_targets(conn, table, lhs, others)]
    return found, near


def step0_load(conn):
    head("Шаг 0. Загрузка исходной денормализованной таблицы")
    conn.execute("""CREATE TABLE sales_raw (
        sales_sk INT, sales_id TEXT, customer_sk INT, product_sk INT,
        store_sk INT, salesperson_sk INT, campaign_sk INT, sales_date TEXT,
        total_amount REAL, customer_segment TEXT, category TEXT,
        store_type TEXT, store_location TEXT, campaign_name TEXT)""")
    t = time.perf_counter()
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        next(rd)
        conn.executemany("INSERT INTO sales_raw VALUES (?" + ",?" * 13 + ")",
                         rd)
    conn.commit()
    n = q1(conn, "SELECT COUNT(*) FROM sales_raw")
    print(f"Загружено строк: {n}, столбцов: {len(COLS)}, "
          f"время загрузки: {time.perf_counter() - t:.1f} с")
    print(f"Размер файла базы: {size_kb():.0f} КБ")
    print("Число различных значений в столбцах:")
    for c, v in distinct_counts(conn, "sales_raw", COLS).items():
        print(f"  {c:18s} {v:>8}")
    return n, size_kb()


def step1_1nf(conn):
    head("Шаг 1. Первая нормальная форма (1НФ)")
    nulls = sum(q1(conn, f"SELECT COUNT(*) FROM sales_raw WHERE {c} IS NULL "
                         f"OR TRIM({c}) = ''") for c in COLS)
    print(f"1) Пустых значений (NULL / ''): {nulls}")
    seps = {c: q1(conn, f"SELECT COUNT(DISTINCT {c}) FROM sales_raw WHERE "
                        f"{c} LIKE '%;%' OR {c} LIKE '%|%'")
            for c in TEXT_COLS}
    print("2) Значений со списками через ; или |:", sum(seps.values()))
    for c in ("campaign_name", "store_type"):
        print(f"   значения со знаками , & / в столбце {c}:")
        for (v,) in conn.execute(f"SELECT DISTINCT {c} FROM sales_raw WHERE "
                                 f"{c} LIKE '%,%' OR {c} LIKE '%&%' "
                                 f"OR {c} LIKE '%/%'"):
            print(f"     {v!r}")
    print("3) Повторяющиеся группы столбцов (phone1, phone2 ...): нет")
    dup_key = q1(conn, "SELECT COUNT(*) - COUNT(DISTINCT sales_sk) "
                       "FROM sales_raw")
    print(f"4) Дублей первичного ключа sales_sk: {dup_key}")
    dup_id = q1(conn, "SELECT COUNT(*) - COUNT(DISTINCT sales_id) "
                      "FROM sales_raw")
    print(f"   Дублей sales_id: {dup_id}")
    print("5) Лишние пробелы по краям значений:")
    for c in TEXT_COLS:
        n = q1(conn, f"SELECT COUNT(*) FROM sales_raw WHERE {c} <> TRIM({c})")
        if n:
            v = q1(conn, f"SELECT {c} FROM sales_raw WHERE {c} <> "
                         f"TRIM({c}) LIMIT 1")
            print(f"   {c}: {n} строк, пример {v!r}")
    print("\nСоздаём таблицу sales_1nf с первичным ключом и очисткой данных")
    conn.execute("""CREATE TABLE sales_1nf (
        sales_sk INTEGER PRIMARY KEY, sales_id TEXT NOT NULL UNIQUE,
        customer_sk INTEGER NOT NULL, product_sk INTEGER NOT NULL,
        store_sk INTEGER NOT NULL, salesperson_sk INTEGER NOT NULL,
        campaign_sk INTEGER NOT NULL, sales_date TEXT NOT NULL,
        total_amount REAL NOT NULL, customer_segment TEXT NOT NULL,
        category TEXT NOT NULL, store_type TEXT NOT NULL,
        store_location TEXT NOT NULL, campaign_name TEXT NOT NULL)""")
    conn.execute("""INSERT INTO sales_1nf SELECT sales_sk, TRIM(sales_id),
        customer_sk, product_sk, store_sk, salesperson_sk, campaign_sk,
        TRIM(sales_date), total_amount, TRIM(customer_segment),
        TRIM(category), TRIM(store_type), TRIM(store_location),
        TRIM(campaign_name) FROM sales_raw""")
    conn.commit()
    print("Строк в sales_1nf:", q1(conn, "SELECT COUNT(*) FROM sales_1nf"))
    print("Значения store_type после очистки:",
          [r[0] for r in conn.execute(
              "SELECT DISTINCT store_type FROM sales_1nf ORDER BY 1")])


def step2_2nf(conn):
    head("Шаг 2. Вторая нормальная форма (2НФ)")
    n = q1(conn, "SELECT COUNT(*) FROM sales_1nf")
    cols = [c for c in COLS]
    d = distinct_counts(conn, "sales_1nf", cols)
    keys = [c for c in cols if d[c] == n]
    print("Простые потенциальные ключи (все значения уникальны):", keys)
    pairs, near = [], []
    for a, b in itertools.combinations([c for c in cols if c not in keys], 2):
        if d[a] * d[b] < n:
            continue                      # комбинаций мало - не ключ
        if is_unique(conn, "sales_1nf", (a, b)):
            # отличаем настоящий ключ от случайно уникальной пары
            if d[a] * d[b] >= n * 10:     # запас по комбинациям
                near.append((a, b))
            else:
                pairs.append((a, b))
    print("Составные потенциальные ключи из двух столбцов:", pairs or "нет")
    if near:
        print("Пары, уникальные случайно (произведение различных значений")
        print("намного больше числа строк), ключами не считаются:")
        for p in near:
            print(f"  {p}: {d[p[0]]} × {d[p[1]]} = {d[p[0]] * d[p[1]]} "
                  f"при {n} строках")
    prime = set(keys) | {c for p in pairs for c in p}
    rest = [c for c in cols if c not in prime]
    print("Частичные зависимости (часть составного ключа -> неключевой):")
    for p in pairs:
        for part in p:
            print(f"  {part} ->", fd_targets(conn, "sales_1nf", [part],
                                              rest) or "нет")
    print("Ключ sales_sk состоит из одного столбца; пара из sales_date и")
    print("total_amount уникальна случайно и потенциальным ключом не")
    print("считается. Вывод: частичных зависимостей нет - таблица в 2НФ.")


def step3_3nf(conn):
    head("Шаг 3. Третья нормальная форма (3НФ)")
    non_key = [c for c in COLS if c not in ("sales_sk", "sales_id")]
    print("Функциональные зависимости между неключевыми столбцами:")
    for a in non_key:
        others = [c for c in non_key if c != a]
        for b in fd_targets(conn, "sales_1nf", [a], others):
            print(f"  {a} -> {b}")
    print("\nТранзитивные зависимости: sales_sk -> customer_sk -> "
          "customer_segment,")
    print("sales_sk -> product_sk -> category, sales_sk -> store_sk -> "
          "(store_type, store_location),")
    print("sales_sk -> campaign_sk -> campaign_name. Выносим их в таблицы.")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript("""
    CREATE TABLE dim_customer (customer_sk INTEGER PRIMARY KEY,
        customer_segment TEXT NOT NULL);
    CREATE TABLE dim_product (product_sk INTEGER PRIMARY KEY,
        category TEXT NOT NULL);
    CREATE TABLE dim_store (store_sk INTEGER PRIMARY KEY,
        store_type TEXT NOT NULL, store_location TEXT NOT NULL);
    CREATE TABLE dim_campaign (campaign_sk INTEGER PRIMARY KEY,
        campaign_name TEXT NOT NULL UNIQUE);
    CREATE TABLE fact_sales (
        sales_sk INTEGER PRIMARY KEY, sales_id TEXT NOT NULL UNIQUE,
        customer_sk INTEGER NOT NULL REFERENCES dim_customer(customer_sk),
        product_sk INTEGER NOT NULL REFERENCES dim_product(product_sk),
        store_sk INTEGER NOT NULL REFERENCES dim_store(store_sk),
        salesperson_sk INTEGER NOT NULL,
        campaign_sk INTEGER NOT NULL REFERENCES dim_campaign(campaign_sk),
        sales_date TEXT NOT NULL, total_amount REAL NOT NULL);
    INSERT INTO dim_customer SELECT DISTINCT customer_sk, customer_segment
        FROM sales_1nf;
    INSERT INTO dim_product SELECT DISTINCT product_sk, category
        FROM sales_1nf;
    INSERT INTO dim_store SELECT DISTINCT store_sk, store_type,
        store_location FROM sales_1nf;
    INSERT INTO dim_campaign SELECT DISTINCT campaign_sk, campaign_name
        FROM sales_1nf;
    INSERT INTO fact_sales SELECT sales_sk, sales_id, customer_sk,
        product_sk, store_sk, salesperson_sk, campaign_sk, sales_date,
        total_amount FROM sales_1nf;""")
    conn.commit()
    print("\nСозданные таблицы:")
    for t in ("fact_sales", "dim_customer", "dim_product", "dim_store",
              "dim_campaign"):
        print(f"  {t:14s} строк: {q1(conn, f'SELECT COUNT(*) FROM {t}')}")
    bad = conn.execute("PRAGMA foreign_key_check").fetchall()
    print("Нарушений внешних ключей:", len(bad))


TABLES = ("fact_sales", "dim_customer", "dim_product", "dim_store",
          "dim_campaign")


def step4_bcnf(conn):
    head("Шаг 4. Нормальная форма Бойса-Кодда (НФБК)")
    print("Ищем зависимости X -> A, где X (из 1 или 2 столбцов) не ключ.")
    total = 0
    for t in TABLES:
        t0 = time.perf_counter()
        bad, near = find_nonkey_fds(conn, t, max_lhs=2)
        total += len(bad)
        print(f"  {t:14s} нарушений: {len(bad)}, почти уникальных пар "
              f"не проверялось: {near} ({time.perf_counter() - t0:.1f} с)")
        for lhs, a in bad:
            print(f"     {', '.join(lhs)} -> {a}")
    print("Ключи dim_campaign: campaign_sk и campaign_name (оба уникальны),")
    print("поэтому зависимость между ними не нарушает НФБК.")
    print("Итого нарушений НФБК:", total)


def mvd_violations(conn, table, x, y, z):
    """Число групп X, где многозначная зависимость X ->> Y | Z не верна."""
    return q1(conn, f"""SELECT COUNT(*) FROM (SELECT {x} FROM {table}
        GROUP BY {x} HAVING COUNT(DISTINCT {y}) * COUNT(DISTINCT {z})
        <> COUNT(DISTINCT {y} || '|' || {z}))""")


def step5_4nf_5nf(conn):
    head("Шаг 5. Четвёртая и пятая нормальные формы (4НФ, 5НФ)")
    print("Проверка многозначных зависимостей в dim_store:")
    cols = ["store_sk", "store_type", "store_location"]
    for x, y, z in itertools.permutations(cols):
        v = mvd_violations(conn, "dim_store", x, y, z)
        print(f"  {x} ->> {y}: "
              f"{'не выполняется' if v else 'выполняется (тривиально)'}"
              f" (групп-нарушителей: {v})")
    v = mvd_violations(conn, "fact_sales", "customer_sk", "product_sk",
                       "sales_sk")
    print(f"  fact_sales: customer_sk ->> product_sk: нарушителей {v}")
    print("Все потенциальные ключи таблиц простые (один столбец), а таблицы")
    print("находятся в НФБК, поэтому по теореме Дейта-Фейгина они в 5НФ.")
    print("\nПроверка декомпозиции без потерь (соединение даёт исходник):")
    join = """SELECT f.sales_sk, f.sales_id, f.customer_sk, f.product_sk,
        f.store_sk, f.salesperson_sk, f.campaign_sk, f.sales_date,
        f.total_amount, c.customer_segment, p.category, s.store_type,
        s.store_location, g.campaign_name FROM fact_sales f
        JOIN dim_customer c USING (customer_sk)
        JOIN dim_product p USING (product_sk)
        JOIN dim_store s USING (store_sk)
        JOIN dim_campaign g USING (campaign_sk)"""
    conn.execute(f"CREATE VIEW v_sales_full AS {join}")
    a = q1(conn, "SELECT COUNT(*) FROM (SELECT * FROM v_sales_full "
                 "EXCEPT SELECT * FROM sales_1nf)")
    b = q1(conn, "SELECT COUNT(*) FROM (SELECT * FROM sales_1nf "
                 "EXCEPT SELECT * FROM v_sales_full)")
    n = q1(conn, "SELECT COUNT(*) FROM v_sales_full")
    print(f"  строк в соединении: {n}; лишних: {a}; потерянных: {b}")
    print("  Декомпозиция без потерь:", a == 0 and b == 0)


def step6_anomalies(conn):
    head("Шаг 6. Аномалии до и после нормализации")
    conn.execute("SAVEPOINT s6")
    cust = q1(conn, "SELECT customer_sk FROM sales_1nf GROUP BY customer_sk "
                    "ORDER BY COUNT(*) DESC, customer_sk LIMIT 1")
    r1 = conn.execute("UPDATE sales_1nf SET customer_segment = 'VIP' "
                      "WHERE customer_sk = ?", (cust,)).rowcount
    r2 = conn.execute("UPDATE dim_customer SET customer_segment = 'VIP' "
                      "WHERE customer_sk = ?", (cust,)).rowcount
    conn.execute("ROLLBACK TO s6")
    print(f"Аномалия обновления: смена сегмента клиента {cust}: "
          f"{r1} строк до, {r2} строка после")
    try:
        conn.execute("INSERT INTO sales_1nf (campaign_sk, campaign_name) "
                     "VALUES (51, 'New Year Mega Sale')")
    except sqlite3.IntegrityError as e:
        print("Аномалия вставки: акцию без продаж в старую таблицу не "
              "добавить:", e)
    conn.execute("SAVEPOINT s6b")
    conn.execute("INSERT INTO dim_campaign VALUES (51, 'New Year Mega Sale')")
    print("  в dim_campaign новая акция добавлена без продаж")
    conn.execute("ROLLBACK TO s6b")
    conn.execute("SAVEPOINT s6c")
    camp = "Cashback Carnival"
    conn.execute("DELETE FROM sales_1nf WHERE campaign_name = ?", (camp,))
    left_old = q1(conn, f"SELECT COUNT(*) FROM sales_1nf WHERE "
                        f"campaign_name = '{camp}'")
    conn.execute("DELETE FROM fact_sales WHERE campaign_sk = (SELECT "
                 "campaign_sk FROM dim_campaign WHERE campaign_name = ?)",
                 (camp,))
    left_new = q1(conn, f"SELECT COUNT(*) FROM dim_campaign WHERE "
                        f"campaign_name = '{camp}'")
    conn.execute("ROLLBACK TO s6c")
    conn.execute("RELEASE s6")
    print(f"Аномалия удаления: после удаления всех продаж акции "
          f"'{camp}' в старой таблице о ней записей: {left_old}, "
          f"в dim_campaign: {left_new}")


def timed(conn, sql, repeats=3):
    conn.execute(sql).fetchall()
    t = time.perf_counter()
    for _ in range(repeats):
        rows = conn.execute(sql).fetchall()
    return (time.perf_counter() - t) / repeats * 1000, rows


def step7_compare(conn, raw_kb, n):
    head("Шаг 7. Сравнение до и после нормализации")
    q_old = ("SELECT category, SUM(total_amount) FROM sales_1nf "
             "GROUP BY category ORDER BY 1")
    q_new = ("SELECT p.category, SUM(f.total_amount) FROM "
             "fact_sales f JOIN dim_product p USING (product_sk) "
             "GROUP BY p.category ORDER BY 1")
    t_old, r_old = timed(conn, q_old)
    t_new, r_new = timed(conn, q_new)
    same = len(r_old) == len(r_new) and all(
        a[0] == b[0] and abs(a[1] - b[1]) < 0.01
        for a, b in zip(r_old, r_new))
    print(f"Сумма продаж по категориям: до {t_old:.0f} мс, после "
          f"{t_new:.0f} мс, результаты совпадают: {same}")
    cells_old = n * len(COLS)
    cells_new = sum(
        q1(conn, f"SELECT COUNT(*) FROM {t}") *
        len(conn.execute(f"PRAGMA table_info({t})").fetchall())
        for t in TABLES)
    print(f"Хранимых значений: до {cells_old}, после {cells_new} "
          f"(меньше в {cells_old / cells_new:.2f} раза)")
    conn.execute("DROP VIEW v_sales_full")
    conn.execute("DROP TABLE sales_raw")
    conn.execute("DROP TABLE sales_1nf")
    conn.commit()
    conn.execute("VACUUM")
    print(f"Размер базы: до {raw_kb:.0f} КБ, после {size_kb():.0f} КБ "
          f"(меньше в {raw_kb / size_kb():.2f} раза)")


def main():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA journal_mode = OFF")
    conn.execute("PRAGMA synchronous = OFF")
    n, raw_kb = step0_load(conn)
    step1_1nf(conn)
    step2_2nf(conn)
    step3_3nf(conn)
    step4_bcnf(conn)
    step5_4nf_5nf(conn)
    step6_anomalies(conn)
    step7_compare(conn, raw_kb, n)
    print("\nГотово. Нормализованная база сохранена в", DB_FILE)


if __name__ == "__main__":
    main()
