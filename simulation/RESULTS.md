# Results

<!-- Written by `mali-benchmark --sections results`. Do not edit by hand. -->

All numbers come from the result files of the studies. The network and the demand rest
on the 2024 annual report of the utility (EDM-SA) and on OpenStreetMap; what is
measured, derived or estimated is written beside every row of the tables in
`core/data`. A simulated number is not a measurement.

## Findings

| Area | Finding | Numbers | Most sensitive to | Kind |
|---|---|---|---|---|
| Supply | In 2024 the machines were sufficient, the fuel was not | serving everyone needed 2,418 GWh from the engines; they produced 540 GWh | the undelivered energy the utility reports, 1 699 GWh, from which the demand is derived | derived |
| Supply | Every kilowatt hour made from oil loses money before anything else is paid | fuel and upkeep cost 152 FCFA per kilowatt hour sold, the average price is 100; serving everyone would have cost 231 billion more and earned 153 billion more | fuel prices solved from two yearly fuel bills | derived |
| Supply | The solar model meets the meters of Kita without having been fitted | 82.2 GWh computed, 82.5 GWh metered in 2024 | typical instead of actual clouds: single months are off by up to 17 % | measured |
| Transmission | Power from the western dams costs more to transport | losses before the 15 kV network rise from 4.8 % at the dry-season peak to 7.3 % when the dams run | the share of each plant in the demand | modelled |
| Transmission | Bamako lacks voltage support when the dams run and the engines stand still | 63 Mvar are missing at the wet-season peak | the size of the capacitor banks, which is estimated | modelled |
| Transmission | The end of the long 30 kV line at Koulikoro gets too little voltage | 92 % of the nominal voltage at the dry-season peak | the load of Koulikoro, derived from yearly sales | modelled |
| Security | One single line carries the west of the country to the capital | without the line from Manantali to Kita 130 MW cannot be served, 23 % of the demand at the peak | no second circuit exists; the mapped route shows one | derived |
| Security | Fewer than half of the single outages pass without consequences | of 44 lines and transformers, 18 can fail unnoticed, 21 cut customers off, 4 overload something else and 1 leaves no stable state | the number of transformers in each substation, which is partly estimated | modelled |
| Dynamics | Losing the western line brings the grid close to a collapse | the frequency falls by 3.1 to 4.4 Hz per second and only automatic cuts of 135 to 181 MW stop it at 47.5 to 48.2 Hz | the inertia of the engines and the settings of the relays, both estimated | modelled |
| Dynamics | Solar plants that keep a tenth in reserve can catch part of such a fall | with 250 MW of solar near Bamako the automatic cuts shrink from 159 to 137 MW | the reserve of 10 % and the speed of the inverters | modelled |
| Solar | Where a solar plant can connect depends on the voltage level | the 225 kV station of Kodialani takes about 353 MW, Sikasso 78 MW at 225 kV and only 25 MW at 33 kV | the ratings of the transformers, partly estimated, and the quietest night as test case | modelled |
| Solar | The planned plants of Sikasso and Ségou would meet a weak grid | short-circuit ratio 3.2 at the weakest of them against 7.6 at Kita, which runs without trouble; below 3 the control becomes difficult | the fault levels, which follow from the line and transformer data | modelled |
| Water | Bamako's reservoirs can move pumping away from the evening peak | pumping takes 5.1 MW, 0.48 kWh per cubic metre; filling the reservoirs ahead frees 4.4 MW at the peak hour | the water network itself: its layout and pumps are estimates | illustrative |
| Hydrogen | Hydrogen is the wrong way to bring solar power to Bamako | the same solar plant delivers 253 GWh as hydrogen and 340 GWh as electricity over the existing line | 53 kWh of electricity per kilogram of hydrogen | illustrative |
| Villages | In a village, solar panels need a battery to save fuel | without storage 60 % of the solar energy is lost; with a battery the fuel falls by 48 % | the daily pattern of an example village with an evening peak | illustrative |

*measured*: compared with a meter. *derived*: follows from official figures.
*modelled*: depends on the network data, partly estimated. *illustrative*: an example
with estimated inputs, not a statement about a real installation.

## The year 2024

Energy the grid would have needed, with fuel for the engines whenever they are asked
for, in GWh per month. Every third hour, with a load flow at each step.

