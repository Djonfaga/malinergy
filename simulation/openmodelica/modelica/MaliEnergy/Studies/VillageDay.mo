within MaliEnergy.Studies;
model VillageDay "One year in a village, hour by hour"
  extends Modelica.Icons.Example;

  Systems.VillageMinigrid village;
  Modelica.Blocks.Sources.CombiTimeTable profiles(
    tableOnFile = true,
    tableName = "profiles",
    fileName = "village_profiles.txt",
    columns = {2, 3},
    extrapolation = Modelica.Blocks.Types.Extrapolation.Periodic)
    "Sun and demand, written by mali_openmodelica.generate";

equation
  connect(profiles.y[1], village.irradiance);
  connect(profiles.y[2], village.loadShape);

  annotation (experiment(StopTime = 86400, Interval = 60));
end VillageDay;
