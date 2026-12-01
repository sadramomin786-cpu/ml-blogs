"""Optional, runnable NumPy examples accompanying NumPy Lab.

Requirements: Python 3.9+ and NumPy (`python -m pip install numpy`).
This script is separate from the static website, which does not require Python packages.
"""

try:
    import numpy as np
except ImportError as exc:
    raise SystemExit(
        "NumPy is not installed. Install it with: python -m pip install numpy"
    ) from exc


def main() -> None:
    scores = np.array([82, 94, 77, 89])
    print("Scores:", scores)
    print("Add 5:", scores + 5)
    print("Mean score:", scores.mean())
    print("Highest score:", scores.max())
    print("First two scores:", scores[:2])
    print("Sorted scores:", np.sort(scores))


if __name__ == "__main__":
    main()