| Month | Hydro | Solar | Import | Engines | Losses before 15 kV | Peak, MW |
|---|---|---|---|---|---|---|
| 1 | 83 | 6.73 | 9.45 | 182 | 18.1 | 446 |
| 2 | 67.4 | 6.48 | 8.84 | 198 | 15.8 | 470 |
| 3 | 68.5 | 7.02 | 9.45 | 250 | 17.4 | 523 |
| 4 | 74 | 6.84 | 9.14 | 254 | 17.8 | 549 |
| 5 | 71.9 | 7.01 | 9.45 | 255 | 17.1 | 531 |
| 6 | 64.6 | 6.62 | 9.14 | 219 | 15.8 | 479 |
| 7 | 68.2 | 6.64 | 9.45 | 201 | 16.9 | 441 |
| 8 | 91.2 | 6.77 | 9.45 | 170 | 20.9 | 426 |
| 9 | 86.1 | 6.86 | 9.14 | 172 | 20.1 | 436 |
| 10 | 112 | 7.31 | 9.45 | 170 | 25.9 | 461 |
| 11 | 99.5 | 6.85 | 9.14 | 162 | 21.7 | 450 |
| 12 | 83.5 | 6.87 | 9.45 | 181 | 18.3 | 440 |

The same year with the fuel that was really burnt. Hydro, imports and engines are held
at what they delivered, so the last column is the energy that was missing at the plants.

| Month | Hydro | Solar | Import | Engines | Missing |
|---|---|---|---|---|---|
| 1 | 83 | 6.77 | 9.45 | 50.9 | 132 |
| 2 | 67.4 | 6.49 | 8.84 | 41.6 | 156 |
| 3 | 68.5 | 7.02 | 9.45 | 89.7 | 161 |
| 4 | 74 | 6.85 | 9.14 | 82.1 | 172 |
| 5 | 71.9 | 7.04 | 9.45 | 57.9 | 197 |
| 6 | 64.6 | 6.63 | 9.14 | 47.7 | 172 |
| 7 | 68.2 | 6.63 | 9.45 | 40.2 | 161 |
| 8 | 91.2 | 6.78 | 9.45 | 31.4 | 139 |
| 9 | 86.1 | 6.9 | 9.14 | 27.9 | 145 |
| 10 | 112 | 7.34 | 9.45 | 20.2 | 150 |
| 11 | 99.5 | 6.85 | 9.14 | 21.1 | 142 |
| 12 | 83.5 | 6.9 | 9.45 | 29.1 | 152 |

| What serving everyone would have taken | |
|---|---|
| Energy from the engines | 2,418 GWh instead of 540 GWh |
| More heavy fuel oil | 370 million litres |
| More diesel | 21 million litres |
| More fuel and upkeep | 231 billion FCFA |
| More sales at the average price | 153 billion FCFA |

Solar output of the Kita plant, GWh:

| Month | Computed | Metered | Difference, % |
|---|---|---|---|
| 1 | 6.77 | 7.23 | -6.3 |
| 2 | 6.49 | 7.68 | -15.5 |
| 3 | 7.02 | 7.93 | -11.5 |
| 4 | 6.85 | 7.35 | -6.7 |
| 5 | 7.04 | 7.24 | -2.8 |
| 6 | 6.63 | 6.58 | 0.8 |
| 7 | 6.63 | 5.67 | 16.9 |
| 8 | 6.78 | 5.88 | 15.3 |
| 9 | 6.9 | 5.96 | 15.8 |
| 10 | 7.34 | 6.84 | 7.2 |
| 11 | 6.85 | 7.17 | -4.5 |
| 12 | 6.9 | 6.96 | -0.9 |

## Four typical hours

| Hour | Demand, MW | Losses, % | Lowest voltage, % | At | Busiest line, % | Busiest transformer, % | Limits broken | Missing Mvar |
|---|---|---|---|---|---|---|---|---|
| Evening peak, April | 558 | 4.85 | 92.2 | Koulikoro 30 kV | 77.3 | 108 | 3 | 0 |
| Evening peak, October | 467 | 7.3 | 94.1 | Koulikoro 30 kV | 72 | 102 | 2 | 63.3 |
| Midday, April | 478 | 5.93 | 93.9 | Koulikoro 30 kV | 72 | 103 | 4 | 0 |
| Quietest night, August | 248 | 5.02 | 97.5 | Kati 30 kV | 51.4 | 101 | 1 | 0 |

