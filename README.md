# Power bank rules and air travel in China

Replication material for *Who should bear the costs of stricter power bank rules in Chinese aviation?*

The analysis compares ten hypothetical dates for airport checks and estimates how each date affects replacement purchases, household spending, material demand and greenhouse gas emissions. It also compares the costs of installing free charging ports, operating a power bank sharing service and investing in rooftop solar. The evidence cut-off for this version is 19 December 2026. The scenarios do not establish a flight rule or estimate aviation accident risk.

## Review the figures

The links open the eight English figures as vector PDFs. The model runs without reading these PDFs.

| Figure | What to look for |
| --- | --- |
| [1](review/Figure_1.pdf) | Dates of sales and flight rules, a traveller’s purchases and the national model per 100 affected travellers |
| [2](review/Figure_2.pdf) | Transition periods and mean device lifetimes |
| [3](review/Figure_3.pdf) | Household spending, purchases and emissions across China |
| [4](review/Figure_4.pdf) | Charging capacity, household savings and airport costs |
| [S1](review/Figure_S1.pdf) | Online sales and power banks voluntarily surrendered at security |
| [S2](review/Figure_S2.pdf) | On-site solar power and electricity sales |
| [S3](review/Figure_S3.pdf) | Population thresholds, equal loan volumes and cabinet electricity |
| [S4](review/Figure_S4.pdf) | Device life, cabinet power, household savings and incremental electricity |

## Reproduce the analysis

