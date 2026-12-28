within MaliEnergy.Components;
model SystemFrequency
  "One rotating mass that stands for all machines of the grid"

  parameter Modelica.Units.SI.Frequency fNom = 50 "Nominal frequency";
  parameter Real Hsys(unit = "s") = 1.84
    "Inertia constant of the running machines, on Sbase";
  parameter Modelica.Units.SI.Power Sbase = 500e6
    "Rating the inertia constant refers to";

  Modelica.Blocks.Interfaces.RealInput Pgen(unit = "W")
    "Total generation" annotation (Placement(transformation(extent = {{-120, 40}, {-80, 80}})));
  Modelica.Blocks.Interfaces.RealInput Pload(unit = "W")
    "Total demand" annotation (Placement(transformation(extent = {{-120, -80}, {-80, -40}})));
  Modelica.Blocks.Interfaces.RealOutput f(unit = "Hz", start = fNom, fixed = true)
    "System frequency" annotation (Placement(transformation(extent = {{100, -20}, {140, 20}})));

equation
  2 * Hsys * Sbase / fNom * der(f) = Pgen - Pload;

  annotation (Documentation(info = "<html>
<p>
<code>Hsys * Sbase</code> is the energy stored in the rotating machines. Solar
plants add nothing to it: each running machine they replace makes the frequency
fall faster after a loss. How the demand itself reacts to the frequency is part
of <code>AggregateLoad</code>.
</p>
</html>"));
end SystemFrequency;
