# ROS 2 Bag Timing Audit

Check whether camera frames have nearby companion sensor messages before exporting a recording for robot-learning dataset review. The CLI reads timestamp metadata from the open-source [rosbag2 SQLite storage format](https://github.com/ros2/rosbag2/tree/rolling/rosbag2_storage_sqlite3). It opens one completed, uncompressed SQLite segment read-only and never reads message payloads or connects to hardware.

## Try it

Use Python 3.10 or later. No dependencies beyond the standard library.

```sh
python make_fixture.py synthetic.db3
python audit.py synthetic.db3 /camera /touch --tolerance-ns 2000000
python -m unittest -v
```

The fixture has four camera timestamps and three touch timestamps. At 2 ms tolerance, three frames have a nearby sample. The frame at 66 ms misses by 34 ms. The largest touch gap is 69 ms. Exit 0 means all frames matched, exit 1 means at least one missed, and exit 2 indicates invalid inputs or a read error. Pick a tolerance appropriate for your sensors and task. A sample may match more than one frame.

Replace the fixture path and topic names with your own completed SQLite bag segment. The report uses stored receive timestamps, so transport delay, buffering, and device clock skew can still hide problems. Validate acquisition-time synchronization separately before training. For split recordings, results apply only to the segment passed in. The synthetic database contains no real captures and its empty payloads are intended only for this auditor.
