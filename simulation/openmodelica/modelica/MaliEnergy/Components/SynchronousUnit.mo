within MaliEnergy.Components;
model SynchronousUnit
  "Group of machines with a governor and a limited rate of change"

  parameter Modelica.Units.SI.Power Prated = 40e6 "Power the running machines can give";
  parameter Real Pinit(unit = "1") = 0.7 "Output before the event, per unit of Prated";
  parameter Real droop(unit = "1") = 0.04 "Governor droop";
  parameter Modelica.Units.SI.Time Tg = 0.2 "Time constant of the valve";
  parameter Modelica.Units.SI.Time Tt = 4.0 "Time constant of the turbine or engine";
  parameter Real rampLimit(unit = "1/s") = 0.02
    "Fastest change of the valve, per unit of Prated per second";
  parameter Modelica.Units.SI.Frequency fNom = 50 "Nominal frequency";

  Modelica.Blocks.Interfaces.RealInput f(unit = "Hz") "Measured frequency"
    annotation (Placement(transformation(extent = {{-120, -20}, {-80, 20}})));
  Modelica.Blocks.Interfaces.RealOutput P(unit = "W") "Electrical output"
    annotation (Placement(transformation(extent = {{100, -20}, {140, 20}})));

  Real Pref(unit = "1") "Position the governor asks for";
  Real Pvalve(unit = "1", start = Pinit, fixed = true) "Position of the valve";
  Real Pmech(unit = "1", start = Pinit, fixed = true) "Mechanical power";

equation
  Pref = min(1.0, max(0.0, Pinit - (f - fNom) / fNom / droop));
  der(Pvalve) = min(rampLimit, max(-rampLimit, (Pref - Pvalve) / Tg));
  der(Pmech) = (Pvalve - Pmech) / Tt;
  P = Pmech * Prated;

  annotation (Documentation(info = "<html>
<p>
A machine that already gives <code>Prated</code> has nothing left to add. That is
the usual state of the Malian machines at the evening peak, so the difference
between <code>Pinit</code> and 1 matters more than the droop.
</p>
</html>"));
end SynchronousUnit;
