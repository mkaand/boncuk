# OP-006 — Windows physical acceptance baseline

Date: 2026-12-16. Version: v0.1.0-alpha.10. Accepted source: af807a34df82aaa69db6ad963768b4e0b0b73f44.

Owner reported PASS for all 12 functional test groups (A01–A12), with startup confirmed separately. No failed groups remain. SmartScreen still warns because the preview is unsigned. The group-level report is not independent evidence for every subtest or DPI combination.

## Physical resource baseline

Four user-initiated measurements, 61 samples each, 12 logical processors, no sampled state change. CPU is normalized across all logical processors, and includes sampling overhead. Values are MiB.

| State | Duration (s) | CPU total (ms) | CPU (%) | WS min–max | Private min–max |
| --- | ---: | ---: | ---: | --- | --- |
| Walk | 60.349 | 6796.875 | 0.939 | 15.250–30.813 | 104.129–106.039 |
| Sleep | 60.311 | 1328.125 | 0.184 | 68.645–70.023 | 110.258–114.043 |
| Paused | 60.234 | 562.500 | 0.078 | 70.012–77.258 | 113.633–120.895 |
| ManualHidden | 60.231 | 562.500 | 0.078 | 71.609–71.949 | 114.855–114.906 |

These sequential one-minute samples do not establish a leak or peak lifetime resource usage. Proposed optimization targets (not release gates): Walk ≤0.30%, Sleep ≤0.10%, Paused ≤0.05%, Hidden ≤0.02%, peak sampled WS ≤50 MiB, private ≤80 MiB. Compare on the same machine and workload without degrading accepted animation cadence. Trusted signing and optimization remain open.
