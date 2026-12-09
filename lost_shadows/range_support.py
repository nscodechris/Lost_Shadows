"""Parse a single HTTP bytes range, including Safari's bytes=0-1 probe."""
import re

def byte_range(header, size):
    match = re.fullmatch(r"bytes=(\d{0,20})-(\d{0,20})", header)
    if not match or size <= 0:
        raise ValueError("Invalid range")
    left, right = match.groups()
    if not left:
        if not right or int(right) <= 0:
            raise ValueError("Invalid suffix")
        return max(0, size-int(right)), size-1
    start = int(left)
    end = min(int(right), size-1) if right else size-1
    if start >= size or end < start:
        raise ValueError("Unsatisfiable range")
    return start, end
