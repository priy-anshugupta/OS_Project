"""
generators.py — Reference String Generators & Presets

Provides random reference string generation and preset reference strings
for testing different algorithmic behaviors.
"""

import random


# ─── Preset Reference Strings ────────────────────────────────────────────────

PRESETS = {
    "Classic FIFO Test": {
        "string": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2],
        "frames": 3,
        "description": "Standard FIFO test case. Expected: 9 page faults with FIFO & 3 frames.",
    },
    "Belady's Anomaly Demo": {
        "string": [3, 2, 1, 0, 3, 2, 4, 3, 2, 1, 0, 4],
        "frames": 3,
        "description": "Shows Belady's Anomaly — FIFO produces MORE faults with 4 frames than 3!",
    },
    "LRU vs FIFO Divergence": {
        "string": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
        "frames": 4,
        "description": "LRU significantly outperforms FIFO on this reference string.",
    },
    "Loop / Thrashing Pattern": {
        "string": [1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5],
        "frames": 4,
        "description": "Circular access pattern — causes constant faults (thrashing) with fewer frames than unique pages.",
    },
    "Working Set Pattern": {
        "string": [1, 1, 2, 1, 3, 1, 2, 3, 4, 4, 4, 1],
        "frames": 3,
        "description": "Locality of reference — working set is {1, 2, 3}. Few faults once working set loads.",
    },
    "Random Stress Test": {
        "string": None,  # Will be generated
        "frames": 4,
        "description": "20 random page references (max page=8, 4 frames). Tests under load.",
    },
}


def generate_random(length: int = 20, max_page: int = 8, seed: int = None) -> list:
    """
    Generate a random reference string.

    Parameters
    ----------
    length : int
        Number of page references to generate.
    max_page : int
        Maximum page number (pages range from 0 to max_page).
    seed : int, optional
        Random seed for reproducibility.

    Returns
    -------
    list[int]
        A list of random page numbers.
    """
    if seed is not None:
        random.seed(seed)
    return [random.randint(0, max_page) for _ in range(length)]


def generate_sequential(length: int = 15, max_page: int = 7) -> list:
    """Generate a sequential reference string (0, 1, 2, ..., max_page, 0, 1, ...)."""
    return [i % (max_page + 1) for i in range(length)]


def generate_locality(length: int = 20, num_pages: int = 8, locality_window: int = 3) -> list:
    """
    Generate a reference string with temporal locality.
    Pages tend to repeat within a small window.
    """
    result = []
    current_set = list(range(min(locality_window, num_pages)))
    for i in range(length):
        if random.random() < 0.7:
            # Stay in current working set
            result.append(random.choice(current_set))
        else:
            # Shift working set
            new_page = random.randint(0, num_pages - 1)
            current_set.pop(0)
            current_set.append(new_page)
            result.append(new_page)
    return result


def get_preset(name: str) -> dict:
    """Get a preset reference string configuration by name."""
    preset = PRESETS.get(name)
    if preset is None:
        return None
    if preset["string"] is None:
        # Generate random for stress test
        preset = dict(preset)
        preset["string"] = generate_random(20, 8)
    return preset


def parse_reference_string(text: str) -> list:
    """Parse a comma or space-separated string of page numbers."""
    text = text.strip()
    if not text:
        return []
    # Handle comma-separated or space-separated
    if ',' in text:
        parts = text.split(',')
    else:
        parts = text.split()
    result = []
    for part in parts:
        part = part.strip()
        if part.isdigit():
            result.append(int(part))
        elif part:
            try:
                result.append(int(part))
            except ValueError:
                continue
    return result
