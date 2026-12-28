# Mali PyPSA v0.1

## Result

- Demand **3,582 GWh** (generation required), export obligation 0 GWh, total load 3,582 GWh
- Served 3,582 GWh
- Unserved **0.0 GWh** (0.0 % of total load) in snapshots standing for 0 hours
- Operating cost **503.8 million USD**, 140.67 USD/MWh served
- Emissions **1,506 kt CO2**, 0.42 kg/kWh
- Resource provider: `core/clear-sky-model` (modelled)

The system cost includes unserved energy priced at the value of lost load, which accounts for 0.0 % of it. That share is an assumption rather than a measurement, which is why the operating cost is reported separately.

## Energy by carrier

| carrier | energy_gwh |
|---|---|
| thermal | 2,418 |
| hydro | 969.7 |
| import | 111.6 |
| solar | 82.19 |
| unserved | 0 |

## Monthly balance

| month | hydro | import | solar | thermal | unserved | load_gwh | snapshot_hours_unserved |
|---|---|---|---|---|---|---|---|
| 1 | 83.01 | 9.45 | 6.77 | 182.4 | 0 | 281.6 | 0 |
| 2 | 67.41 | 8.84 | 6.49 | 197.9 | 0 | 280.7 | 0 |
| 3 | 68.52 | 9.45 | 7.02 | 250.8 | 0 | 335.8 | 0 |
| 4 | 74 | 9.14 | 6.85 | 254.2 | 0 | 344.2 | 0 |
| 5 | 71.89 | 9.45 | 7.04 | 255 | 0 | 343.4 | 0 |
| 6 | 64.59 | 9.14 | 6.63 | 219.7 | 0 | 300 | 0 |
| 7 | 68.24 | 9.45 | 6.63 | 201.4 | 0 | 285.7 | 0 |
| 8 | 91.17 | 9.45 | 6.78 | 170.3 | 0 | 277.7 | 0 |
| 9 | 86.14 | 9.14 | 6.9 | 172.6 | 0 | 274.8 | 0 |
| 10 | 111.7 | 9.45 | 7.34 | 170.3 | 0 | 298.8 | 0 |
| 11 | 99.55 | 9.14 | 6.85 | 162.6 | 0 | 278.1 | 0 |
| 12 | 83.52 | 9.45 | 6.9 | 181 | 0 | 280.9 | 0 |

## Merit order

| technology | fuel | fuel_usd_per_t | fuel_usd_per_mwh_th | efficiency | vom_usd_per_mwh | marginal_cost_usd_per_mwh | co2_t_per_mwh_el | confidence |
|---|---|---|---|---|---|---|---|---|
| solar | sun | 0 | 0 | 1 | 1 | 1 | 0 | estimated |
| storage | battery | 0 | 0 | 0.9 | 2 | 2 | 0 | estimated |
| hydro | water | 0 | 0 | 1 | 3 | 3 | 0 | estimated |
| thermal_hfo | hfo | 964 | 85.69 | 0.449 | 8 | 198.8 | 0.6214 | derived |
| thermal_diesel | diesel | 1,362 | 114.8 | 0.407 | 12 | 294.2 | 0.656 | derived |

## Fleet

