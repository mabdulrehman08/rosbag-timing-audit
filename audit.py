"""Audit receive-time coverage in one ROS 2 SQLite bag segment."""
import argparse
from bisect import bisect_left
from contextlib import closing
import json
from pathlib import Path
import sqlite3


def audit(path, reference, stream, tolerance_ns):
    if reference == stream or tolerance_ns < 0:
        raise ValueError("Use distinct topics and a nonnegative tolerance.")
    query = """
        SELECT messages.timestamp FROM messages
        JOIN topics ON messages.topic_id = topics.id
        WHERE topics.name = ? ORDER BY messages.timestamp
    """
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        timestamps = {
            topic: [row[0] for row in db.execute(query, (topic,))]
            for topic in (reference, stream)
        }

    frames, samples = timestamps[reference], timestamps[stream]
    if not frames or not samples:
        missing = [topic for topic, times in timestamps.items() if not times]
        raise ValueError("Empty or absent topic(s): " + ", ".join(missing))
    offsets = []
    for frame in frames:
        index = bisect_left(samples, frame)
        neighbors = samples[max(0, index - 1):index + 1]
        offsets.append(min(abs(frame - sample) for sample in neighbors))
    largest_gap = max((b - a for a, b in zip(samples, samples[1:])), default=None)
    return {
        "reference_topic": reference,
        "sample_topic": stream,
        "tolerance_ns": tolerance_ns,
        "reference_count": len(frames),
        "sample_count": len(samples),
        "within_tolerance": sum(offset <= tolerance_ns for offset in offsets),
        "outside_tolerance_timestamps_ns": [
            frame for frame, offset in zip(frames, offsets) if offset > tolerance_ns
        ],
        "max_nearest_offset_ns": max(offsets),
        "largest_sample_gap_ns": largest_gap,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bag")
    parser.add_argument("reference")
    parser.add_argument("stream")
    parser.add_argument("--tolerance-ns", type=int, required=True)
    args = parser.parse_args()
    try:
        report = audit(args.bag, args.reference, args.stream, args.tolerance_ns)
    except (sqlite3.Error, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(bool(report["outside_tolerance_timestamps_ns"]))


if __name__ == "__main__":
    raise SystemExit(main())
