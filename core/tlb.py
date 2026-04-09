"""
tlb.py — Translation Lookaside Buffer Simulation

Simulates a fully-associative TLB cache with configurable size and LRU
eviction. Tracks hits, misses, and hit rate statistics.
"""

from collections import OrderedDict


class TLB:
    """
    Simulates a Translation Lookaside Buffer (TLB).

    Parameters
    ----------
    size : int
        Maximum number of entries the TLB can hold.
        Set to 0 to disable TLB simulation.
    """

    def __init__(self, size: int = 4):
        self.size = size
        self.entries = OrderedDict()  # VPN -> PFN, ordered by access time
        self.total_accesses = 0
        self.hits = 0
        self.misses = 0
        self.history = []  # List of dicts per access for logging

    def lookup(self, vpn: int) -> tuple:
        """
        Look up a VPN in the TLB.

        Returns (hit: bool, pfn: int or None)
        """
        if self.size == 0:
            return False, None

        self.total_accesses += 1

        if vpn in self.entries:
            self.hits += 1
            # Move to end (most recently used)
            self.entries.move_to_end(vpn)
            pfn = self.entries[vpn]
            self.history.append({
                "vpn": vpn, "result": "HIT", "pfn": pfn,
                "hit_rate": self.hit_rate
            })
            return True, pfn
        else:
            self.misses += 1
            self.history.append({
                "vpn": vpn, "result": "MISS", "pfn": None,
                "hit_rate": self.hit_rate
            })
            return False, None

    def update(self, vpn: int, pfn: int):
        """Add or update a TLB entry. Evicts LRU entry if full."""
        if self.size == 0:
            return

        if vpn in self.entries:
            # Update existing
            self.entries.move_to_end(vpn)
            self.entries[vpn] = pfn
        else:
            # Evict LRU if full
            if len(self.entries) >= self.size:
                self.entries.popitem(last=False)  # Remove oldest
            self.entries[vpn] = pfn

    def invalidate(self, vpn: int):
        """Remove a specific entry from the TLB."""
        if vpn in self.entries:
            del self.entries[vpn]

    def flush(self):
        """Invalidate all TLB entries (simulates context switch)."""
        self.entries.clear()

    @property
    def hit_rate(self) -> float:
        """Return TLB hit rate as a percentage."""
        if self.total_accesses == 0:
            return 0.0
        return (self.hits / self.total_accesses) * 100

    def get_entries_list(self) -> list:
        """Return current TLB entries as a list of dicts for display."""
        result = []
        for i, (vpn, pfn) in enumerate(self.entries.items()):
            result.append({"Slot": i, "VPN": vpn, "PFN": pfn})
        return result

    def reset(self):
        """Reset all TLB state and statistics."""
        self.entries = OrderedDict()
        self.total_accesses = 0
        self.hits = 0
        self.misses = 0
        self.history = []

    def get_stats(self) -> dict:
        """Return TLB statistics as a dict."""
        return {
            "total_accesses": self.total_accesses,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": self.hit_rate,
            "entries_used": len(self.entries),
            "capacity": self.size,
        }
