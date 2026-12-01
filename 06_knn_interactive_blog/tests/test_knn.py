import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from knn_demo import FRUIT_DATA, knn_predict


class TestKNN(unittest.TestCase):
    def test_apple_like_point(self):
        label, neighbors = knn_predict(FRUIT_DATA, 3, 8, 3)
        self.assertEqual(label, "Apple")
        self.assertEqual(len(neighbors), 3)

    def test_banana_like_point(self):
        label, neighbors = knn_predict(FRUIT_DATA, 9, 2, 3)
        self.assertEqual(label, "Banana")
        self.assertEqual(len(neighbors), 3)

    def test_rejects_invalid_k(self):
        with self.assertRaises(ValueError):
            knn_predict(FRUIT_DATA, 5, 5, 0)
        with self.assertRaises(ValueError):
            knn_predict(FRUIT_DATA, 5, 5, len(FRUIT_DATA) + 1)

    def test_k_one_uses_closest_label(self):
        label, neighbors = knn_predict(FRUIT_DATA, 2, 8, 1)
        self.assertEqual(label, "Apple")
        self.assertEqual(neighbors[0][2], "Apple")


if __name__ == "__main__":
    unittest.main()
