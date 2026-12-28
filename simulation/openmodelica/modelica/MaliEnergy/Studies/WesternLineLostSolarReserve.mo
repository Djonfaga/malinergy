within MaliEnergy.Studies;
model WesternLineLostSolarReserve
  "The same with solar plants that hold a tenth in reserve"
  // Written by mali_openmodelica.generate from build/mali_case.json.
  extends MaliEnergy.Systems.InterconnectedFrequency(
    Sbase = 500000000.0,
    Hsys = 0.33168,
    Pdemand = 455220000.0,
    Phydro = 20590000.0,
    Pthermal = 0.0,
    Psolar = 250000000.0,
    Pimport = 195420000.0,
    hydroCapacity = 20590000.0,
    thermalCapacity = 54390000.0,
    Ptrip = 182720000.0,
    tTrip = 5.0,
    solarProvidesResponse = true);
  annotation (experiment(StopTime = 60, Interval = 0.01, Tolerance = 1e-8));
end WesternLineLostSolarReserve;
