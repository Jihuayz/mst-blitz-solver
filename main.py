# mst-blitz-solver — exact minimum spanning tree, fastest exact wins.
#
# Kruskal with three choices made for speed at the stated caps
# (n <= 50,000 vertices, m <= 100,000 edges, weights < 2^62):
#
#   1. Parse with map(int, data.split()): the split and the int
#      conversions run in C, which beats any hand-written byte loop
#      in Python by a wide margin at 300k tokens.
#   2. Build edges as (w, u, v) tuples via strided slices + zip, so
#      sorted() orders by weight with no key function and no
#      per-edge Python work. Equal weights need no tie-break: any
#      minimum tree has the same total.
#   3. Union-find with path halving and union by size, inlined in
#      the Kruskal loop (no function call per find), and an early
#      exit the moment n-1 edges are taken — on dense graphs that
#      skips scanning most of the sorted tail.
#
# Self-loops are harmless: find(u) == find(v), so they are skipped.
# Repeated edges are fine for the same reason. Weights and the total
# stay in Python ints, exact past 2^53 where float tricks would rot.
#
# Reads the only file in /input, writes the answer to /output/<id>.out.
# INPUT_DIR / OUTPUT_DIR override the directories for local testing.

import os


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    n = nums[0]
    # Triples start at index 2: u = nums[2::3], v = nums[3::3],
    # w = nums[4::3]. Zipping weight-first makes sorted() do the
    # whole Kruskal ordering in C.
    edges = sorted(zip(nums[4::3], nums[2::3], nums[3::3]))
    del nums

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    # Local aliases: the loop below touches these lists for every
    # edge it scans, so keep the names short and the lookups local.
    par = parent
    siz = size

    for w, u, v in edges:
        # Find with path halving, inlined for both endpoints.
        ru = u
        while par[ru] != ru:
            par[ru] = par[par[ru]]
            ru = par[ru]
        rv = v
        while par[rv] != rv:
            par[rv] = par[par[rv]]
            rv = par[rv]
        if ru == rv:
            continue
        # Union by size keeps the trees shallow.
        if siz[ru] < siz[rv]:
            ru, rv = rv, ru
        par[rv] = ru
        siz[ru] += siz[rv]
        total += w
        taken += 1
        if taken == need:
            break

    # One vertex needs no edges and is connected: total 0, taken 0.
    answer = total if taken == need else -1
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(f"{answer}\n")


if __name__ == "__main__":
    main()
