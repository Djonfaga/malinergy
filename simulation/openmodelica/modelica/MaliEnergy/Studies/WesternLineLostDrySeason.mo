within MaliEnergy.Studies;
model WesternLineLostDrySeason
  "The line from the west lost at the evening peak in April"
  // Written by mali_openmodelica.generate from build/mali_case.json.
  extends MaliEnergy.Systems.InterconnectedFrequency(
    Sbase = 500000000.0,
    Hsys = 1.83578,
    Pdemand = 538030000.0,
    Phydro = 20590000.0,
    Pthermal = 350070000.0,
    Psolar = 0.0,
    Pimport = 167370000.0,
    hydroCapacity = 20590000.0,
    thermalCapacity = 396520000.0,
    Ptrip = 154670000.0,
    tTrip = 5.0,
    solarProvidesResponse = false);
  annotation (experiment(StopTime = 60, Interval = 0.01, Tolerance = 1e-8));
end WesternLineLostDrySeason;
