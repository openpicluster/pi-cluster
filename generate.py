#!/usr/bin/env python3
import json
import os
from pathlib import Path
import re
import subprocess
import textwrap


def main():
    root = Path(__file__).resolve().parent
    credentials = {}
    for line in (root / "secrets.env").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        credentials[key.strip()] = value

    if "USER_PASSWORD" in credentials:
        if not credentials["USER_PASSWORD"]:
            raise ValueError("USER_PASSWORD must not be empty")
        credentials["PASSWORD_HASH"] = subprocess.run(
            ["openssl", "passwd", "-6", "-stdin"],
            input=credentials["USER_PASSWORD"] + "\n",
            text=True,
            capture_output=True,
            check=True,
        ).stdout.strip()

    templates = {
        path.relative_to(root / "templates"): path.read_text()
        for path in (root / "templates").rglob("*")
        if path.is_file()
    }
    os.umask(0o077)
    key_path = root / "out" / "id_ed25519"
    key_path.parent.mkdir(parents=True, exist_ok=True)
    if not key_path.exists() and not key_path.with_suffix(".pub").exists():
        print(f"No ssh keys present. Create new key: {key_path}")
        subprocess.run(
            ["ssh-keygen", "-t", "ed25519", "-N", "", "-C", "raspberry-pi-cluster",
             "-f", str(key_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    else:
        print(f"Reuse existing ssh key: {key_path}")

    credentials["SSH_PRIVATE_KEY"] = key_path.read_text()
    credentials["SSH_PUBLIC_KEY"] = key_path.with_suffix(".pub").read_text().strip()
    credentials["RPIMONITOR_DAEMON_CONF"] = (root / "monitoring" / "daemon.conf").read_text()

    nodes = json.loads((root / "cluster-config.json").read_text())
    credentials["CLUSTER_HOSTS"] = "\n".join(
        f"{n['ethernet_address'].split('/')[0]}  {n['hostname']}" for n in nodes
    )

    outputs = {}
    for node in nodes:
        name = node["hostname"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
            raise ValueError(f"Invalid node name: {name!r}")
        if name in outputs:
            raise ValueError(f"Duplicate node name: {name}")
        values = {**credentials, **{key.upper(): value for key, value in node.items()}}
        values["NODE_NAME"] = name

        def replace(match):
            key = match.group(2).strip()
            if key not in values:
                raise ValueError(f"Unknown placeholder: {key}")
            if match.group(1) is not None:
                return textwrap.indent(str(values[key]).rstrip("\n"), match.group(1))
            # Inline placeholders sit inside YAML double-quoted strings.
            return json.dumps(str(values[key]), ensure_ascii=False)[1:-1]

        outputs[name] = {
            path: re.sub(r"(?m)(^[ \t]+)?\{\{(.*?)\}\}", replace, template)
            for path, template in templates.items()
        }

    for name, files in outputs.items():
        folder = root / "out" / name
        folder.mkdir(parents=True, exist_ok=True)
        folder.chmod(0o700)
        for path, content in files.items():
            target = folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        print(f"Generated {folder}")

if __name__ == "__main__":
    main()
