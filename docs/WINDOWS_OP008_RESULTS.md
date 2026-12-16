# OP-008 - final Windows optimization candidate

Version v0.2.0-alpha.12, main cc6622786c22b2cfc54619d6d5d84c61dc33c633, main CI 49893878045 success, immutable tag verified. Tested preview from PR #31 CI 49893468704. Owner supplied four complete diagnostics and selected checklist items Walk smoothness and eight-state demo. Light-background visual integrity remains NOT TESTED/unconfirmed for this candidate. Six of seven checklist items have evidence; do not mark full physical acceptance until remaining visual check is confirmed.

## Measurements

61 samples each, 12 logical processors, no sampled state change, sampling overhead included. Memory MiB.

| State | Duration s | CPU ms | CPU % | Ticks | Updates | Ticks/s | Updates/s | WS first/last/mean/min/max | Private first/last/mean/min/max | Managed first/last | GC gen0/1/2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| Walk | 60.436 | 4906.250 | 0.677 | 2070 | 2003 | 34.251 | 33.142 | 107.539/108.082/108.025/107.539/108.297 | 89.281/89.637/89.630/89.281/89.914 | 9.689/9.363 | 2/0/0 |
| Sleep | 60.408 | 609.375 | 0.084 | 152 | 135 | 2.516 | 2.235 | 125.863/24.445/41.070/6.988/125.863 | 95.168/94.660/95.058/94.660/95.434 | 6.365/7.000 | 1/0/0 |
| Paused | 60.294 | 484.375 | 0.067 | 0 | 0 | 0 | 0 | 45.098/48.430/47.101/45.023/48.430 | 94.375/94.598/94.464/94.375/94.598 | 8.156/8.536 | 1/0/0 |
| ManualHidden | 60.227 | 250.000 | 0.035 | 0 | 0 | 0 | 0 | 52.266/52.527/52.322/52.266/52.527 | 95.539/95.715/95.578/95.527/95.715 | 7.418/7.256 | 1/0/0 |

CPU compared with OP-006 (rounded normalized figures): decreases 27.9%, 54.3%, 14.1%, 55.1%. Compared with OP-007: Walk, Sleep, Hidden decrease; Paused increases from 0.052 to 0.067 percentage points of all-core usage (absolute difference 0.015 percentage points). Private maxima decrease in every state against both baselines. Working-set maxima decrease against OP-007 in every state, but Walk and Sleep remain above OP-006. Sleep residency varies widely while private bytes remain relatively stable. No forced GC or trimming performed by application. The data do not establish a leak, its absence, compositor frame pacing, or strict causal attribution. Sprite update rate near nominal 33.33/s and zero paused/hidden animation work verified.

Resource measurement PASS; overall optimization improved but earlier aspirational performance targets only partially reached. Recommendation: conclude this optimization cycle once remaining visual check passes, do not chase small gains or require new repeated measurement cycles unless a material regression occurs. Signing, mixed-DPI and Qt redistribution remain separate open gates. Do not create stable release tag or claim final functional acceptance before remaining check.
