# OP-007 - Windows contour and performance acceptance

Version: v0.2.0-alpha.11. Main source: f340f9b1c931cabca8eafa1c4f5257bd6f460c3c. Main CI: 49886637420 (success). Owner tested the successful PR #29 preview build.

Owner checked all seven acceptance items PASS: light-background walk contour, gait and edge turning, eight-state demo, and four resource measurements. This is owner-reported acceptance, not independent verification of every pixel or system configuration.

## Resource measurements

All four samples include diagnostic overhead, 61 observations and 12 logical processors. No sampled state changes. Memory in MiB.

| State | Seconds | CPU ms | CPU % | Animation ticks | Sprite updates | Ticks/s | WS min-max | Private min-max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Walk | 60.330 | 5593.750 | 0.773 | 2067 | 1994 | 34.261 | 123.641-126.973 | 98.590-101.664 |
| Sleep | 60.307 | 750.000 | 0.104 | 153 | 134 | 2.537 | 1.992-138.109 | 104.195-106.824 |
| Paused | 60.351 | 375.000 | 0.052 | 0 | 0 | 0.000 | 56.883-57.008 | 104.609-104.734 |
| ManualHidden | 60.290 | 421.875 | 0.058 | 0 | 0 | 0.000 | 59.465-59.770 | 106.039-106.145 |

Against OP-006, normalized CPU fell by 17.7%, 43.5%, 33.3% and 25.6%, respectively (rounded reported CPU values). Private memory maxima fell by 3.9%, 6.3%, 13.4% and 7.6%. Walk sprite updates averaged 33.05/s, close to the nominal 33.33/s, not proof of compositor frame pacing. Paused and hidden show zero animation ticks/updates.

Working-set maxima increased for Walk and Sleep and decreased for Paused and ManualHidden. Sleep's 1.992-138.109 MiB working-set range is unusually wide; the cause is unverified. Sequential measurements do not establish memory leaks, identical memory residency, causal attribution or lifetime peaks. All earlier aspirational resource targets remain unfulfilled (not contractual release gates). Functional regression acceptance PASS; resource improvement PARTIAL. No new physical mixed-DPI or signing acceptance.

## Next product decision

Keep the accepted WPF runtime and avoid another chain of infrastructure-only alphas. Investigate the walk rendering/working-set regression with controlled fresh-process comparisons and preserve contour/gait quality. Do not force GC or trim the working set to manufacture favorable metrics. Group further changes into a measurable product increment; keep signing/redistribution gates separate from functional acceptance.
