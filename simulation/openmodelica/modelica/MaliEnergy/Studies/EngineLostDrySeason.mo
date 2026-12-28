within MaliEnergy.Studies;
model EngineLostDrySeason
  "One engine lost at the evening peak in April"
  // Written by mali_openmodelica.generate from build/mali_case.json.
  extends MaliEnergy.Systems.InterconnectedFrequency(
    Sbase = 500000000.0,
    Hsys = 5.35008,
    Pdemand = 557550000.0,
    Phydro = 102780000.0,
    Pthermal = 442070000.0,
    Psolar = 0.0,
    Pimport = 12700000.0,
    hydroCapacity = 102780000.0,
    thermalCapacity = 488520000.0,
    Ptrip = 12500000.0,
    tTrip = 5.0,
    solarProvidesResponse = false);
  annotation (experiment(StopTime = 60, Interval = 0.01, Tolerance = 1e-8));
end EngineLostDrySeason;
