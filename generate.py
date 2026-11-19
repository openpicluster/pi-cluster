#!/usr/bin/env python3
from ipaddress import IPv4Interface
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from textwrap import indent

ROOT_PATH = Path(__file__).resolve().parent
TEMPLATES_PATH = ROOT_PATH / "templates"
FILES_PATH = TEMPLATES_PATH / "files"
OUT_PATH = ROOT_PATH / "out"
SSH_FILENAME = "id_ed25519"


def main():
    OUT_PATH.mkdir(parents=True, exist_ok=True)
    cleanup()

    secrets = read_secrets()
    templates = {
        file.name: file.read_text(encoding="utf-8")
        for file in TEMPLATES_PATH.iterdir()
        if file.is_file()
    }

    secrets.update(get_or_generate_ssh_key())

    nodes = json.loads((ROOT_PATH / "cluster-config.json").read_text())
    assert_valid_nodes(nodes)

    shared = {
        "CLUSTER_HOSTS": "\n".join(
            f"{pi['ethernet_address'].split('/')[0]} {pi['hostname']}"
            for pi in nodes
        )
    }

    for pi in nodes:
        hostname = pi["hostname"]
        values = {**secrets, **shared, **pi}

        warn_mismatch(templates, values)

        for filename, template in templates.items():
            result = render(template, values)
            write_file(OUT_PATH / hostname / filename, result)

        print(f"Generated configuration {OUT_PATH / hostname}")
    print_network_info(nodes)
    write_ssh_config(nodes)


def warn_mismatch(templates: dict[str, str], values: dict):
    value_keys = {key.upper() for key in values}
    template_placeholders = {
        placeholder
        for template in templates.values()
        for placeholder in re.findall(r"{{([^{}]*)}}", template)
        if not placeholder.startswith("files/")
    }
    for key in sorted(value_keys - template_placeholders):
        print(f"Warning: no template placeholder for {key}")
    for placeholder in sorted(template_placeholders - value_keys):
        print(
            f"Warning: no value for template placeholder {{{{{placeholder}}}}}")


def render(template: str, values: dict) -> str:
    values = {key.upper(): value for key, value in values.items()}
    lines = []
    for line in template.splitlines(keepends=True):
        indent = line[:len(line) - len(line.lstrip(" "))]

        def replace(match):
            key = match[1]
            if key.startswith("files/"):
                filename = key.removeprefix("files/")
                if not filename or filename in (".", "..") or "/" in filename:
                    raise ValueError(f"Expected a filename directly under files/: {key}")
                path = FILES_PATH / filename
                if path.is_symlink() or not path.is_file():
                    raise ValueError(f"Expected a regular file: {path}")
                value = path.read_text(encoding="utf-8")
            else:
                value = values.get(key, match[0])
            return value.replace("\n", "\n" + indent)

        line = re.sub(r"{{([^{}]*)}}", replace, line)
        lines.append(line)
    return "".join(lines)


def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with os.fdopen(
        os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600),
        "w", encoding="utf-8",
    ) as file:
        os.fchmod(file.fileno(), 0o600)
        file.write(content)


def read_secrets() -> dict:
    secrets = {}
    for line in (ROOT_PATH / "secrets.env").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        secrets[key.strip()] = value

    password = secrets.pop("USER_PASSWORD")
    if not password:
        raise ValueError("USER_PASSWORD must not be empty")
    secrets["PASSWORD_HASH"] = subprocess.run(
        ["openssl", "passwd", "-6", "-stdin"],
        input=password + "\n",
        text=True,
        capture_output=True,
        check=True,
    ).stdout.strip()
    return secrets


def get_or_generate_ssh_key() -> dict:
    file_path = ROOT_PATH / "ssh" / SSH_FILENAME
    if not file_path.exists() and not file_path.with_suffix(".pub").exists():
        print(f"No ssh keys present. Generated new key: {file_path}")
        file_path.parent.mkdir(parents=True, exist_ok=True)
        os.umask(0o077)
        subprocess.run(
            [
                "ssh-keygen", "-t", "ed25519", "-N", "",
                "-C", "raspberry-pi-cluster", "-f", str(file_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    else:
        print(f"Use existing ssh key: {file_path}")

    return {
        "SSH_PRIVATE_KEY": file_path.read_text(),
        "SSH_PUBLIC_KEY": file_path.with_suffix(".pub").read_text().strip(),
    }


def assert_valid_nodes(nodes):
    known = set()
    for pi in nodes:
        hostname = pi["hostname"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", hostname):
            raise ValueError(f"Invalid node name: {hostname!r}")
        if hostname in known:
            raise ValueError(f"Duplicate node name: {hostname}")
        known.add(hostname)


def cleanup():
    if OUT_PATH.is_symlink():
        raise ValueError(f"Refusing to clean a symlink: {OUT_PATH}")
    if not OUT_PATH.exists():
        return
    for path in OUT_PATH.iterdir():
        if path.is_symlink() or not path.is_dir():
            path.unlink()
        else:
            shutil.rmtree(path)


def print_network_info(nodes):
    first_ip_addr = nodes[0]["ethernet_address"]
    target = IPv4Interface(first_ip_addr)
    if target.network.prefixlen == 32:
        raise ValueError(f"No other usable host address in {target.network}")
    host = target.network.broadcast_address
    if target.network.prefixlen < 31:
        host -= 1
    if host == target.ip:
        host -= 1

    print("\nHost network settings to connect to the PI cluster:")
    print(indent(
        "Configure IPv4: Manually\n"
        f"IP Address:     {host}\n"
        f"Subnet Mask:    {target.netmask}\n"
        "Router:         Leave blank",
        "    ",
    ))
    print("Check that the recommended IP address is unused before applying it.")


def write_ssh_config(nodes):
    entries = []
    for node in nodes:
        entries.append(f"Host {node['hostname']}\n" + indent(
            f"HostName {IPv4Interface(node['ethernet_address']).ip}\n"
            "User pi\n"
            f'IdentityFile "{ROOT_PATH / "ssh" / SSH_FILENAME}"\n'
            "IdentitiesOnly yes",
            "    ",
        ))
    path = ROOT_PATH / "ssh" / "config"
    write_file(path, "\n\n".join(entries) + "\n")
    print(f"\nSSH config saved to {path}. Copy its contents into ~/.ssh/config to connect to your Pis.")


if __name__ == "__main__":
    main()
