# Benchmark: six tools, one grid

Every tool reads the same file, `core/build/mali_case.json`. A difference between two
results is therefore a difference between two tools. This package compares them and
collects all results.

```bash
mali-benchmark --sections all
```

| Section | What it writes |
|---|---|
| `results` | [RESULTS.md](../RESULTS.md) and `results.json`, from the files the studies left |
| `findings` | The findings, each with its evidence and with what it depends on |
| `capability` | What each tool can do, does in part, or made us write ourselves |
| `effort` | How much code each tool needed and what it takes to install it |
| `compare` | The same load flow in several tools, if their results are there |
| `figures` | Six pictures, each with its numbers beside it as CSV |

## Rules it follows

- A tool that did not run is shown as "not run". Nothing is filled in.
- A finding is only written if the file behind it exists. Otherwise it is reported as
  missing.
- Only one finding is called `measured`: the output of the Kita solar plant, which can be
  held against a meter. The others are `derived` from official figures, `modelled`, or
  `illustrative` where the inputs are estimates.
- The weights behind the capability score are a judgement. They stand in `capability.py`
  and can be changed there.
