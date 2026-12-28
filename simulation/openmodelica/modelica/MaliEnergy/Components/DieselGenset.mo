within MaliEnergy.Components;
model DieselGenset "Diesel set with a minimum load and its fuel"

  parameter Modelica.Units.SI.Power Prated = 100e3 "Rated power";
  parameter Real minLoad(unit = "1") = 0.30 "Lowest load the engine tolerates";
  parameter Real fuelNoLoad = 0.08 "Litres per hour and kilowatt of rating, without load";
  parameter Real fuelSlope = 0.25 "Litres per kilowatt hour produced";
  parameter Modelica.Units.SI.Time Tgov = 1.5 "Time constant of the governor";

  Modelica.Blocks.Interfaces.RealInput Pdemand(unit = "W") "Power asked for"
    annotation (Placement(transformation(extent = {{-120, -20}, {-80, 20}})));
  Modelica.Blocks.Interfaces.BooleanInput running "Start command"
    annotation (Placement(transformation(extent = {{-120, 40}, {-80, 80}})));
  Modelica.Blocks.Interfaces.RealOutput P(unit = "W", start = 0, fixed = true)
    "Power delivered"
    annotation (Placement(transformation(extent = {{100, 20}, {140, 60}})));
  Modelica.Blocks.Interfaces.RealOutput fuelLitres(start = 0, fixed = true)
    "Fuel burnt since the start, in litres"
    annotation (Placement(transformation(extent = {{100, -60}, {140, -20}})));

  Modelica.Units.SI.Power Pcmd "Power asked for, within the limits";
  Real runHours(start = 0, fixed = true) "Hours the engine has run";

equation
  Pcmd = if running then min(Prated, max(minLoad * Prated, Pdemand)) else 0;
  der(P) = (Pcmd - P) / Tgov;
  der(fuelLitres) = if running then
      (fuelNoLoad * Prated + fuelSlope * P) / 1000 / 3600 else 0;
  der(runHours) = if running then 1 / 3600 else 0;

  annotation (Documentation(info = "<html>
<p>
The fuel is a straight line over the output. The part that does not depend on the
output is why a large engine at low load is so expensive.
</p>
</html>"));
end DieselGenset;
