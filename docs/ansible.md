# Using Ansible with the Pi Cluster

This document describes how to manage the OpenPi Cluster with Ansible, running commands and playbooks on all five Pis in parallel from your workstation.

## Prerequisites

1. **Ansible installed on your workstation** (not on the Pis).
   Use your system's package manager, for example `sudo apt install ansible` on Debian/Ubuntu
   or `brew install ansible` on macOS. On Windows, Ansible cannot run natively,
   but it can be used inside [WSL](https://learn.microsoft.com/windows/wsl/install) or a container
   (see [Windows control node](https://docs.ansible.com/projects/ansible/latest/os_guide/intro_windows.html#windows-control-node)).
   For detailed instructions, see the
   [official installation guide](https://docs.ansible.com/ansible/latest/installation_guide/installation_distros.html).

   Check the installation with:

   ```sh
   ansible --version
   ```

2. **SSH access to the nodes.** You must already be able to connect to the Pis via SSH,
   with the contents of the generated `ssh/config` (from `make generate`) in your `~/.ssh/config`.
   Ansible uses the same hostnames, so `ssh rpi-01` must work before you continue.

## Configuration

Create the following two files in the root directory of the repository.

### `hosts.ini`

```ini
[control_plane]
rpi-01

[nodes]
rpi-[02:05]

[cluster:children]
control_plane
nodes

[cluster:vars]
ansible_user=pi
```

| Group           | Hosts             |
| --------------- | ----------------- |
| `control_plane` | `rpi-01`          |
| `nodes`         | `rpi-02`to`rpi-05` |
| `cluster`       | all Pis           |

> The hostnames must match the `Host` entries in `ssh/config`. If the templates change
> (hostnames, user, number of Pis), update `hosts.ini` accordingly.

### `ansible.cfg`

```ini
[defaults]
inventory = hosts.ini
interpreter_python = auto_silent
```

- `inventory` - Ansible uses `hosts.ini` automatically when run from the repository root.
- `interpreter_python = auto_silent` - detects Python on the Pis without printing warnings.

## Verifying the Setup

Run all Ansible commands from the root directory of the repository.

1. Show the inventory as a graph to check that all groups and hosts are recognized:

   ```bash
   ansible-inventory --graph
   ```

   ```
   @all:
     |--@ungrouped:
     |--@cluster:
     |  |--@control_plane:
     |  |  |--rpi-01
     |  |--@nodes:
     |  |  |--rpi-02
     |  |  |  ...
     |  |  |--rpi-05
   ```

2. Ping all Pis to check that Ansible can connect to them:

   ```bash
   ansible cluster -m ping
   ```

   Every node should answer with `SUCCESS` and `"ping": "pong"`:

   ```
   rpi-01 | SUCCESS => {
       "changed": false,
       "ping": "pong"
   }
   ...
   ```

## Usage

### Ad-hoc commands

For one-off tasks, run a single command on a group of Pis:

```bash
ansible nodes -a "uptime"
ansible cluster -b -a "apt-get update"   # -b = run as root via sudo
```

See [Introduction to ad hoc commands](https://docs.ansible.com/ansible/latest/command_guide/intro_adhoc.html) for more examples.

### Playbooks

For tasks you want to repeat, write a playbook. A playbook is a YAML file that describes
which hosts to target and which tasks to run on them, in order.

Example `htop.yml`, which installs `htop` on all Pis:

```yaml
- name: Install htop on all Pis
  hosts: cluster
  become: true
  tasks:
    - name: Ensure htop is installed
      ansible.builtin.apt:
        name: htop
        state: present
        update_cache: true
```

- `hosts` - the group from `hosts.ini` to run on.
- `become: true` - runs the tasks as root via sudo.
- `tasks` - the steps to execute, each using an Ansible module (here `apt`).

Do a dry run first to see what would change, then run the playbook:

```bash
ansible-playbook htop.yml --check
ansible-playbook htop.yml
```

Running the playbook again changes nothing, because `htop` is already installed.
Ansible only makes a change when the system is not yet in the described state.

See [Ansible playbooks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html) for an introduction to writing playbooks.
