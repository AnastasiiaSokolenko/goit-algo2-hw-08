import random
import time
from collections import OrderedDict


# LRU-кеш клас з використанням OrderedDict()
class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)


# Функції БЕЗ кешу

def range_sum_no_cache(array, left, right):
    """Return sum of array[left : right + 1] without caching."""
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    """Update array[index] without cache handling."""
    array[index] = value


# Функції З LRU-кешем

CACHE_CAPACITY = 1000
lru_cache = LRUCache(CACHE_CAPACITY)


def range_sum_with_cache(array, left, right):
    """
    Return sum of array[left : right + 1] using LRU cache.
    Cache key: (left, right)
    """
    key = (left, right)
    cached_value = lru_cache.get(key)

    if cached_value != -1:
        return cached_value

    result = sum(array[left:right + 1])
    lru_cache.put(key, result)
    return result


def update_with_cache(array, index, value):
    """
    Update array[index] and invalidate all cached ranges
    that contain this index.
    """
    array[index] = value

    keys_to_delete = []
    for (l, r) in lru_cache.cache.keys():
        if l <= index <= r:
            keys_to_delete.append((l, r))

    for key in keys_to_delete:
        del lru_cache.cache[key]


# Генератор запитів (згідно з умовою завдання)

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


# Запуск тестування та вимірювання часу
def run_test():
    n = 100_000
    q = 50_000

    array_original = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # ---------- Без кешу ----------
    array = array_original.copy()
    start = time.perf_counter()

    for query in queries:
        if query[0] == "Range":
            _, l, r = query
            range_sum_no_cache(array, l, r)
        else:
            _, idx, val = query
            update_no_cache(array, idx, val)

    time_no_cache = time.perf_counter() - start

    # ---------- З кешем ----------
    array = array_original.copy()
    lru_cache.cache.clear()

    start = time.perf_counter()

    for query in queries:
        if query[0] == "Range":
            _, l, r = query
            range_sum_with_cache(array, l, r)
        else:
            _, idx, val = query
            update_with_cache(array, idx, val)

    time_with_cache = time.perf_counter() - start

    speedup = time_no_cache / time_with_cache

    print(f"Без кешу : {time_no_cache:.2f} c")
    print(f"LRU-кеш  : {time_with_cache:.2f} c  (прискорення ×{speedup:.1f})")


if __name__ == "__main__":
    run_test()

# Output:
# Без кешу : 8.22 c
# LRU-кеш  : 2.96 c  (прискорення ×2.8)