"""
dispatch.py - Module D: Incident alarms, priority queue dispatch simulation.

Simulates incident dispatching over monotonic timeline ticks using event-jumping
so complexity is strictly O(A log A) regardless of sparse/large tick numbers.
Higher priority dispatched first (priorities 1..10, 10 is most critical).
Ties broken by arrival order (FIFO).
"""

import heapq
from typing import List, Dict, Any


def simulate_alarm_dispatch(
    incidents: List[Dict[str, Any]],
    service_rate_per_tick: int = 2
) -> Dict[str, Any]:
    """
    Simulates priority queue dispatch across all arriving incidents.
    service_rate_per_tick: positive integer number of alarms processed per tick.
    """
    if service_rate_per_tick <= 0:
        raise ValueError(f"service_rate_per_tick must be >= 1, got {service_rate_per_tick}")

    if not incidents:
        return {
            "total_alarms": 0,
            "dispatched_count": 0,
            "max_queue_depth": 0,
            "average_latency": 0.0,
            "dispatch_sequence": []
        }

    # Group incidents by arrival tick
    grouped_by_tick: Dict[int, List[Dict[str, Any]]] = {}
    for inc in incidents:
        t = inc["tick"]
        if t not in grouped_by_tick:
            grouped_by_tick[t] = []
        grouped_by_tick[t].append(inc)

    sorted_ticks = sorted(grouped_by_tick.keys())
    num_ticks = len(sorted_ticks)
    tick_idx = 0

    # Priority queue storing (-priority, arrival_order, alarm_id, arrival_tick)
    pq: List[tuple] = []
    order_counter = 0

    dispatch_sequence = []
    total_latency = 0
    max_queue_depth = 0

    curr_tick = sorted_ticks[0]
    while tick_idx < num_ticks or pq:
        # Event jump when queue is empty and next arrival is in the future
        if not pq and tick_idx < num_ticks and curr_tick < sorted_ticks[tick_idx]:
            curr_tick = sorted_ticks[tick_idx]

        # Enqueue all arrivals at or before curr_tick
        while tick_idx < num_ticks and sorted_ticks[tick_idx] <= curr_tick:
            t_arr = sorted_ticks[tick_idx]
            for inc in grouped_by_tick[t_arr]:
                order_counter += 1
                heapq.heappush(pq, (-inc["priority"], order_counter, inc["alarm_id"], t_arr))
            tick_idx += 1

        if len(pq) > max_queue_depth:
            max_queue_depth = len(pq)

        # Dispatch up to service_rate_per_tick
        dispatched_in_tick = 0
        while pq and dispatched_in_tick < service_rate_per_tick:
            neg_p, _, a_id, arr_tick = heapq.heappop(pq)
            lat = curr_tick - arr_tick
            total_latency += lat
            dispatch_sequence.append({
                "alarm_id": a_id,
                "priority": -neg_p,
                "arrival_tick": arr_tick,
                "dispatch_tick": curr_tick,
                "latency": lat
            })
            dispatched_in_tick += 1

        curr_tick += 1

    avg_latency = total_latency / len(dispatch_sequence) if dispatch_sequence else 0.0

    return {
        "total_alarms": len(incidents),
        "dispatched_count": len(dispatch_sequence),
        "max_queue_depth": max_queue_depth,
        "average_latency": round(avg_latency, 2),
        "dispatch_sequence": dispatch_sequence
    }
