import os


def components(P, gadj):
    """Split vertex-bitmask P into connected components of G (gadj)."""
    comps = []
    rem = P
    while rem:
        v = (rem & -rem).bit_length() - 1
        seen = 1 << v
        frontier = seen
        while frontier:
            newf = 0
            f = frontier
            while f:
                u = (f & -f).bit_length() - 1
                newf |= gadj[u]
                f &= f - 1
            frontier = newf & P & ~seen
            seen |= frontier
        comps.append(seen)
        rem &= ~seen
    return comps


def reduce_mis(P, gadj):
    """Apply isolated- and degree-1-vertex reductions for MIS.

    Returns (count_forced_into_MIS, residual_bitmask)."""
    added = 0
    changed = True
    while changed:
        changed = False
        q = P
        while q:
            v = (q & -q).bit_length() - 1
            bit = 1 << v
            nb = gadj[v] & P
            d = nb.bit_count()
            if d == 0:
                added += 1
                P &= ~bit
                q &= ~bit
                changed = True
            elif d == 1:
                added += 1
                P &= ~(bit | nb)
                q &= ~(bit | nb)
                changed = True
            else:
                q &= ~bit
    return added, P


def greedy_clique(P, cadj):
    """Greedy maximal clique size: repeatedly add the highest-degree vertex."""
    size = 0
    cur = P
    while cur:
        best_v = -1
        best_d = -1
        q = cur
        while q:
            v = (q & -q).bit_length() - 1
            d = (cadj[v] & cur).bit_count()
            if d > best_d:
                best_d = d
                best_v = v
            q &= q - 1
        size += 1
        cur &= cadj[best_v]
    return size


def max_clique(cand, cadj):
    """Maximum clique size on complement adjacency cadj restricted to cand."""
    best = greedy_clique(cand, cadj)

    def expand(P, size):
        nonlocal best
        # greedy colouring: produce order + colour bound
        order = []
        colarr = []
        uncolored = P
        c = 0
        while uncolored:
            c += 1
            qq = uncolored
            while qq:
                v = (qq & -qq).bit_length() - 1
                bit = 1 << v
                order.append(v)
                colarr.append(c)
                qq &= ~cadj[v]
                qq &= ~bit
                uncolored &= ~bit
        for i in range(len(order) - 1, -1, -1):
            if size + colarr[i] <= best:
                return
            v = order[i]
            bit = 1 << v
            newP = P & cadj[v]
            if newP:
                expand(newP, size + 1)
            elif size + 1 > best:
                best = size + 1
            P &= ~bit

    expand(cand, 0)
    return best


def mis_graph(n, gadj):
    """Maximum independent set size of G given adjacency bitmasks gadj."""
    full = (1 << n) - 1
    added, P = reduce_mis(full, gadj)
    total = added
    for comp in components(P, gadj):
        # complement adjacency restricted to the component
        cadj = [0] * n
        cv = comp
        while cv:
            v = (cv & -cv).bit_length() - 1
            cadj[v] = comp & ~gadj[v] & ~(1 << v)
            cv &= cv - 1
        total += max_clique(comp, cadj)
    return total


def solve(tokens, pos):
    n = tokens[pos]
    m = tokens[pos + 1]
    pos += 2
    gadj = [0] * n
    for _ in range(m):
        u = tokens[pos]
        v = tokens[pos + 1]
        pos += 2
        gadj[u] |= 1 << v
        gadj[v] |= 1 << u
    mis = mis_graph(n, gadj)
    return n - mis, pos


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        return
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    tokens = [int(x) for x in data.split()]
    pos = 0
    t = tokens[pos]
    pos += 1
    out = []
    for _ in range(t):
        ans, pos = solve(tokens, pos)
        out.append(ans)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(map(str, out)) + "\n")


if __name__ == "__main__":
    main()
