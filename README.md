# haql-lasio — LAS Well Log File Reader

Zero-dependency LAS 2.0 parser for well log data.

## Usage

```python
from haql_lasio import LasReader

las = LasReader("well.las").read()

print(f"Well: {las.well.get('WELL')}")
print(f"Curves: {[c.name for c in las.curves]}")
print(f"Depth range: {las.well.get('STRT')} - {las.well.get('STOP')} ft")

gr = las.values("GR")   # API
rhob = las.values("RHOB")  # g/cc
depth = las.depth()
```

## Supported Format

- LAS 2.0 sections: `~V`, `~W`, `~C`, `~P`, `~O`, `~A`
- Space/comma delimited ASCII data
- Null values, wrapped lines
- EBCDIC text headers

## Data Access

```python
las.curve_names()    # ["DEPT", "GR", "RES", ...]
las.depth()          # depth column
las.values("GR")     # GR values list
las.well["STRT"]     # start depth
las.well["COMP"]     # company name
```

## Repository

```
haql-lab/haql-lasio
```

## License

MIT. See [LICENSE](LICENSE).
