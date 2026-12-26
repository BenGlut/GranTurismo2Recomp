"""scene.py: which part of GT2.OVL is in memory now, read from the fourth word of the slot at 0x80010000 (NOTES.md, "Code"). Same on both discs."""
from steps import u32
NAMES = {0xAFB00010: 'race', 0x10400009: 'title', 0x8C432EA8: 'arcademenu', 0x0C0233A1: 'carprep', 0x00009021: 'gtmenu', 0xAFB10014: 'film'}
def scene(): return NAMES.get(u32(0x8001000C), 'start')
if __name__ == '__main__': print(scene())
