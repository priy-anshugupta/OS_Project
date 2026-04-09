"""
replacement.py — Page Replacement Algorithms

Implements five page replacement algorithms with a common interface:
    select_victim(frames, page_table, ref_string, current_idx) → page_to_evict

Also provides a full simulation runner that processes an entire reference
string and returns comprehensive results.
"""

from collections import OrderedDict


class FIFOReplacer:
    """First In, First Out — evicts the page that has been in memory the longest."""

    def __init__(self):
        self.queue = []  # Order pages entered frames

    def reset(self):
        self.queue = []

    def on_load(self, page, step):
        """Called when a page is loaded into a frame."""
        self.queue.append(page)

    def on_access(self, page, step):
        """Called on a hit (page already in memory). FIFO does nothing."""
        pass

    def select_victim(self, frames, page_table=None, ref_string=None, current_idx=None):
        """Return the page to evict — the oldest page in memory."""
        for page in self.queue:
            if page in frames:
                self.queue.remove(page)
                return page
        return frames[0]


class LRUReplacer:
    """Least Recently Used — evicts the page accessed least recently."""

    def __init__(self):
        self.access_order = OrderedDict()

    def reset(self):
        self.access_order = OrderedDict()

    def on_load(self, page, step):
        if page in self.access_order:
            self.access_order.move_to_end(page)
        else:
            self.access_order[page] = step

    def on_access(self, page, step):
        if page in self.access_order:
            self.access_order.move_to_end(page)
        self.access_order[page] = step

    def select_victim(self, frames, page_table=None, ref_string=None, current_idx=None):
        """Return the least recently used page."""
        for page in self.access_order:
            if page in frames:
                del self.access_order[page]
                return page
        return frames[0]


class OptimalReplacer:
    """Optimal (Bélády's) — evicts the page not used for the longest time in the future."""

    def __init__(self):
        pass

    def reset(self):
        pass

    def on_load(self, page, step):
        pass

    def on_access(self, page, step):
        pass

    def select_victim(self, frames, page_table=None, ref_string=None, current_idx=None):
        """Scan future references to find the page used furthest away (or never)."""
        if ref_string is None or current_idx is None:
            return frames[0]

        future = ref_string[current_idx + 1:]

        def next_use(page):
            try:
                return future.index(page)
            except ValueError:
                return float('inf')

        return max(frames, key=next_use)


class LFUReplacer:
    """Least Frequently Used — evicts the page with the lowest access count."""

    def __init__(self):
        self.freq = {}        # page -> access count
        self.load_time = {}   # page -> when loaded (for LRU tiebreaker)

    def reset(self):
        self.freq = {}
        self.load_time = {}

    def on_load(self, page, step):
        self.freq[page] = 1
        self.load_time[page] = step

    def on_access(self, page, step):
        self.freq[page] = self.freq.get(page, 0) + 1

    def select_victim(self, frames, page_table=None, ref_string=None, current_idx=None):
        """Evict the page with the lowest frequency. LRU tiebreaker."""
        victim = min(
            frames,
            key=lambda p: (self.freq.get(p, 0), self.load_time.get(p, 0))
        )
        if victim in self.freq:
            del self.freq[victim]
        if victim in self.load_time:
            del self.load_time[victim]
        return victim


def get_replacer(algorithm: str, num_frames: int = 4):
    """Factory function to get a replacer by algorithm name."""
    algo = algorithm.upper()
    if algo == "FIFO":
        return FIFOReplacer()
    elif algo == "LRU":
        return LRUReplacer()
    elif algo == "OPTIMAL":
        return OptimalReplacer()
    elif algo == "LFU":
        return LFUReplacer()
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


def run_simulation(ref_string: list, num_frames: int, algorithm: str):
    """
    Run a full page replacement simulation.

    Returns a dict with:
        - frames_over_time: list of frame snapshots (list of lists)
        - faults: list of booleans (True=fault at that step)
        - fault_count: total page faults
        - hit_count: total page hits
        - actions: list of action description strings
        - evictions: list of (step, evicted_page) tuples
        - cumulative_faults: list of running fault totals
        - frame_utilization: list of utilization percentages
    """
    replacer = get_replacer(algorithm, num_frames)
    frames = []                  # Current pages in memory
    frames_over_time = []        # Snapshot per step
    faults = []
    actions = []
    evictions = []
    cumulative_faults = []
    frame_utilization = []
    fault_count = 0

    for step, page in enumerate(ref_string):
        if page in frames:
            # --- HIT ---
            faults.append(False)
            replacer.on_access(page, step)
            actions.append(f"Page {page} → HIT (already in Frame {frames.index(page)})")
        else:
            # --- FAULT ---
            faults.append(True)
            fault_count += 1

            if len(frames) < num_frames:
                # Free frame available
                frames.append(page)
                replacer.on_load(page, step)
                actions.append(f"Page {page} → FAULT — loaded into Frame {len(frames) - 1} (free)")
            else:
                # Must evict
                victim = replacer.select_victim(
                    list(frames), ref_string=ref_string, current_idx=step
                )
                victim_frame = frames.index(victim)
                frames[victim_frame] = page
                evictions.append((step, victim))
                replacer.on_load(page, step)
                actions.append(
                    f"Page {page} → FAULT — evicted Page {victim} from Frame {victim_frame} ({algorithm})"
                )

        # Snapshot current frame state
        snapshot = list(frames) + [None] * (num_frames - len(frames))
        frames_over_time.append(snapshot)
        cumulative_faults.append(fault_count)
        frame_utilization.append(len(frames) / num_frames * 100)

    return {
        "frames_over_time": frames_over_time,
        "faults": faults,
        "fault_count": fault_count,
        "hit_count": len(ref_string) - fault_count,
        "actions": actions,
        "evictions": evictions,
        "cumulative_faults": cumulative_faults,
        "frame_utilization": frame_utilization,
        "ref_string": ref_string,
        "num_frames": num_frames,
        "algorithm": algorithm,
    }
