within MaliEnergy.Components;
model AggregateLoad "Demand that follows the frequency and is cut when it falls too far"

  parameter Modelica.Units.SI.Power Pnom = 400e6 "Demand at nominal frequency";
  parameter Real kf(unit = "1") = 1.5
    "Per cent less demand per per cent less frequency";
  parameter Modelica.Units.SI.Frequency fNom = 50 "Nominal frequency";
  parameter Boolean underFrequencyShedding = true "Whether the relays are in service";
  parameter Real shedStages[:] = {49.0, 48.8, 48.6, 48.4, 48.2, 48.0, 47.8, 47.6}
    "Frequency at which each stage cuts, in hertz";
  parameter Real shedFraction[:] = {0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05}
    "Share of the demand each stage cuts";

  Modelica.Blocks.Interfaces.RealInput f(unit = "Hz") "System frequency"
    annotation (Placement(transformation(extent = {{-120, -20}, {-80, 20}})));
  Modelica.Blocks.Interfaces.RealOutput P(unit = "W") "Demand"
    annotation (Placement(transformation(extent = {{100, -20}, {140, 20}})));
  Modelica.Blocks.Interfaces.RealOutput shed(unit = "1") "Share of the demand that is cut"
    annotation (Placement(transformation(extent = {{100, -80}, {140, -40}})));

  Boolean stageTripped[size(shedStages, 1)](each start = false, each fixed = true)
    "A stage that has cut stays cut";

equation
  for i in 1:size(shedStages, 1) loop
    stageTripped[i] = pre(stageTripped[i]) or (underFrequencyShedding and f < shedStages[i]);
  end for;
  shed = sum(if stageTripped[i] then shedFraction[i] else 0.0
             for i in 1:size(shedStages, 1));
  P = Pnom * (1 - shed) * (1 + kf * (f - fNom) / fNom);

  annotation (Documentation(info = "<html>
<p>
Eight stages of five per cent, from 49.0 Hz down to 47.6 Hz. The settings of the
Malian relays are not published; these are typical of the region.
</p>
</html>"));
end AggregateLoad;
