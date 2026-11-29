"""
comms.py - Module E: Radio intelligence (KMP pattern matching, Levenshtein edit distance, Huffman coding).

Algorithms:
1. Knuth-Morris-Pratt (KMP) Overlapping Pattern Matching:
   - Time Complexity: O(|T| + |P|), immune to near-miss backtracking traps (Trap 49).
2. Levenshtein Edit Distance (2-row rolling DP):
   - Time Complexity: O(|A| * |B|), Space Complexity: O(min(|A|, |B|)).
3. Huffman Coding (Greedy Prefix-Free Compression):
   - Builds optimal binary prefix-free code tree using min-heap.
   - Time Complexity: O(|T| + K log K), where K is alphabet size.
"""

from collections import Counter
import heapq
import math
from typing import List, Dict, Any, Tuple, Optional


class HuffmanNode:
    """Binary tree node for Huffman prefix coding."""
    def __init__(self, freq: int, symbol: Optional[str] = None,
                 left: Optional["HuffmanNode"] = None,
                 right: Optional["HuffmanNode"] = None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right


def build_kmp_lps(pattern: str) -> List[int]:
    """Computes Longest Proper Prefix which is also Suffix (LPS) array for KMP."""
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1
    return lps


def count_pattern_occurrences(text: str, pattern: str) -> int:
    """
    Counts total occurrences of pattern in text (overlaps included) using
    the Knuth-Morris-Pratt (KMP) algorithm in O(|T| + |P|) worst-case time.
    """
    if not text or not pattern or len(pattern) > len(text):
        return 0

    n, m = len(text), len(pattern)
    lps = build_kmp_lps(pattern)

    count = 0
    i = 0  # index for text
    j = 0  # index for pattern
    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                count += 1
                j = lps[j - 1]  # allow overlapping matches
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1

    return count


def levenshtein_distance(s1: str, s2: str) -> int:
    """
    Computes exact Levenshtein edit distance between strings s1 and s2 using
    an O(min(m, n)) space rolling table.
    """
    if s1 == s2:
        return 0
    if not s1:
        return len(s2)
    if not s2:
        return len(s1)

    if len(s1) > len(s2):
        s1, s2 = s2, s1

    m = len(s1)
    prev = list(range(m + 1))

    for j, c2 in enumerate(s2):
        curr = [j + 1] * (m + 1)
        for i, c1 in enumerate(s1):
            cost = 0 if c1 == c2 else 1
            curr[i + 1] = min(
                curr[i] + 1,       # insertion
                prev[i + 1] + 1,   # deletion
                prev[i] + cost     # substitution
            )
        prev = curr

    return prev[m]


def build_huffman_tree(text: str) -> Tuple[Optional[HuffmanNode], Dict[str, str]]:
    """
    Builds an optimal prefix-free Huffman tree and codebook from text.
    Returns (root_node, codebook_dict).
    """
    if not text:
        return None, {}

    freqs = Counter(text)
    if len(freqs) == 1:
        sym, cnt = next(iter(freqs.items()))
        node = HuffmanNode(cnt, symbol=sym)
        return node, {sym: "0"}

    # Tie-breaker counter prevents HuffmanNode comparisons when frequencies tie
    heap: List[Tuple[int, int, HuffmanNode]] = []
    uid = 0
    for sym, cnt in sorted(freqs.items()):
        heapq.heappush(heap, (cnt, uid, HuffmanNode(cnt, symbol=sym)))
        uid += 1

    while len(heap) > 1:
        f1, _, n1 = heapq.heappop(heap)
        f2, _, n2 = heapq.heappop(heap)
        merged = HuffmanNode(f1 + f2, left=n1, right=n2)
        heapq.heappush(heap, (f1 + f2, uid, merged))
        uid += 1

    root = heap[0][2]
    codebook: Dict[str, str] = {}

    # Iterative stack traversal to extract bit codes safely
    stack: List[Tuple[HuffmanNode, str]] = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if node.symbol is not None:
            codebook[node.symbol] = prefix or "0"
        else:
            if node.right is not None:
                stack.append((node.right, prefix + "1"))
            if node.left is not None:
                stack.append((node.left, prefix + "0"))

    return root, codebook


def huffman_encode(text: str, codebook: Dict[str, str]) -> str:
    """Encodes text into a bitstring using the supplied Huffman codebook."""
    if not text:
        return ""
    return "".join(codebook[ch] for ch in text)


def huffman_decode(bitstring: str, root: Optional[HuffmanNode]) -> str:
    """Decodes a Huffman-encoded bitstring back to the original string."""
    if not bitstring or root is None:
        return ""
    if root.symbol is not None:
        return root.symbol * len(bitstring)

    decoded: List[str] = []
    curr = root
    for bit in bitstring:
        curr = curr.left if bit == "0" else curr.right
        if curr is None:
            raise ValueError("Invalid bitstring for Huffman tree")
        if curr.symbol is not None:
            decoded.append(curr.symbol)
            curr = root
    if curr is not root:
        raise ValueError("Truncated Huffman bitstring")
    return "".join(decoded)


def analyze_huffman_compression(text: str) -> Dict[str, Any]:
    """
    Computes Huffman encoding metrics for a radio log without storing the entire
    bitstring in memory when logs are large.
    """
    if not text:
        return {
            "alphabet_size": 0,
            "original_bits_ascii": 0,
            "fixed_width_bits": 0,
            "huffman_bits": 0,
            "avg_bits_per_symbol": 0.0,
            "compression_ratio_vs_ascii": 1.0,
            "codebook_sample": {}
        }

    freqs = Counter(text)
    _, codebook = build_huffman_tree(text)

    huffman_bits = sum(cnt * len(codebook[sym]) for sym, cnt in freqs.items())
    n = len(text)
    alphabet_size = len(freqs)
    bits_per_fixed_sym = max(1, math.ceil(math.log2(alphabet_size))) if alphabet_size > 1 else 1
    fixed_width_bits = n * bits_per_fixed_sym
    ascii_bits = n * 8

    return {
        "alphabet_size": alphabet_size,
        "original_bits_ascii": ascii_bits,
        "fixed_width_bits": fixed_width_bits,
        "huffman_bits": huffman_bits,
        "avg_bits_per_symbol": round(huffman_bits / n, 3),
        "compression_ratio_vs_ascii": round(ascii_bits / huffman_bits, 3) if huffman_bits > 0 else 1.0,
        "codebook_sample": dict(sorted(codebook.items())[:8])
    }


def analyze_radio_intelligence(
    log_parts: List[Dict[str, Any]],
    patterns: List[Dict[str, Any]],
    reports: List[Dict[str, Any]],
    edit_bound: Optional[int] = None
) -> Dict[str, Any]:
    """
    Assembles partitioned radio log, runs KMP pattern frequencies, computes Huffman
    compression metrics, and verifies report edit distances.
    """
    sorted_parts = sorted(log_parts, key=lambda p: p["part"])
    full_log = "".join(p["text"] for p in sorted_parts)

    pattern_matches = []
    for pat in sorted(patterns, key=lambda p: p["pattern_no"]):
        p_str = pat["pattern"]
        cnt = count_pattern_occurrences(full_log, p_str)
        pattern_matches.append({
            "pattern_no": pat["pattern_no"],
            "pattern": p_str,
            "length": len(p_str),
            "expected_count": pat.get("count", 0),
            "measured_count": cnt,
            "matches": cnt == pat.get("count", 0)
        })

    report_analyses = []
    for rep in reports:
        ra = rep["report_a"]
        rb = rep["report_b"]
        dist = levenshtein_distance(ra, rb)
        entry = {
            "report_a_len": len(ra),
            "report_b_len": len(rb),
            "edit_distance": dist
        }
        if edit_bound is not None:
            entry["edit_bound"] = edit_bound
            entry["within_bound"] = dist <= edit_bound
        report_analyses.append(entry)

    huffman_stats = analyze_huffman_compression(full_log)

    return {
        "log_length": len(full_log),
        "num_parts": len(sorted_parts),
        "patterns": pattern_matches,
        "reports": report_analyses,
        "huffman": huffman_stats
    }