| generator | carrier | fuel | p_nom_mw | mali_share | mean_availability | limited_by | available_gwh | marginal_cost | min_stable_pu | limits | confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GEN_PV_KITA | solar | sun | 40 | 1 | 0.234 | hourly ceiling | 82.2 | 1 | 0 | hourly solar resource | measured |
| GEN_MANANTALI | hydro | water | 200 | 0.52 | 0.237 | energy budget | 416.9 | 3 | 0.1 | monthly reservoir energy budget; Malian share of an OMVS scheme (52%) | measured |
| GEN_FELOU | hydro | water | 60 | 0.45 | 0.272 | hourly ceiling | 143.1 | 3 | 0.1 | monthly river availability, as a power limit; Malian share of an OMVS scheme (45%) | measured |
| GEN_GOUINA | hydro | water | 140 | 0.34 | 0.196 | hourly ceiling | 240.9 | 3 | 0.1 | monthly river availability, as a power limit; Malian share of an OMVS scheme (34%) | measured |
| GEN_SELINGUE | hydro | water | 47 | 1 | 0.409 | energy budget | 168.8 | 3 | 0.1 | monthly reservoir energy budget | measured |
| GEN_SIRAKORO_BID | thermal | hfo | 100 | 1 | 0.92 | hourly ceiling | 808.1 | 198.8 | 0.037 | forced-outage allowance (8%) | measured |
| GEN_BALINGUE_BID | thermal | hfo | 71.6 | 1 | 0.92 | hourly ceiling | 578.6 | 198.8 | 0.05 | forced-outage allowance (8%) | measured |
| GEN_KAYES_ALBATROS | thermal | hfo | 92 | 1 | 0.92 | hourly ceiling | 743.5 | 198.8 | 0.033 | forced-outage allowance (8%) | measured |
| GEN_BALKOU_AKSA | thermal | hfo | 20 | 1 | 0.92 | hourly ceiling | 161.6 | 198.8 | 0.075 | forced-outage allowance (8%) | measured |
| GEN_DARSALAM_HFO | thermal | hfo | 12 | 1 | 0.92 | hourly ceiling | 97 | 198.8 | 0.15 | forced-outage allowance (8%) | measured |
| GEN_SIRAKORO_AKSA | thermal | hfo | 40 | 1 | 0.92 | hourly ceiling | 323.3 | 198.8 | 0.037 | forced-outage allowance (8%) | measured |
| GEN_KATI_BDK | thermal | diesel | 50 | 1 | 0.92 | hourly ceiling | 404.1 | 294.2 | 0.008 | forced-outage allowance (8%) | measured |
| GEN_DARSALAM_GO | thermal | diesel | 24.6 | 1 | 0.92 | hourly ceiling | 198.8 | 294.2 | 0.025 | forced-outage allowance (8%) | measured |
| GEN_BALINGUE_DEUTZ | thermal | diesel | 24.32 | 1 | 0.92 | hourly ceiling | 196.5 | 294.2 | 0.075 | forced-outage allowance (8%) | measured |
| GEN_BADALA_SES | thermal | diesel | 24 | 1 | 0.92 | hourly ceiling | 194 | 294.2 | 0.015 | forced-outage allowance (8%) | measured |
| GEN_LAFIA_SES | thermal | diesel | 30 | 1 | 0.92 | hourly ceiling | 242.4 | 294.2 | 0.013 | forced-outage allowance (8%) | measured |
| GEN_DARSALAM_SES | thermal | diesel | 10 | 1 | 0.92 | hourly ceiling | 80.8 | 294.2 | 0.038 | forced-outage allowance (8%) | measured |

## Modelling notes

- atlite is not installed; install the 'atlite' extra to use ERA5
- resource is modelled, not measured: clear-sky geometry with the SoDa Linke turbidity climatology and a monthly cloud factor, validated against published irradiation for Mali
- XC_CIV: import of up to 13 MW at $107/MWh (contracted basis; the line is rated 100 MW and the contracted exchange is 13 MW)
- XC_SEN: bidirectional with no net exchange recorded, so no energy is offered on it in either direction. The shares of Senegal and Mauritania are withheld at the plants, once
- unserved energy priced at $600/MWh, above every generator so the optimiser sheds only when nothing else is available
- minimum stable generation is recorded in the fleet specification but not bound: a linear dispatch without unit commitment cannot represent a machine that is off
- GEN_MANANTALI: reservoir plant, limited by a monthly energy budget (417 GWh over the year) and free to reach its Malian share of nameplate in any hour, rather than capped hour by hour at the month's mean
- GEN_SELINGUE: reservoir plant, limited by a monthly energy budget (169 GWh over the year) and free to reach its Malian share of nameplate in any hour, rather than capped hour by hour at the month's mean
- run-of-river plant is limited hour by hour, because there is no storage to move energy with; reservoir plant is limited by energy within the month but not across months, so the model may not carry water from the wet season into the dry one the way the real operator does
- no minimum release is imposed on the reservoir plants. In reality water is passed for irrigation and navigation whether or not the power is wanted; here hydro is the cheapest energy available, so the budget is spent in full regardless, and only its placement within the month is affected
- imported energy is counted as carbon free. It is not: the Ivorian system is largely gas fired. Every emission figure here is therefore the carbon of Malian plant, diluted over Malian and imported energy alike, and any saving that comes from importing more is overstated
- the model's import variable is not comparable with the national net-import statistic: Manantali stands on Malian soil and its Senegalese and Mauritanian shares are counted as Malian exports in national accounts, whereas this model simply never gives Mali that energy
