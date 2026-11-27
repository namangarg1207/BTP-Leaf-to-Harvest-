"""64-bit difference hash (Eq. 4.1) and duplicate-aware splitting."""
import numpy as np
from PIL import Image

IMG_EXT = {".jpg", ".jpeg", ".png"}


def dhash(path) -> int:
    """Shrink to 9x8 grey; each bit = pixel brighter than its right neighbour."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("L").resize((9, 8), Image.LANCZOS), dtype=np.int16)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int(np.packbits(bits).view(">u8")[0])


def hamming_to_many(h: int, arr: np.ndarray) -> np.ndarray:
    x = np.ascontiguousarray(np.bitwise_xor(arr, np.uint64(h)))
    return np.unpackbits(x.view(np.uint8).reshape(-1, 8), axis=1).sum(axis=1)


def near_duplicate_pairs(hashes, max_bits: int = 4):
    """All index pairs (i<j) whose hashes differ in <= max_bits bits."""
    arr = np.asarray(hashes, dtype=np.uint64)
    pairs = []
    for i in range(len(arr) - 1):
        d = hamming_to_many(int(arr[i]), arr[i + 1:])
        pairs += [(i, i + 1 + int(k)) for k in np.nonzero(d <= max_bits)[0]]
    return pairs


def group_ids(n: int, pairs) -> np.ndarray:
    """Union-find: connected components of the near-duplicate graph."""
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in pairs:
        parent[find(j)] = find(i)
    return np.array([find(i) for i in range(n)])


def stratified_group_split(labels, groups, fractions=(0.7, 0.1, 0.2), seed=0):
    """Assign whole groups to train/val/test, stratified by class (70/10/20)."""
    names = ("train", "val", "test")
    rng = np.random.default_rng(seed)
    labels, groups = np.asarray(labels), np.asarray(groups)
    out = np.empty(len(labels), dtype=object)
    for c in np.unique(labels):
        idx = np.nonzero(labels == c)[0]
        gs, sizes = np.unique(groups[idx], return_counts=True)
        target = np.array(fractions) * sizes.sum()
        have = np.zeros(3)
        assign = {}
        for k in rng.permutation(len(gs)):
            s = int(np.argmax(target - have))
            assign[gs[k]] = s
            have[s] += sizes[k]
        for i in idx:
            out[i] = names[assign[groups[i]]]
    return out
