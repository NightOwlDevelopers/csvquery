# Query syntax

`select` accepts a comma-separated column list and an optional `--where` expression
comparing column names to literals. Aggregates use `--agg` with `--agg-column`.

Schema inference samples the first rows of the file to guess numeric vs string columns.