## Loss of one line or transformer at the April peak

| What fails | Demand lost, MW | Result |
|---|---|---|
| Sikasso - Ferkessedougou 225 kV | 0 | non-convergent |
| Manantali - Kita 225 kV | 130 | load lost |
| Kita - Bamako Kodialani 225 kV | 122 | load lost |
| Kodialani - Lafia 150 kV | 82.5 | load lost |
| Sirakoro - Fana 150 kV | 43.5 | load lost |
| Fana - Segou 150 kV | 38.1 | load lost |
| Segou 150/30 kV | 19.6 | load lost |
| Kayes 225/30 kV | 19.5 | load lost |
| Segou - Koutiala 225 kV | 15 | load lost |
| Segou 225/150 kV | 15 | load lost |
| Kodialani 150/30 kV | 14.5 | load lost |
| Sikasso 225/33 kV | 13.9 | load lost |
| Koutiala 225/33 kV | 9.8 | load lost |
| Kita 225/33 kV | 7.8 | load lost |
| Fana 150/30 kV | 5.4 | load lost |
| Koutiala - Sikasso 225 kV | 5.1 | load lost |
| Selingue 150/63 kV | 4.1 | load lost |
| Segou - Pointe A 63 kV | 3.5 | load lost |
| Segou 150/63 kV | 3.5 | load lost |
| Bougouni 225/33 kV | 3.3 | load lost |
| Selingue - Yanfolila 63 kV | 2.2 | load lost |
| Pointe A - Niono 63 kV | 1.8 | load lost |
| Lafia 150/30 kV | 0 | violated |
| Kalaban 150/30 kV | 0 | violated |
| Kodialani 225/150 kV | 0 | violated |
| Balingue - Koulikoro 30 kV | 0 | violated |

The other 18 outages have no consequence.

## Frequency after a loss

| Event | Power lost, MW | Fall, Hz/s | Lowest, Hz | Cut automatically, MW |
|---|---|---|---|---|
| one engine lost, dry-season peak | 12.5 | -0.112 | 49.7 | 0 |
| largest power station lost, dry-season peak | 100 | -0.899 | 48.6 | 83.6 |
| western line lost, dry-season peak | 155 | -3.07 | 48.2 | 135 |
| western line lost, wet-season peak | 202 | -4.41 | 47.5 | 181 |
| western line lost, midday | 183 | -3.93 | 47.6 | 159 |
| western line lost, midday with 250 MW of solar | 183 | -5.33 | 47.8 | 159 |
| the same, solar plants help to hold the frequency | 183 | -3.38 | 48.0 | 137 |

## Solar power each station can take

In the quietest night hour, until a line, a transformer or a voltage reaches its limit.
The search stops at 400 MW.

