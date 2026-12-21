# Power bank rules and air travel in China

Replication material for *Who should bear the costs of stricter power bank rules in China’s air travel?*

The analysis compares ten hypothetical dates for airport checks and estimates how each date affects replacement purchases, household spending, material demand and greenhouse gas emissions. It also compares the costs of installing free charging ports, operating a lending service and investing in rooftop solar. The evidence cut-off for this version is 19 December 2026. The scenarios do not establish a flight rule or estimate aviation accident risk.

## Reproduce the analysis

Download the [source archive](https://github.com/saxjs4-arch/power-bank-air-travel/archive/refs/heads/main.zip) or clone this repository. Start in its root directory with Python 3.12 in an isolated environment.

    python -m pip install -r requirements.txt
    python reproduce.py

For the numerical analysis and tables alone, NumPy is sufficient.

    python -m pip install "numpy>=1.26"
    python reproduce.py --no-figures

The scripts run offline after installation. They regenerate files in this checkout, including any previous outputs. Leave Python assertions enabled. The [reference tables](reference_tables/) are comparison targets. The model never reads them as input. Run `python verify.py` to repeat the checks after a full numerical run.

## Find a result

| Exhibit | How it is calculated | Generated data |
| --- | --- | --- |
| Fig. 1 | Timeline and purchase example in `figure_1.py`, simulated net purchases in `calculate.py` | Data/S_purchase_paths.csv and Data/Table1_fixed.csv |
| Fig. 2 and Table S2 | Individual replacement and cost paths at five mean lifetimes | Data/F1_national.csv |
| Fig. 3 and Table 1 | National totals for ten dates | Data/Table1_fixed.csv |
| Fig. 4 and Tables S5–S6 | Gate occupancy, service costs and emissions | Data/F3_ports.csv, F3_coverage.csv, F3_investment.csv, F3_carbon.csv and S_budget_cny.csv |
| Table 2 and Table S11 | New solar capacity, roof area and traffic-weighted allocation | Data/solar_capacity.csv and solar_by_traffic.csv |
| Fig. S1 and Table S1 | Retail reconstruction, seasonal comparisons and airport counts | results/retail_rebuilt.csv, F1_market.csv, F1_comparators.csv and inputs/airports.csv |
| Tables S3–S4 | Exposure and purchase decisions at the point of sale | Data/F2_scale.csv, F2_thresholds.csv and S_point_of_sale.csv |
| Table S7 and Note 7 | Lifetimes, price, cohort age and numerical checks | Data/S_lifetime.csv, S_price_flight.csv, S_grids.csv, results/recent_buyers.csv and marginal_savings_by_lifetime.csv |
| Table S8 | Proposed actions and monitoring criteria, transcribed as text | inputs/policy_actions.csv |
| Fig. S2 and Tables S9–S10 | Solar electricity, airport examples and standby power | Data/S9_*.csv |

The file prefixes F1, F2 and F3 name data series. Use the mapping above for the final figure numbering. The directory Tables contains the two main and eleven supplementary tables. Figures contains six plots in PDF, SVG, PNG and TIFF formats. Arial was used for the submitted figures. The scripts fall back to DejaVu Sans when Arial is unavailable, which can change text layout.

## Read the estimates

- The baseline population is a high-demand scenario. Multiplying 221 million unique travellers by a 44% international survey share gives 97.24 million people. This assumes each carrier owns an eligible older device, needs a personal unit, has no qualifying spare and flies within a year of enforcement. The actual affected population is unknown. Table S3 varies this fraction.
- The ten dates run from 1 April 2027 to 1 July 2029. The main comparison ends on 31 March 2037. Spending and net purchases are differences relative to retaining the existing rules. Savings compare each date with immediate checks. A purchase moved forward can displace a later purchase. Neither count measures discarded devices.
- The first Table 1 row gives 155.34 yuan per affected traveller, 15.106 billion yuan in total, 57.25 million net additional purchases and 133.4 kt CO₂e. The one-year transition gives 9.920 billion yuan. Differences are calculated before rounding.
- Data/S_periods.csv also tracks ten full years from each start date. Compare the same horizon and population when interpreting service costs. The ratio is a scale comparison. Realised household savings depend on how many purchases the services delay or prevent.
- Data/battery_materials.csv reports gross inputs for two cathode chemistries. Data/solar_emissions.csv separates port loads from other terminal loads. Terminal-wide generation does not offset the emissions assigned to personal power banks.

## Inputs and checks

[Input notes](inputs/README.md) describe the sources, units and assumptions. All records are aggregate or simulated. No individual travel or purchase records are required. The 2025 sales comparisons cannot separate flight rules from product recalls or promotions.

The pipeline checks grid convergence at 120, 240 and 480 steps per year. An independent simulation uses 400,000 travellers, seed 27042027, ten dates and four outcomes. The 40 comparisons are in QA/independent_samples.csv. Simulation error describes numerical agreement, not uncertainty about behaviour. The final check compares every cell in the 12 numerical tables and the one qualitative table with the submitted CSVs.

The numerical and plotting workflow was tested with Python 3.12, NumPy 2.3.5, Matplotlib 3.11.2, Pillow 13.0.0 and fontTools 4.69.1. Different software or fonts may change image bytes. To identify the exact code used for a reproduction, record the Git commit together with the package versions.
