# Dispatch Decision Trace — evidence register
Audit date: 2026-11-30. Independent product exploration.

| ID | Source | Supported claim | Limitation |
|---|---|---|---|
| R01 | [TWAICE 2026 survey](https://www.twaice.com/guides-reports/bess-pros-survey-report-2026) | 117 qualified respondents; 59% investigation effort | Vendor-sponsored secondary research |
| R02 | [Full survey, p.8](https://resources.twaice.com/hubfs/Energy%20Solutions/Reports/2026-02%20BESS%20Pros%20Survey%20Report.pdf#page=8) | 50% fragmented tools, 47% supplier accountability, 40% limited data access | Not Tesla-specific |
| R03 | [Survey p.32](https://resources.twaice.com/hubfs/Energy%20Solutions/Reports/2026-02%20BESS%20Pros%20Survey%20Report.pdf#page=32) | 45% monthly unexpected issues; 56% manage four or more projects | Self-reported |
| R04 | [Survey methodology p.36](https://resources.twaice.com/hubfs/Energy%20Solutions/Reports/2026-02%20BESS%20Pros%20Survey%20Report.pdf#page=36) | Oct–Dec 2025; 117 qualified of 287 responses | Nonrandom sample |
| R05 | [Sandia/NREL 2022](https://www.sandia.gov/research/publications/details/operations-maintenance-and-cost-considerations-for-pvstorage-in-the-united-2022-11-01/) | 14 interviews/questionnaires; underperformance maintenance | US PV+storage sample |
| R06 | [SRP NASPI slide 10](https://naspi.org/sites/default/files/2024-11/D02_S09_P03_Rhodes_SRP_20241016.pdf#page=10) | Distinct investigation paths for dropout and ramping | One operator presentation |
| R07 | [Tesla Energy Software](https://www.tesla.com/support/energy/tesla-software) | Ecosystem and customer segments | Public overview |
| R08 | [Powerhub](https://www.tesla.com/support/energy/tesla-software/powerhub) | Fleet monitoring, control, reporting and diagnostics | Not exhaustive |
| R09 | [Autobidder](https://www.tesla.com/support/energy/tesla-software/autobidder) | Market optimization and dispatch | Public overview |
| R10 | [Historical Powerhub manual](https://device.report/m/39692cf8a2e9001b705d9d17e945a9bacd02fe1b3382411a207584a177e81ee3) | Power and ramp limit alerts | Third-party archive, historical |
| R11 | [FlexGen](https://www.flexgen.com/software/analytics) | Digital twin and diagnostics | Vendor claims |
| R12 | [GEMS Pulse](https://www.wartsila.com/docs/default-source/energy-docs/energy-storage/specification-sheets/gems-pulse.pdf) | Analytics and dispatch scenarios | Vendor claims |
| R13 | [Fluence Nispera](https://fluenceenergy.com/nispera-energy-asset-performance-management-software/) | Performance alerts and ticketing | Vendor claims |
| R14 | [Power Factors Unity](https://www.powerfactors.com/unity/asset-performance-management) | Loss classification and investigation timelines | Vendor claims |
| R15 | [TWAICE](https://www.twaice.com/) | Battery analytics and investigation recommendations | Vendor claims |
| R16 | [Victorian Government](https://www.energy.vic.gov.au/renewable-energy/batteries-energy-storage-projects) | VBB 300 MW/450 MWh | Reference configuration |
| R17 | [Hornsdale](https://hornsdalepowerreserve.com.au/) | 100/129 plus 50/64.5 MW/MWh | Reference configuration |
| R18 | [Gambit](https://www.gambit-energystorage.com/) | 100 MW/175 MWh | Reference configuration |

## Internal evidence
- fleet_v03.csv: 25,920 rows, 16 columns, 8,640 per facility, no duplicate site/timestamp. Stored-label comparison: 433/564 exact abnormal labels, 447/564 detected abnormal, 117 normal predictions on abnormal labels, 14 different abnormal labels, 108/108 missing/stale, 25,356/25,356 normal labels. Recomputed from saved CSV, not independent validation of classifier or physical model.
- fleet_v03_events.csv: 57 rows. build_trace_v03.py inspected: seed 42, 5-minute intervals, 95% efficiencies, threshold max(1 MW, 1.5% rated), stale >300s. Limitations: ramp/envelope conflict, clipped energy balance, fixed timezone offsets, overlapping labels, deterministic injections, synthetic timestamps and signals.
- bess_7day_synthetic.csv: 2,016 rows; trace_v02_scenarios.csv: 96 rows. Earlier V0.1/V0.2 performance metrics not recomputed in this audit.

## Unverified claims and validation gates
- 100 GWh to TWh: user-provided hiring-post wording; retain original dated post before public attribution.
- No confirmed gap in Powerhub or competing products. No direct customer interviews, human usability test, authorized operational telemetry, production integration or realized business value.
- 30% investigation time reduction is a proposed pilot target. Reference capacity is not actual simulated market dispatch or proof of scalability.
- Earlier 2025 survey and AEMO technical references not rechecked in this audit; omit unsupported specifics until reviewed.
