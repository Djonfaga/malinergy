within MaliEnergy.Systems;
model InterconnectedFrequency
  "Frequency of the Malian grid after a sudden loss of power"

  // The defaults are the April evening peak of 2024 and the loss of the line from
  // the west. MaliEnergy.Studies holds the cases that were studied; both are
  // written from build/mali_case.json by mali_openmodelica.generate.

  parameter Modelica.Units.SI.Power Sbase = 500e6 "System base";
  parameter Real Hsys(unit = "s") = 1.84 "Inertia constant of the running machines";
  parameter Modelica.Units.SI.Power Pdemand = 538e6 "Demand";
  parameter Modelica.Units.SI.Power Phydro = 20.6e6 "Hydro output";
  parameter Modelica.Units.SI.Power Pthermal = 350.1e6 "Engine output";
  parameter Modelica.Units.SI.Power Psolar = 0 "Solar output";
  parameter Modelica.Units.SI.Power Pimport = 167.4e6 "Power arriving over lines";
  parameter Modelica.Units.SI.Power hydroCapacity = 20.6e6
    "What the running hydro machines could give";
  parameter Modelica.Units.SI.Power thermalCapacity = 396e6
    "What the running engines could give";
  parameter Modelica.Units.SI.Power Ptrip = 154.7e6 "Power that is lost";
  parameter Modelica.Units.SI.Time tTrip = 5 "Time of the loss";
  parameter Boolean solarProvidesResponse = false
    "Whether the solar plants hold a reserve";
  parameter Real solarHeadroom(unit = "1") = 0.10 "Size of that reserve";

  Components.SystemFrequency grid(Sbase = Sbase, Hsys = Hsys);
  Components.SynchronousUnit hydro(
    Prated = hydroCapacity, Pinit = Phydro / hydroCapacity, Tt = 2.0, rampLimit = 0.05);
  Components.SynchronousUnit thermal(
    Prated = thermalCapacity, Pinit = Pthermal / thermalCapacity, Tt = 6.0, rampLimit = 0.01);
  Components.PhotovoltaicPlant solar(
    Prated = if solarProvidesResponse then Psolar / (1 - solarHeadroom) else Psolar,
    headroom = solarHeadroom, fastFrequencyResponse = solarProvidesResponse);
  Components.AggregateLoad demand(Pnom = Pdemand);

  Modelica.Units.SI.Power Plost "Power removed by the event";

equation
  Plost = if time < tTrip then 0 else Ptrip;
  solar.irradiance = 1;
  grid.Pgen = hydro.P + thermal.P + solar.P + Pimport - Plost;

  connect(demand.P, grid.Pload);
  connect(grid.f, hydro.f);
  connect(grid.f, thermal.f);
  connect(grid.f, solar.f);
  connect(grid.f, demand.f);

  annotation (
    experiment(StartTime = 0, StopTime = 60, Tolerance = 1e-6, Interval = 0.01),
    Documentation(info = "<html>
<p>
Everything is in balance until <code>tTrip</code>. Then the frequency falls at a
speed set by the energy in the rotating machines, the governors add what is left
of their capacity, and the relays cut demand in steps.
</p>
<p>
A group of machines that gives nothing needs a capacity above zero all the same;
the generated cases use one kilowatt.
</p>
</html>"));
end InterconnectedFrequency;
