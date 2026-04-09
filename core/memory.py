"""
memory.py — Physical Frame Management

Manages the state of physical memory frames, tracking which pages occupy
which frames, and logging frame changes over time for visualization.
"""


class PhysicalMemory:
    """
    Manages physical memory frames.

    Parameters
    ----------
    num_frames : int
        Number of physical frames available.
    """

    def __init__(self, num_frames: int):
        self.num_frames = num_frames
        self.frames = [None] * num_frames   # frames[i] = page number or None
        self.frame_log = []                  # List of snapshots (list of lists)
        self.change_log = []                 # List of dicts describing each change

    def load_page(self, frame_index: int, page: int, step: int):
        """Load a page into a specific frame."""
        old_page = self.frames[frame_index]
        self.frames[frame_index] = page
        self.change_log.append({
            "step": step,
            "frame": frame_index,
            "action": "load",
            "page": page,
            "evicted": old_page,
        })
        self._take_snapshot(step)

    def evict_page(self, frame_index: int, step: int):
        """Evict a page from a frame."""
        evicted = self.frames[frame_index]
        self.frames[frame_index] = None
        self.change_log.append({
            "step": step,
            "frame": frame_index,
            "action": "evict",
            "page": None,
            "evicted": evicted,
        })
        return evicted

    def find_free_frame(self) -> int:
        """Return the index of a free frame, or -1 if none available."""
        for i, page in enumerate(self.frames):
            if page is None:
                return i
        return -1

    def find_page(self, page: int) -> int:
        """Return the frame index holding a given page, or -1 if not found."""
        for i, p in enumerate(self.frames):
            if p == page:
                return i
        return -1

    def get_snapshot(self) -> list:
        """Return a copy of the current frame contents."""
        return list(self.frames)

    def _take_snapshot(self, step: int):
        """Record a frame snapshot."""
        self.frame_log.append({
            "step": step,
            "frames": list(self.frames),
        })

    def get_utilization(self) -> float:
        """Return current frame utilization as a percentage."""
        occupied = sum(1 for f in self.frames if f is not None)
        return (occupied / self.num_frames) * 100 if self.num_frames > 0 else 0

    def get_occupied_count(self) -> int:
        """Return the number of occupied frames."""
        return sum(1 for f in self.frames if f is not None)

    def reset(self):
        """Reset all frame state and logs."""
        self.frames = [None] * self.num_frames
        self.frame_log = []
        self.change_log = []
