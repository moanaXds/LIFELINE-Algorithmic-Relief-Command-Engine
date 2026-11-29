"""
geometry_math.py - Module I: Nearest Sites (Closest Pair) and Checksums (Karatsuba Multiplication).

Algorithms:
1. Closest Pair of Points (Divide & Conquer):
   - Computes minimum distance pair among relief site coordinates in O(n log n) time.
   - Supports both Euclidean and Manhattan distance metrics.
   - Includes brute-force O(n^2) reference helper for small base cases and tests.
2. Karatsuba Large Integer Multiplication (Divide & Conquer):
   - Multiplies arbitrary-precision non-negative integers in O(d^1.585) without
     delegating large products to built-in big-integer multiplication.
   - Base case uses single-chunk schoolbook arithmetic only for integers <= 4 digits.
"""

import math
from typing import List, Dict, Any, Tuple, Optional


def _dist(p1: Tuple[int, int, int], p2: Tuple[int, int, int], metric: str) -> float:
    dx = abs(p1[1] - p2[1])
    dy = abs(p1[2] - p2[2])
    if metric == "manhattan":
        return float(dx + dy)
    return math.hypot(dx, dy)


def closest_pair_bruteforce(
    sites: List[Dict[str, Any]],
    metric: str = "euclidean"
) -> Dict[str, Any]:
    """
    Brute-force O(n^2) closest pair of sites for n <= 3 and reference verification.
    """
    n = len(sites)
    if n < 2:
        return {"distance": float("inf"), "pair": None, "metric": metric}

    pts = [(s["site_no"], s["x"], s["y"]) for s in sites]
    best_d = float("inf")
    best_pair = None

    for i in range(n):
        for j in range(i + 1, n):
            d = _dist(pts[i], pts[j], metric)
            pair = (min(pts[i][0], pts[j][0]), max(pts[i][0], pts[j][0]))
            if d < best_d or (d == best_d and (best_pair is None or pair < best_pair)):
                best_d = d
                best_pair = pair

    return {
        "distance": round(best_d, 4) if metric == "euclidean" else int(best_d),
        "pair": best_pair,
        "metric": metric
    }


def closest_pair_of_points(
    sites: List[Dict[str, Any]],
    metric: str = "euclidean"
) -> Dict[str, Any]:
    """
    Divide-and-conquer O(n log n) closest pair of relief sites.
    pts are tuples (site_no, x, y).
    """
    n = len(sites)
    if n < 2:
        return {"distance": float("inf"), "pair": None, "metric": metric}

    pts = [(s["site_no"], s["x"], s["y"]) for s in sites]
    px = sorted(pts, key=lambda p: (p[1], p[2], p[0]))
    py = sorted(pts, key=lambda p: (p[2], p[1], p[0]))

    def rec(ax: List[Tuple[int, int, int]], ay: List[Tuple[int, int, int]]) -> Tuple[float, Optional[Tuple[int, int]]]:
        m = len(ax)
        if m <= 3:
            best_d = float("inf")
            best_p = None
            for i in range(m):
                for j in range(i + 1, m):
                    d = _dist(ax[i], ax[j], metric)
                    pair = (min(ax[i][0], ax[j][0]), max(ax[i][0], ax[j][0]))
                    if d < best_d or (d == best_d and (best_p is None or pair < best_p)):
                        best_d = d
                        best_p = pair
            return best_d, best_p

        mid = m // 2
        mid_pt = ax[mid]
        lx = ax[:mid]
        rx = ax[mid:]
        left_ids = {p[0] for p in lx}

        ly = []
        ry = []
        for p in ay:
            if p[0] in left_ids:
                ly.append(p)
            else:
                ry.append(p)

        dl, pl = rec(lx, ly)
        dr, pr = rec(rx, ry)

        if dl < dr or (dl == dr and pl is not None and (pr is None or pl < pr)):
            d, best_p = dl, pl
        else:
            d, best_p = dr, pr

        # Strip within horizontal distance d of mid_x
        strip = [p for p in ay if abs(p[1] - mid_pt[1]) <= d]
        slen = len(strip)
        for i in range(slen):
            for j in range(i + 1, slen):
                if strip[j][2] - strip[i][2] > d:
                    break
                cand_d = _dist(strip[i], strip[j], metric)
                pair = (min(strip[i][0], strip[j][0]), max(strip[i][0], strip[j][0]))
                if cand_d < d or (cand_d == d and (best_p is None or pair < best_p)):
                    d = cand_d
                    best_p = pair

        return d, best_p

    best_dist, best_pair = rec(px, py)
    return {
        "distance": round(best_dist, 4) if metric == "euclidean" else int(best_dist),
        "pair": best_pair,
        "metric": metric
    }


