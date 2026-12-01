"""Beginner-friendly K-Nearest Neighbors classification example.

Runs with the Python standard library only:
    python knn_demo.py
"""
from collections import Counter
from math import hypot

# Teaching examples: (label, sweetness, crunchiness). Values range from 1 to 10.
FRUIT_DATA = [
    ("Apple", 2, 8), ("Apple", 3, 9), ("Apple", 4, 7),
    ("Apple", 2, 7), ("Apple", 4, 9),
    ("Banana", 8, 2), ("Banana", 9, 3), ("Banana", 10, 2),
    ("Banana", 8, 3), ("Banana", 9, 1),
    ("Orange", 7, 6), ("Orange", 6, 5), ("Orange", 8, 5),
    ("Orange", 7, 7), ("Orange", 6, 7),
]


def knn_predict(data, sweetness, crunchiness, k=3):
    """Return (predicted_label, nearest_neighbors) for a fruit query."""
    if not isinstance(k, int) or k < 1 or k > len(data):
        raise ValueError(f"k must be an integer between 1 and {len(data)}")
    if not data:
        raise ValueError("training data cannot be empty")
    ranked = []
    for index, row in enumerate(data):
        label, sweet, crunch = row
        distance = hypot(sweetness - sweet, crunchiness - crunch)
        ranked.append((distance, index, label, sweet, crunch))
    ranked.sort(key=lambda item: (item[0], item[1]))
    neighbors = ranked[:k]
    votes = Counter(row[2] for row in neighbors)
    # In a tie, prefer the tied class whose closest member is nearer.
    first_seen = {}
    for distance, _, label, _, _ in neighbors:
        first_seen.setdefault(label, distance)
    prediction = sorted(votes, key=lambda label: (-votes[label], first_seen[label]))[0]
    return prediction, neighbors


def main():
    sweetness, crunchiness, k = 7, 6, 3
    prediction, neighbors = knn_predict(FRUIT_DATA, sweetness, crunchiness, k)
    print("K-Nearest Neighbors: Fruit Classifier")
    print(f"Mystery fruit: sweetness={sweetness}, crunchiness={crunchiness}, k={k}")
    print(f"Predicted class: {prediction}")
    print("Nearest neighbors:")
    for rank, (distance, _, label, sweet, crunch) in enumerate(neighbors, start=1):
        print(f"  {rank}. {label:7} sweetness={sweet}, crunchiness={crunch}, distance={distance:.2f}")
    print("\nTeaching example only: fruit feature values are illustrative, not scientific measurements.")


if __name__ == "__main__":
    main()
