# P4
def merge_intervals(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result

def free_slots(meetings, day_start, day_end):
    if day_start >= day_end:
        return []
    slots = []
    cursor = day_start
    for start, end in merge_intervals(meetings):
        if end <= day_start:
            continue
        if start >= day_end:
            break
        if start > cursor:
            slots.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < day_end:
        slots.append((cursor, day_end))
    return slots
