# pi-cluster
Raspberry Pi Cluster

Run `python3 generate.py` (requires Python 3, OpenSSL, and `ssh-keygen`).
First copy `secrets.env.example` to `secrets.env` and replace the example values.
Define template variables in `secrets.env` using `KEY=value` lines, optionally
quoting values. Each key replaces its matching `{{KEY}}` placeholder. Use a single
line per value; blank lines and full-line comments are supported.

The script generates an unencrypted Ed25519 SSH key pair at `out/id_ed25519`
and `out/id_ed25519.pub` if neither file exists, preserving existing keys.
It supplies `SSH_PRIVATE_KEY` and `SSH_PUBLIC_KEY` to the user-data template,
installing the shared key pair for `pi` and authorizing its public key for SSH.

The script renders `templates/` into `out/<hostname>/` for each node in
`cluster-config.json`, overwriting matching output files.

## License

Copyright © 2026 Technische Hochschule Nürnberg Georg Simon Ohm

This work is licensed under [CC BY-SA 4.0](./LICENSE).
