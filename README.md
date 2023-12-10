# csvquery

Shell-oriented engine for querying CSV files: infer schema, project columns,
filter rows, and run simple aggregates without loading a database.

## Layout

Python package lives under `lib/csvquery/` (not `src/`). Sample inputs are in
`samples/`. Design notes are in `doc/`.

## Install

```bash
pip install .
```

## CLI

```bash
csvquery schema --csv samples/sales.csv --format json
csvquery select --csv samples/sales.csv --columns region,amount --where "amount > 10"
csvquery --help
```

## License

MIT — see [LICENSE](LICENSE).

## Repository

https://github.com/NightOwlDevelopers/csvquery
