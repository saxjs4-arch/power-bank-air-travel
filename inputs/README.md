# Input guide

This directory contains the aggregate records, chart coordinates and model assumptions used by the scripts. CSV files are UTF-8. Some source labels remain in Chinese.

| File | Meaning |
| --- | --- |
| parameters.json | Population, carriage assumption, price and emissions parameters, gate scenarios and the three sets of lending-service rates. The scripts also specify fixed assumptions and sensitivity grids. |
| parameter_sources.csv, service_fields.csv | Parameter meanings, units, provenance and contextual evidence. Evidence IDs point to references.csv and are independent of numbered manuscript citations. |
| traffic.csv | Domestic passenger movements and the Hong Kong, Macao and Taiwan component in units of 10,000 movements. The latter is subtracted for the monthly comparison. |
| airports.csv | Airport, measure, period, days since the first check, count or boundary, qualifiers, outlet, publication date, notes and links. Overlapping counts should not be summed. |
| retail_sources.csv, chart_coordinates.csv | Published online volumes, annual growth and chart coordinates. The sales reconstruction uses the labelled anchors in retail.py. The original third-party chart is unnecessary for normal runs. digitise.py is an optional audit requiring an independently obtained original image and rewrites the coordinates. |
| recalls.csv | Public product recalls by notice. Numbers refer to the main manuscript. |
| solar_sources.csv | Airport traffic, electricity factors, case studies and cost references, using supplementary numbering. Blank URL fields indicate a bibliographic citation only. |
| policy_actions.csv | The authors’ proposed actions for Table S8. No behavioural effect is assumed for these actions. |

## Output units

The reconstructed series in results/retail_rebuilt.csv has 30 populated months from May 2024 through October 2026. The other six calendar rows are empty, not zero. Its columns give month, online units in tens of thousands, estimation method and source identifier. The passenger and sales series in results/F1_market.csv are in millions.

In Data/Table1_fixed.csv, early_per100 is the expected early replacement count per 100 affected travellers, travel_years_lost averages across the entire cohort, and extra_per100 measures net additional purchases. The person-level fields extra_cny and kg_CO2e use yuan and kilograms. Totals are in yuan, devices and metric tonnes. The reference tables use display units such as billions of yuan and kilotonnes.

The solar model in solar.py uses a 25-year capital recovery period, 5% discount rate, 3 yuan per watt, 0.046 yuan per watt-year operating cost, 1,000 full-load hours, 0.80 yuan per kWh and 7 square metres per kW. The airport groups use shares of 83.7%, 10.4% and 5.9%. Table S11 allocates the displayed 47.9 MW of Table 2. Its first three rows give per-airport means. The national row is a total.

Table S6 combines hardware, replacements, losses, installation, staff, operations, logistics, redistribution and energy. Shared-device emissions include purchased devices and cabinet standby electricity. Cabinet manufacturing, logistics emissions and charging losses are outside the carbon boundary.