| Station | MW | What limits it |
|---|---|---|
| Manantali 225 kV | 400 | none within the search range |
| Kita 225 kV | 400 | none within the search range |
| Bamako Kodialani 225 kV | 353 | thermal limit on TR_BAL_150_30 |
| Gouina 225 kV | 300 | thermal limit on LN_MAN_KAY_225 |
| Kayes Medine 225 kV | 294 | thermal limit on LN_MAN_KAY_225 |
| Felou 225 kV | 294 | thermal limit on LN_MAN_KAY_225 |
| Bamako Kodialani 150 kV | 288 | thermal limit on TR_KOD_225_150 |
| Bamako Balingue 150 kV | 262 | thermal limit on LN_KAL_SIR_150 |
| Bamako Sirakoro 150 kV | 259 | thermal limit on LN_KAL_SIR_150 |
| Bamako Kalabancoro 150 kV | 225 | thermal limit on LN_KOD_KAL_150 |
| Bamako Balkou 30 kV | 197 | thermal limit on LN_BAL_BLK_30 |
| Bamako Balingue 30 kV | 197 | thermal limit on TR_BAL_150_30 |
| Bamako Kalabancoro 30 kV | 194 | thermal limit on TR_KAL_150_30 |
| Bamako Lafia 150 kV | 191 | thermal limit on LN_KOD_LAF_150 |
| Bamako Lafiabougou 30 kV | 147 | thermal limit on TR_LAF_150_30 |
| Bamako Sotuba 30 kV | 131 | thermal limit on LN_BAL_SOT_30 |
| Bamako DCO 30 kV | 109 | thermal limit on LN_LAF_DCO_30 |
| Segou 150 kV | 87.5 | thermal limit on TR_BAL_150_30 |
| Bamako Darsalam 30 kV | 81.2 | overvoltage at BUS_DARSALAM_30 |
| Koutiala 225 kV | 78.1 | thermal limit on TR_SEG_225_150 |
| Sikasso 225 kV | 78.1 | thermal limit on TR_SEG_225_150 |
| Bougouni 225 kV | 75 | thermal limit on TR_BAL_150_30 |
| Segou 225 kV | 71.9 | thermal limit on TR_BAL_150_30 |
| Fana 150 kV | 71.9 | overvoltage at BUS_FANA_150 |
| Bamako Badalabougou 30 kV | 65.6 | overvoltage at BUS_BADALABOUGOU_30 |
| Kita 33 kV | 53.1 | thermal limit on TR_KIT_225_33 |
| Bamako Sirakoro 30 kV | 40.6 | thermal limit on TR_SIR_150_30 |
| Selingue 150 kV | 40.6 | no solution |
| Kati 30 kV | 37.5 | overvoltage at BUS_KATI_30 |
| Kayes 30 kV | 31.2 | thermal limit on TR_KAY_225_30 |
| Segou 30 kV | 28.1 | thermal limit on TR_SEG_150_30 |
| Sikasso 33 kV | 25 | thermal limit on TR_SIK_225_33 |
| Bamako Kodialani 30 kV | 25 | thermal limit on TR_KOD_150_30 |
| Koutiala 33 kV | 18.8 | thermal limit on TR_KOU_225_33 |
| Koulikoro 30 kV | 15.6 | overvoltage at BUS_KOULIKORO_30 |
| Segou 63 kV | 9.4 | thermal limit on TR_SEG_150_63 |
| Fana 30 kV | 9.4 | thermal limit on TR_FAN_150_30 |
| Pointe A 63 kV | 9.4 | thermal limit on TR_SEG_150_63 |
| Selingue 63 kV | 6.2 | thermal limit on TR_SEL_150_63 |
| Yanfolila 63 kV | 6.2 | overvoltage at BUS_YANFOLILA_63 |
| Bougouni 33 kV | 6.2 | thermal limit on TR_BOU_225_33 |
| Niono 63 kV | 3.1 | overvoltage at BUS_NIONO_63 |

## Grid strength at the solar plants

Kita runs; the others are planned or under construction.

| Plant | MW | Short-circuit power, MVA | Ratio | Grid |
|---|---|---|---|---|
| Sikasso | 40 | 130 | 3.24 | weak |
| Segou | 33 | 126 | 3.82 | weak |
| Sanankoroba | 160 | 1,200 | 7.5 | moderate |
| Kita | 40 | 306 | 7.64 | moderate |
| Safo | 40 | 594 | 14.8 | strong |

## Village with solar, battery and diesel

| Design | Solar, kW | Battery, kWh | Litres per kWh | Solar lost, % | Not served, % |
|---|---|---|---|---|---|
| diesel only | 0 | 0 | 0.478 | 0 | 0 |
| solar and diesel, no battery | 150 | 0 | 0.37 | 59.8 | 0 |
| solar, battery and diesel | 150 | 320 | 0.25 | 0 | 0.14 |
| solar, battery, diesel sized to peak | 150 | 320 | 0.263 | 0 | 0.24 |
| solar heavy, large battery | 250 | 700 | 0.156 | 0.1 | 0 |

## How the models were checked

- **Dynamics.** The equations exist in Modelica and in Python. The Modelica files were
  compiled and run with rumoca 0.11.1; in 4 cases the two frequency curves are never more
  than 0.0003 Hz apart. OpenModelica itself was not available.
- **Solar inverters.** The Simscape Electrical model ran in MATLAB R2026a and agrees with
  the Python version in all 18 cases, including the one where the plant loses its hold on
  a weak grid.
- **PowerFactory** was not run, for want of a licence. The network file written for it was
  read back and compared with its source.
