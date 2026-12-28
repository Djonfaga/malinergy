within MaliEnergy.Systems;
model VillageMinigrid "Solar panels, battery and diesel set of a village"

  parameter Modelica.Units.SI.Power Ppv = 150e3 "Solar panels";
  parameter Modelica.Units.SI.Power Pdiesel = 100e3 "Diesel set";
  parameter Modelica.Units.SI.Power Pbattery = 80e3 "Battery converter";
  parameter Modelica.Units.SI.Energy Ebattery = 320e3 * 3600 "Battery energy";
  parameter Modelica.Units.SI.Power Ppeak = 120e3 "Highest demand";
  parameter Real socStartDiesel(unit = "1") = 0.25
    "State of charge below which the diesel set starts";
  parameter Real socStopDiesel(unit = "1") = 0.60
    "State of charge at which it stops again";

  Modelica.Blocks.Interfaces.RealInput irradiance(unit = "1")
    "Sun on the panels, per unit of 1000 W/m2";
  Modelica.Blocks.Interfaces.RealInput loadShape(unit = "1") "Demand, per unit of the peak";

  Components.PhotovoltaicPlant pv(Prated = Ppv, derate = 0.88);
  Components.BatteryStorage battery(Prated = Pbattery, Erated = Ebattery);
  Components.DieselGenset genset(Prated = Pdiesel);

  Modelica.Units.SI.Power Pload "Demand";
  Modelica.Units.SI.Power Pnet "Demand the panels do not cover";
  Modelica.Units.SI.Power Pcurtailed "Solar power nobody can use";
  Modelica.Units.SI.Power Punserved "Demand nobody can cover";
  Boolean powerShort "Demand above what the battery converter can give";

equation
  pv.irradiance = irradiance;
  pv.f = 50;
  Pload = Ppeak * loadShape;
  Pnet = Pload - pv.P;

  // Two reasons to start the engine. An empty battery is the obvious one. The other:
  // the converter is smaller than the evening peak, so even a full battery cannot
  // carry the village alone.
  powerShort = Pnet > Pbattery;
  genset.running = battery.soc < socStartDiesel or powerShort
                   or (pre(genset.running) and battery.soc < socStopDiesel);
  genset.Pdemand = Pnet;
  battery.Pdemand = Pnet - genset.P;

  Pcurtailed = max(0, -(Pload - pv.P - genset.P - battery.P));
  Punserved = max(0, Pload - pv.P - genset.P - battery.P);

  annotation (
    experiment(StartTime = 0, StopTime = 86400, Tolerance = 1e-6, Interval = 60),
    Documentation(info = "<html>
<p>
The panels serve the village first, the battery takes the difference. The diesel set
starts when the battery is low or too weak and stops when the battery has recovered.
The gap between the two thresholds keeps the engine from starting again and again.
</p>
</html>"));
end VillageMinigrid;
