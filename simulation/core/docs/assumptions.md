# Assumptions

Each entry says what is assumed, why, and what would replace it.

## Demand

**Level: delivered plus undelivered energy.** The annual report 2024 gives 1,514 GWh
delivered to the distribution network of the interconnected grid (p. 86) and 1,699 GWh
not delivered (p. 46). The study takes the sum as the demand at the 15 kV feeders.
How the utility estimates the second figure is not documented, and it is larger than
the first. Everything that depends on the level of demand depends on it: the need for
fuel, the peak, the overloads. *Replace with:* measured load curves of feeders that
were not cut.

**Share of each town.** Follows the energy sold there. Inside Bamako the sales of each
agency are shared between the nearest substations (`load_centres.csv`). *Replace
with:* readings of the 15 kV feeders.

**Shape of the day.** No hourly curve is published. The shape comes from typical curves
per kind of customer and a cooling load that follows the heat with a delay of four
hours. It puts the peak at 19:00 to 20:00. *Replace with:* the control centre's
records.

**Losses.** The energy balance on p. 86 gives 18.9 % between the plants and the meters,
of which 10.3 % before the 15 kV network. The lines and transformers modelled here
account for 5.8 %; the rest belongs to parts the tables do not contain. It is added to
the demand of the busbars, so the network carries the current it causes.

## Plants

**Mali's part of the shared dams:** 52 % of Manantali, 45 % of Félou, 34 % of Gouina.
The first follows from the 131 MW the utility names for the time before Gouina, the
last from the rise to 178.6 MW in 2022.

**Water.** Monthly production of 2024, plant by plant. A wet or a dry year would look
different.

**Engines** are available 92 % of the time. In reality many stood still for lack of
fuel or repair; that is the point of the comparison in `pypsa`.

**Fuel prices** follow from the fuel bills and litres of 2023 and 2024: two equations,
two prices, under the assumption that they did not change between the years.

**Machine data** such as inertia, reactances and governor settings are typical values
for the size. They decide the frequency study. *Replace with:* test reports.

## Network

**Lines.** Routes and lengths are mapped, wire sections are named in the report, and
the electrical values are calculated from wire and tower geometry. At 40 °C an
overhead wire carries about 7 % less than in the catalogue; that lower value is used.

**Transformers.** The total of each voltage level is official (482.5 MVA from 225, 150
and 63 kV). How it is spread over the substations is estimated, and so are the
impedances. Overloads of single transformers depend on this.

**Capacitors and coils.** The utility was adding capacitor banks in ten substations in
2024. Their sizes, and the size of the coils that hold down the voltage at night, are
estimated.

**30 kV network of Bamako.** The connections come from the list of interruptions; the
routes and the switches that stay open are assumptions.

## Sun

The hourly model uses the position of the sun, the turbidity of the air measured over
years, and a monthly factor for clouds. It describes a typical year. Against the
meters of Kita it is within one per cent for 2024, too low in the dry months and too
high in the rainy season.
