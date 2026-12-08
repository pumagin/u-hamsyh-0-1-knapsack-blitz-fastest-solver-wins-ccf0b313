"""Exact 0/1 knapsack solver for a batch of cases.

Reads the batch from the single file in MAKEFUN_INPUT_DIR (default
/input) and writes one answer per case to MAKEFUN_OUTPUT_DIR (default
/output) as <same id>.out.  Falls back to stdin/stdout when the input
directory does not exist (manual local runs).

Per case the cheapest exact method is picked from the bound the case
meets: DP over capacities, DP over values, meet in the middle, or the
trivial sum when every usable item fits.  Standard library only.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """items: list of (weight, value), all weights <= W. Returns max value."""
    dp = [0] * (W + 1)
    size = W + 1
    for w, v in items:
        # dp[c] = max(dp[c], dp[c - w] + v) for c >= w, 0/1 (copy first).
        shifted = [x + v for x in dp[:size - w]]
        dp[w:] = map(max, dp[w:], shifted)
    return dp[W]


def dp_value(items, W, total_v):
    """dp[v] = min weight achieving exactly value v. Returns max v with
    weight <= W."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    size = total_v + 1
    for w, v in items:
        shifted = [x + w for x in dp[:size - v]]
        dp[v:] = map(min, dp[v:], shifted)
    ok = [x <= W for x in dp]
    return len(ok) - 1 - ok[::-1].index(True)


def subsets(part, W):
    """All (weight, value) subset sums of part with weight <= W."""
    res = [(0, 0)]
    for w, v in part:
        res += [(a + w, b + v) for a, b in res if a + w <= W]
    return res


def meet_middle(items, W):
    """Exact meet in the middle, for n <= 30."""
    h = len(items) // 2
    left = subsets(items[:h], W)
    right = subsets(items[h:], W)
    right.sort()
    # Pareto frontier of the right half: increasing weight, strictly
    # increasing value, so bisect on weight gives the best value.
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        j = bisect_right(rw, W - w) - 1
        if j >= 0:
            s = v + rv[j]
            if s > ans:
                ans = s
    return ans


def pareto(items, W):
    """Exact sparse frontier fallback (never expected to run: every case
    meets one of the four bounds, which the methods above cover)."""
    fr = [(0, 0)]
    for w, v in items:
        add = [(a + w, b + v) for a, b in fr if a + w <= W]
        if not add:
            continue
        merged = sorted(fr + add)
        nf = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                nf.append((a, b))
        fr = nf
    return fr[-1][1] if fr else 0


def topk_filter(items, W):
    """Drop items no optimal solution needs: for each weight w at most
    W//w items of that weight can fit, and among them only the
    highest-value ones (swap any chosen item for a higher-value item of
    the same weight without changing the total weight)."""
    by_w = {}
    for w, v in items:
        if w in by_w:
            by_w[w].append(v)
        else:
            by_w[w] = [v]
    out = []
    for w, vs in by_w.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            del vs[k:]
        out.extend((w, v) for v in vs)
    return out


def solve_case(items, W, total_w, total_v):
    """items: usable (weight <= W), value > 0 only. total_w/total_v are
    the sums over items."""
    n = len(items)
    if n == 0 or total_w <= W:
        return total_v
    items = topk_filter(items, W)
    n = len(items)
    total_v = sum(v for _, v in items)
    cap_cost = n * (W + 1) if n * W <= 2000000 else None
    val_cost = n * (total_v + 1) if n * total_v <= 2000000 else None
    mitm_cost = None
    if n <= 30:
        mitm_cost = ((1 << (n // 2)) + (1 << (n - n // 2))) * 4
    if cap_cost is not None and (val_cost is None or cap_cost <= val_cost) \
            and (mitm_cost is None or cap_cost <= mitm_cost):
        return dp_capacity(items, W)
    if val_cost is not None and (mitm_cost is None or val_cost <= mitm_cost):
        return dp_value(items, W, total_v)
    if mitm_cost is not None:
        return meet_middle(items, W)
    return pareto(items, W)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        W = nums[i + 1]
        i += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n):
            w = nums[i]
            v = nums[i + 1]
            i += 2
            # Value-0 items can never raise the answer (dropping one only
            # frees weight), and items heavier than W are never usable.
            if w <= W and v > 0:
                items.append((w, v))
                total_w += w
                total_v += v
        out.append(str(solve_case(items, W, total_w, total_v)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = [nm for nm in sorted(os.listdir(in_dir))
                 if nm.endswith(".in")
                 and os.path.isfile(os.path.join(in_dir, nm))]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            result = solve(data)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"),
                      "wb") as f:
                f.write(result)
            return
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
