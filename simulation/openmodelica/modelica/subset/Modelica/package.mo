within ;
package Modelica "The few definitions of the Modelica Standard Library that MaliEnergy uses"
  // For checking MaliEnergy with a compiler that does not come with the standard
  // library. With OpenModelica, load the real library instead of this file.
  package Icons
    partial package Package end Package;
    partial package ExamplesPackage end ExamplesPackage;
    partial model Example end Example;
  end Icons;
  package Units
    package SI
      type Power = Real(final quantity = "Power", final unit = "W");
      type Energy = Real(final quantity = "Energy", final unit = "J");
      type Time = Real(final quantity = "Time", final unit = "s");
      type Frequency = Real(final quantity = "Frequency", final unit = "Hz");
    end SI;
  end Units;
  package Blocks
    package Interfaces
      connector RealInput = input Real;
      connector RealOutput = output Real;
      connector BooleanInput = input Boolean;
    end Interfaces;
  end Blocks;
  annotation (version = "4.0.0");
end Modelica;
