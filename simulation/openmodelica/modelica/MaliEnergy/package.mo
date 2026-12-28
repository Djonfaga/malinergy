within ;
package MaliEnergy "Dynamic models of the Malian power system"
  extends Modelica.Icons.Package;

  annotation (
    uses(Modelica(version="4.0.0")),
    version="1.0.0",
    Documentation(info="<html>
<p>
Two questions a load flow cannot answer: what the frequency does in the seconds after
a line or an engine is lost, and how much fuel a village burns with panels, a battery
and a diesel set. The numbers come from <code>build/mali_case.json</code>, the file all
tools of this repository read.
</p>
</html>"));
end MaliEnergy;