Download the [source archive](https://github.com/saxjs4-arch/power-bank-air-travel/archive/refs/heads/main.zip) or clone this repository. Start in its root directory with Python 3.12 in an isolated environment.

    python -m pip install -r requirements.txt
    python reproduce.py

For the numerical analysis and tables alone, NumPy is sufficient.

    python -m pip install "numpy>=1.26"
    python reproduce.py --no-figures

The scripts run offline after installation. They regenerate files in this checkout, including any previous outputs. Leave Python assertions enabled. The [reference tables](reference_tables/) are comparison targets. The model never reads them as input. Run `python verify.py` to repeat the checks after a full numerical run.

The publication workflow runs [model_to_plots.py](model_to_plots.py) after the numerical checks. Together with [transition.py](transition.py), it writes 27 CSVs to `Figure_data` and the 13 tables with publication labels to `Publication_tables`. [render_figures.py](render_figures.py) uses these CSVs to draw the eight English figures in `Figures`. The earlier drawing scripts remain available for historical comparisons. To redraw only Figure 4 after a numerical run, use the first command below. The second command optionally renders Chinese figures in `Figures/ZH` and needs a Simplified Chinese font.

    python render_figures.py --fig 4
    python render_figures.py --lang ZH

## Verify Figure 4

- **Panel a.** `Figure_data/Fig_4a.csv` reports 31 occupancy scenarios. For each of 5, 10 or 20 existing working ports per 100 seats, it gives two installation counts. Divide the peak shortfall by 0.90 and round up for the mean. For the reliability target, use the smallest number of independent ports with at least a 95% probability of closing the gap. With the first 15 of 30 users staying until boarding, peak demand is 29 working ports. The mean counts are 27, 22 and 10. The reliability counts are 30, 24 and 12.
- **Panel b.** `Figure_data/Fig_4b.csv` reports 34 periods of access to charging without needing a personal power bank from 3 to 36 months. The plotted budgets add 5, 10, 15, 20 or 25 ports per 100 seats. The last two columns retain the 22- and 24-port benchmarks. Each percentage is the ten-year cost divided by the product of 97.24 million travellers and the corresponding saving per person, multiplied by 100. For 12 months of coverage, the five thresholds are 1.14%, 2.27%, 3.41%, 4.54% and 5.68%. The benchmarks are 5.00% and 5.45%. These are conditional thresholds. The calculations do not establish that installing any given number of ports would cause that many travellers to defer buying.

Coverage shifts the first need for personal power from F to F + d. The next purchase occurs at min(R, F + d), where R is the planned replacement date. For 22 ports and 12 months, 5.00% of the group needs coverage. Of all affected travellers, 4.15% then defer a full year, 0.63% less than a year and 0.22% do not change their purchase date.

- **Panel d.** Each date starts a new ten-year comparison of household purchases and a constant fleet. For each assumed fraction of net extra purchases prevented nationwide, integer search gives the largest fleet whose devices and cabinet standby emissions do not exceed the avoided emissions. Cabinet counts round up. Annual loans scale with the fleet. Avoidance is a scenario, not a measured response to fleet size. The standby-power comparison is in Fig. S3d.

## Reproduce the thresholds and sensitivity tests

The default workflow and the numerical run both execute [transition.py](transition.py). The following CSVs in `Data/transition/` contain unrounded estimates. All population shares refer to the 221 million travellers, except service coverage in `ports.csv`, which refers to the affected group. The 44% carriage reference gives a high-demand scenario only.

| File | What to check |
| --- | --- |
| timing.csv, exposure.csv | The two immediate-enforcement thresholds are 29.13% (10 billion yuan) and 37.40% (113.4 kt CO₂e if all additional purchases are prevented). The full10 fields follow each enforcement date for ten years. The common fields stop in March 2037. |
| fixed_sizes.csv, reach.csv | Constant use per device. If effective reach declines in proportion to fleet size, the required reduction among those reached need not fall. |
| matched_orders.csv | Within each transition, annual loan volumes are identical across policies. They decline with the remaining stock at the start of each year. The fleet can stay fixed, track year-one demand, or shrink each year with or without a minimum size. floor_20 retains at least one million units. The bill excludes fixed ports. |
| adaptive.csv | Alternative deployment schedules including steady loans. Use matched_orders.csv for the comparison at equal loan volumes. |
| price_decomposition.csv | At 12 months, 269 yuan and a two-year half-life, multiply volume_at_last_price and interim_price_premium by 97.24 million to obtain 3.020 and 2.165 billion yuan through March 2037. |
| ports.csv, incremental_electricity.csv | Break-even service coverage, actual deferral and net additional power. The electricity comparison includes charging modules, standby and a variable share of active electricity. |
| supply_stress.csv, shape_grid.csv | Charging and standby, shared and personal device footprints and lifetimes. Scenario counts are not probabilities. |
| first_life.csv, paired_check.csv | Only the first device bought early has a different mean life. A separate 400,000-path simulation checks 24 estimates. |


## Find a result

| Exhibit | How it is calculated | Generated data |
| --- | --- | --- |
| Fig. 1 | Timeline and purchase example in `model_to_plots.py`, simulated net purchases in `calculate.py` | Data/S_purchase_paths.csv and Data/Table1_fixed.csv |
| Fig. 2 and Table S2 | Individual replacement and cost paths at five mean lifetimes | Data/F1_national.csv |
| Fig. 3 and Table 1 | National totals for ten dates | Data/Table1_fixed.csv |
| Fig. 4 and Tables S5–S6 | Gate occupancy, service costs and emissions | Figure_data/Fig_4a.csv, Figure_data/Fig_4b.csv, Data/F3_ports.csv, F3_coverage.csv, F3_investment.csv, F3_carbon.csv and S_budget_cny.csv |
| Table 2 and Table S11 | New solar capacity, roof area and traffic-weighted allocation | Data/solar_capacity.csv and solar_by_traffic.csv |
| Fig. S1 and Table S1 | Retail reconstruction, seasonal comparisons and airport counts | results/retail_rebuilt.csv, F1_market.csv, F1_comparators.csv and inputs/airports.csv |
| Tables S3–S4 | Exposure and purchase decisions at the point of sale | Data/F2_scale.csv, F2_thresholds.csv and S_point_of_sale.csv |
| Table S7 and Note 7 | Lifetimes, price, cohort age and numerical checks | Data/S_lifetime.csv, S_price_flight.csv, S_grids.csv, results/recent_buyers.csv and marginal_savings_by_lifetime.csv |
| Table S8 | Proposed actions and monitoring criteria, transcribed as text | inputs/policy_actions.csv |
| Fig. S2 and Tables S9–S10 | Solar electricity, airport examples and standby power | Data/S9_*.csv |

The file prefixes F1, F2 and F3 name data series. Use the mapping above for the final figure numbering. The directory Tables contains the two main and eleven supplementary tables. Figures contains eight plots in PDF, SVG, PNG and TIFF formats. Arial was used for the submitted figures. The scripts fall back to DejaVu Sans when Arial is unavailable, which can change text layout.

## Reconcile the manuscript and the output files

- **Monthly sales.** The largest absolute discrepancy in the six comparisons in `results/cumulative_check.csv` is 0.193% for January–October 2025, reported as 0.19% in Methods. The 0.20% in `verify.py` is the upper limit for the check.
- **Cabinet costs.** In `Data/F3_annual.csv`, select year 1 of the constant network. Purchasing 130,209 cabinets costs 468,752,400 yuan. Installation costs 65,104,500 yuan. Together they cost 533,856,900 yuan, rounded to 534 million in the manuscript. Table S6 lists cabinet purchases and installation separately over ten years.
- **Supplementary Fig. S2d.** The default run writes the same 303 values to `Figure_data/Fig_S2d.csv` (one column per scenario) and `Data/S9_curves.csv` (one row per scenario and solar share). The latter corresponds to `Analysis/Data/S9_curves.csv` in the source data archive.

## Read the estimates

- The baseline population is a high-demand scenario. Multiplying 221 million unique travellers by a 44% international survey share gives 97.24 million people. This assumes each carrier owns an eligible older device, needs a personal unit, has no qualifying spare and flies within a year of enforcement. The actual affected population is unknown. Table S3 varies this fraction.
- The ten dates run from 1 April 2027 to 1 July 2029. The main comparison ends on 31 March 2037. Spending and net purchases are differences relative to retaining the existing rules. Savings compare each date with immediate checks. A purchase moved forward can displace a later purchase. Neither count measures discarded devices.
- The first Table 1 row gives 155.34 yuan per affected traveller, 15.106 billion yuan in total, 57.25 million net additional purchases and 133.4 kt CO₂e. The one-year transition gives 9.920 billion yuan. Differences are calculated before rounding.
- Data/S_periods.csv also tracks ten full years from each start date. Compare the same horizon and population when interpreting service costs. The ratio is a scale comparison. Realised household savings depend on how many purchases the services delay or prevent.
- Data/battery_materials.csv reports gross inputs for two cathode chemistries. Data/solar_emissions.csv separates port loads from other terminal loads. Terminal-wide generation does not offset the emissions assigned to personal power banks.

## Inputs and checks

[Input notes](inputs/README.md) describe the sources, units and assumptions. All records are aggregate or simulated. No individual travel or purchase records are required. The 2025 sales comparisons cannot separate flight rules from product recalls or promotions.

The pipeline checks grid convergence at 120, 240 and 480 steps per year. An independent simulation uses 400,000 travellers, seed 27042027, ten dates and four outcomes. The 40 comparisons are in QA/independent_samples.csv. Simulation error describes numerical agreement, not uncertainty about behaviour. The final check compares every cell in the 12 numerical tables and the one qualitative table with the submitted CSVs.

The numerical and plotting workflow was tested with Python 3.12, NumPy 2.5.5, Matplotlib 3.11.2, Pillow 13.0.0 and fontTools 4.69.1. Different software or fonts may change image bytes. To identify the exact code used for a reproduction, record the Git commit together with the package versions.

