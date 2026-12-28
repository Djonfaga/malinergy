within MaliEnergy.Components;
model PhotovoltaicPlant
  "Solar plant behind an inverter, with or without a reserve for the frequency"

  parameter Modelica.Units.SI.Power Prated = 50e6 "Rated output";
  parameter Real derate(unit = "1") = 1.0 "Share left after losses from heat";
  parameter Boolean fastFrequencyResponse = false
    "Run below the possible output so the plant can add power when needed";
  parameter Real headroom(unit = "1") = 0.10 "Share of the possible output held back";
  parameter Real droop(unit = "1") = 0.04 "Droop of the response";
  parameter Modelica.Units.SI.Time Tinv = 0.05 "Time constant of the inverter";
  parameter Modelica.Units.SI.Frequency fNom = 50 "Nominal frequency";

  Modelica.Blocks.Interfaces.RealInput irradiance(unit = "1")
    "Sun on the panels, per unit of 1000 W/m2"
    annotation (Placement(transformation(extent = {{-120, 40}, {-80, 80}})));
  Modelica.Blocks.Interfaces.RealInput f(unit = "Hz") "Measured frequency"
    annotation (Placement(transformation(extent = {{-120, -80}, {-80, -40}})));
  Modelica.Blocks.Interfaces.RealOutput P(unit = "W") "Electrical output"
    annotation (Placement(transformation(extent = {{100, -20}, {140, 20}})));

  Real Pavailable(unit = "1") "What the sun allows";
  Real Pset(unit = "1") "What the plant is asked for";
  Real Pout(unit = "1") "What it gives";

initial equation
  Pout = Pset;

equation
  Pavailable = min(1.0, irradiance * derate);
  Pset = if fastFrequencyResponse then
           min(Pavailable, max(0.0, Pavailable * (1 - headroom - (f - fNom) / fNom / droop)))
         else
           Pavailable;
  der(Pout) = (Pset - Pout) / Tinv;
  P = Pout * Prated;

  annotation (Documentation(info = "<html>
<p>
Without a reserve, as plants run today, a solar plant does nothing when the
frequency falls. The reserve costs its share of the energy in every sunny hour and
acts within a tenth of a second.
</p>
</html>"));
end PhotovoltaicPlant;
