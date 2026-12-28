within MaliEnergy.Components;
model BatteryStorage "Battery with a limited converter and losses"

  parameter Modelica.Units.SI.Power Prated = 1e6 "Converter rating";
  parameter Modelica.Units.SI.Energy Erated = 4 * 3600e3 "Energy when full";
  parameter Real socInit(unit = "1") = 0.6 "State of charge at the start";
  parameter Real socMin(unit = "1") = 0.15 "Lowest state of charge, for a long life";
  parameter Real socMax(unit = "1") = 0.95 "Highest state of charge";
  parameter Real etaCharge(unit = "1") = 0.95 "Efficiency when charging";
  parameter Real etaDischarge(unit = "1") = 0.95 "Efficiency when discharging";
  parameter Modelica.Units.SI.Time Tconv = 0.5 "Time constant of the converter";

  Modelica.Blocks.Interfaces.RealInput Pdemand(unit = "W")
    "Power asked for, positive when discharging"
    annotation (Placement(transformation(extent = {{-120, -20}, {-80, 20}})));
  Modelica.Blocks.Interfaces.RealOutput P(unit = "W", start = 0, fixed = true)
    "Power delivered"
    annotation (Placement(transformation(extent = {{100, -20}, {140, 20}})));
  Modelica.Blocks.Interfaces.RealOutput soc(unit = "1", start = socInit, fixed = true)
    "State of charge"
    annotation (Placement(transformation(extent = {{100, -80}, {140, -40}})));

  Modelica.Units.SI.Power Pcmd "Power asked for, within the limits";

equation
  Pcmd = if Pdemand > 0 then
           (if soc > socMin then min(Pdemand, Prated) else 0)
         else
           (if soc < socMax then max(Pdemand, -Prated) else 0);
  der(P) = (Pcmd - P) / Tconv;
  der(soc) = (if P > 0 then -P / etaDischarge else -P * etaCharge) / Erated;

  annotation (Documentation(info = "<html>
<p>
The limits of the state of charge decide how long the battery lasts: one that is
emptied every night has to be replaced within a few years.
</p>
</html>"));
end BatteryStorage;
