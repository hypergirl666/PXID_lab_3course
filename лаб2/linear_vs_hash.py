from data_generator import generate_anime_dataset
import random
import time
import sys


def linear_search(dataset, target_id):
    """Метод A: линейный поиск по anime_id."""
    for record in dataset:
        if record["anime_id"] == target_id:
            return record
    return None


def build_hash_table(dataset):
    """Метод B: построение хэш-таблицы (словаря)."""
    return {record["anime_id"]: record for record in dataset}


def hash_search(hash_table, target_id):
    """Метод B: поиск через хэш-таблицу."""
    return hash_table.get(target_id)


def run_experiment(sizes, num_queries=10_000):
    """Запускает эксперимент для заданных размеров массива."""
    results = []
    for n in sizes:
        print(f"\n=== Размер массива: {n} записей ===")
        dataset = generate_anime_dataset(n)

        # Собираем существующие ID для запросов
        existing_ids = [rec["anime_id"] for rec in dataset]
        query_ids = [random.choice(existing_ids) for _ in range(num_queries)]

        # --- Метод A: линейный поиск ---
        start = time.perf_counter()
        for qid in query_ids:
            linear_search(dataset, qid)
        linear_time = time.perf_counter() - start

        # --- Метод B: хэш-таблица ---
        start = time.perf_counter()
        hash_table = build_hash_table(dataset)
        build_time = time.perf_counter() - start

        start = time.perf_counter()
        for qid in query_ids:
            hash_search(hash_table, qid)
        hash_time = time.perf_counter() - start

        results.append({
            "n": n,
            "linear_time": linear_time,
            "hash_build_time": build_time,
            "hash_search_time": hash_time
        })

        print(f"  Линейный поиск:       {linear_time:.4f} сек")
        print(f"  Построение хэш-табл.: {build_time:.4f} сек")
        print(f"  Поиск через хэш-табл.: {hash_time:.4f} сек")

    return results


# Запуск эксперимента
if __name__ == "__main__":
    sizes = [10_000, 50_000, 100_000]
    results = run_experiment(sizes)