def karatsuba_multiply(x: int, y: int) -> int:
    """
    Multiplies two integers using the Karatsuba divide-and-conquer algorithm.
    Base case uses small <= 4-digit multiplication; large products are built
    via 3 recursive sub-problems: z0, z1, z2.
    """
    if x == 0 or y == 0:
        return 0
    sign = -1 if (x < 0) ^ (y < 0) else 1
    x_str = str(abs(x))
    y_str = str(abs(y))

    def _karatsuba_str(a_s: str, b_s: str) -> int:
        # Base case: 4 digits or fewer (product fits cleanly inside 32-bit int)
        if len(a_s) <= 4 and len(b_s) <= 4:
            return int(a_s) * int(b_s)

        n = max(len(a_s), len(b_s))
        m = n // 2

        a_pad = a_s.zfill(n)
        b_pad = b_s.zfill(n)
        split = n - m

        high1, low1 = a_pad[:split], a_pad[split:]
        high2, low2 = b_pad[:split], b_pad[split:]

        h1_val = int(high1) if high1 else 0
        l1_val = int(low1) if low1 else 0
        h2_val = int(high2) if high2 else 0
        l2_val = int(low2) if low2 else 0

        z0 = _karatsuba_str(str(l1_val), str(l2_val))
        z2 = _karatsuba_str(str(h1_val), str(h2_val))
        z1 = _karatsuba_str(str(l1_val + h1_val), str(l2_val + h2_val)) - z2 - z0

        # Power-of-10 shifts via decimal digit string shifting (no big-int mul)
        part2 = int(str(z2) + ("0" * (2 * m))) if z2 != 0 else 0
        part1 = int(str(z1) + ("0" * m)) if z1 != 0 else 0
        return part2 + part1 + z0

    return sign * _karatsuba_str(x_str, y_str)


def compute_serial_checksum_product(crates: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Builds two large integers by concatenating the first half and second half of
    sorted crate 8-digit serials, then multiplies them via Karatsuba to produce
    a deterministic inventory integrity checksum.
    """
    serials = [str(c["serial"]) for c in sorted(crates, key=lambda x: x["crate_id"]) if "serial" in c]
    if not serials:
        return {"num_serials": 0, "left_digits": 0, "right_digits": 0, "checksum_mod_10e9": 0}
    if len(serials) == 1:
        val = int(serials[0])
        prod = karatsuba_multiply(val, val)
        return {
            "num_serials": 1,
            "left_digits": len(serials[0]),
            "right_digits": len(serials[0]),
            "checksum_mod_10e9": prod % 1_000_000_007
        }

    # Cap concatenation length at 64 serials (512 digits per operand) to keep checksums fast
    # across Tier L/X (up to 3,000 crates) while exercising deep Karatsuba recursion.
    sample = serials[:128]
    mid = len(sample) // 2
    left_int = int("".join(sample[:mid]))
    right_int = int("".join(sample[mid:]))
    prod = karatsuba_multiply(left_int, right_int)
    return {
        "num_serials": len(serials),
        "left_digits": len(str(left_int)),
        "right_digits": len(str(right_int)),
        "checksum_mod_10e9": prod % 1_000_000_007
    }
