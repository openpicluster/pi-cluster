# pi-cluster
Raspberry Pi Cluster

Run `python3 generate.py` (requires Python 3).
First copy `secrets.env.example` to `secrets.env` and replace the example values.
Define template variables in `secrets.env` using `KEY=value` lines, optionally
quoting values. Each key replaces its matching `{{KEY}}` placeholder. Use a single
line per value; blank lines and full-line comments are supported.

The script renders `templates/` into `generated/<hostname>/` for each node in
`cluster-config.json`, overwriting matching output files.

## License

Copyright © 2026 Technische Hochschule Nürnberg Georg Simon Ohm

This work is licensed under [CC BY-SA 4.0](./LICENSE).
