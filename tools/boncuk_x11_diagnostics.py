"""On-demand process-local runtime sampling for X11; no logging or network."""
import os
import time


def point(ticks):
    import resource
    return (time.monotonic(), time.process_time(),
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024, ticks)


def summary(start, end, processors):
    elapsed = end[0] - start[0]
    if elapsed <= 0 or end[1] < start[1] or end[3] < start[3]:
        raise ValueError("Invalid diagnostic interval")
    return {"seconds": elapsed,
            "cpu_percent": 100*(end[1]-start[1])/elapsed/max(1, processors),
            "peak_rss_mib": end[2]/1048576,
            "ticks_per_second": (end[3]-start[3])/elapsed}
