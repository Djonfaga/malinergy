# PowerFactory: the network as an import file

PowerFactory needs a licence, so it has not been run. This package writes the network in
the format it imports (DGS), checks the file, and brings the scripts that would run the
studies there.

```bash
pip install -e simulation/core -e simulation/powerfactory
cd simulation/powerfactory
mali-powerfactory --output build     # writes and checks one file per typical hour
pytest
```

`docs/importing.md` describes the import.

## What is checked

`verify.py` reads the file back and compares it with its source:

- every busbar, line, transformer, capacitor and load is there;
- every reference points to an object that exists, every row is as long as its header;
- resistances and reactances are unchanged;
- the generation adds up to the case. PowerFactory multiplies the output of a machine by
  the number of machines, so a station's total in that field would be counted several
  times;
- there is one balancing machine.

Two tests damage a file on purpose and expect the check to fail.
