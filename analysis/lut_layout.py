"""Count logical blocks and uncompressed FP32 bytes. No storage engine required."""
from itertools import product
from math import prod

SHAPE = (128, 256, 128, 64, 32, 16)
BALANCED = (8, 8, 8, 8, 8, 2)
SLICE = (16, 1, 16, 16, 16, 1)
GIB = 2**30


def touched(start, size, block):
    assert len(start) == len(size) == len(block) == len(SHAPE)
    assert all(0 <= i < i+n <= d for i, n, d in zip(start, size, SHAPE))
    return set(product(*(range(i//b, (i+n-1)//b+1)
                         for i, n, b in zip(start, size, block))))


def stored_blocks(base, groups, maxima):
    assert tuple(b * (2**maxima[g]) * t for b, g, t in zip(base, groups, BALANCED)) == SHAPE
    return sum(prod(b << levels[g] for b, g in zip(base, groups))
               for levels in product(*(range(m+1) for m in maxima)))


if __name__ == "__main__":
    assert prod(SHAPE)*4 == 512*GIB
    for block in (BALANCED, SLICE):
        assert prod(block)*4 == 256*1024
        print("Block", block)
        for size in (SLICE, BALANCED):
            first = touched((0,)*6, size, block)
            second = touched((0, 1, 0, 0, 0, 0), size, block)
            print("  window", size, "cold blocks", len(first), "new after shift", len(second-first))
    independent = stored_blocks((1,)*6, range(6), (4,5,4,3,2,3))
    angular = stored_blocks((16,4,2,1,4,8), (0,1,1,1,0,0), (0,3))
    assert independent == 95355225 and angular == 2396160
    for count in (2**21, independent, angular):
        print(count, "blocks,", count*prod(BALANCED)*4/GIB, "GiB")
