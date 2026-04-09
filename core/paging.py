"""
paging.py — Page Table & Virtual-to-Physical Address Translation

Implements the PageTable class that manages the mapping from virtual page
numbers (VPN) to physical frame numbers (PFN), tracks per-entry metadata
(valid, dirty, reference bits, counters), and performs address translation
with full bit decomposition.
"""

import math
import pandas as pd


class PageTableEntry:
    """Represents a single entry in the page table."""

    def __init__(self):
        self.valid = False          # Is this page currently in physical memory?
        self.frame_number = -1      # Physical frame number (PFN), -1 if not loaded
        self.dirty = False          # Has the page been modified?
        self.referenced = False     # Has the page been accessed recently?
        self.access_count = 0       # Total number of accesses (LFU)
        self.load_time = -1         # Step when this page was loaded into memory (FIFO)
        self.last_access_time = -1  # Step of most recent access (LRU)

    def to_dict(self, vpn):
        return {
            "VPN": vpn,
            "Valid": "✅" if self.valid else "❌",
            "Frame (PFN)": self.frame_number if self.valid else "—",
            "Dirty": "🟡" if self.dirty else "⚪",
            "Referenced": "🔵" if self.referenced else "⚪",
            "Access Count": self.access_count,
            "Load Time": self.load_time if self.load_time >= 0 else "—",
            "Last Access": self.last_access_time if self.last_access_time >= 0 else "—",
        }


class TranslationResult:
    """Result of translating a virtual address."""

    def __init__(self):
        self.virtual_address = 0
        self.vpn = 0
        self.offset = 0
        self.vpn_bits = ""
        self.offset_bits = ""
        self.full_binary = ""
        self.frame_number = -1
        self.physical_address = -1
        self.physical_binary = ""
        self.tlb_hit = False
        self.page_fault = False
        self.valid = False
        self.action = ""


class PageTable:
    """
    Simulates a page table for virtual-to-physical address translation.

    Parameters
    ----------
    num_pages : int
        Total number of virtual pages.
    num_frames : int
        Total number of physical frames available.
    page_size : int
        Size of each page/frame in bytes (must be power of 2).
    """

    def __init__(self, num_pages: int, num_frames: int, page_size: int):
        self.num_pages = num_pages
        self.num_frames = num_frames
        self.page_size = page_size
        self.offset_bits = int(math.log2(page_size))
        self.entries = {vpn: PageTableEntry() for vpn in range(num_pages)}

    def translate(self, virtual_address: int, address_bits: int = 16) -> TranslationResult:
        """
        Translate a virtual address to its components (VPN, offset).
        Does NOT check TLB or trigger page faults — those are handled
        by the simulation engine.
        """
        result = TranslationResult()
        result.virtual_address = virtual_address

        # Split address
        result.offset = virtual_address % self.page_size
        result.vpn = virtual_address // self.page_size

        # Binary representations
        result.full_binary = format(virtual_address, f'0{address_bits}b')
        vpn_bit_count = address_bits - self.offset_bits
        result.vpn_bits = result.full_binary[:vpn_bit_count]
        result.offset_bits = result.full_binary[vpn_bit_count:]

        # Check page table
        if result.vpn in self.entries and self.entries[result.vpn].valid:
            entry = self.entries[result.vpn]
            result.frame_number = entry.frame_number
            result.physical_address = (entry.frame_number * self.page_size) + result.offset
            result.physical_binary = format(result.physical_address, f'0{address_bits}b')
            result.valid = True
            result.page_fault = False
        else:
            result.page_fault = True
            result.valid = False

        return result

    def load_page(self, vpn: int, frame_number: int, step: int):
        """Load a page into a physical frame."""
        entry = self.entries[vpn]
        entry.valid = True
        entry.frame_number = frame_number
        entry.dirty = False
        entry.referenced = True
        entry.access_count = 1
        entry.load_time = step
        entry.last_access_time = step

    def access_page(self, vpn: int, step: int):
        """Record an access to a page already in memory."""
        entry = self.entries[vpn]
        entry.referenced = True
        entry.access_count += 1
        entry.last_access_time = step

    def evict_page(self, vpn: int):
        """Remove a page from physical memory."""
        entry = self.entries[vpn]
        was_dirty = entry.dirty
        entry.valid = False
        entry.frame_number = -1
        entry.dirty = False
        entry.referenced = False
        return was_dirty

    def get_table_dataframe(self, highlight_vpn: int = -1) -> pd.DataFrame:
        """Return the page table as a DataFrame for display."""
        rows = []
        for vpn in sorted(self.entries.keys()):
            rows.append(self.entries[vpn].to_dict(vpn))
        df = pd.DataFrame(rows)
        return df

    def get_loaded_pages(self) -> dict:
        """Return a dict mapping VPN -> frame_number for all valid pages."""
        return {
            vpn: entry.frame_number
            for vpn, entry in self.entries.items()
            if entry.valid
        }

    def reset(self):
        """Reset all page table entries."""
        self.entries = {vpn: PageTableEntry() for vpn in range(self.num_pages)}
