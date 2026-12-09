# OpenPi Cluster

## Prerequisites

### Hardware

All required components are listed in the **[Bill of Materials](docs/bom.md)**.

> [!NOTE]
> No separate power supplies are needed. All nodes are powered via PoE+.

Once you have all parts, follow the **[Assembly Guide](docs/assembly.md)** to put each node together.

### Printouts

Print the **[Cluster Cutouts](cluster-cutouts.pdf)** and cut them out along the
dashed lines. They're used to label the cluster with its login credentials, hostnames, and IP addresses.

### Software

Make sure the following tools are installed on your computer:

- Git
- Python 3
- OpenSSL
- `ssh-keygen`

### Clone the repository

Using SSH:

```bash
git clone git@github.com:openpicluster/pi-cluster.git
```

Using HTTPS:

```bash
git clone https://github.com/openpicluster/pi-cluster.git
```

> [!IMPORTANT]
> Make sure you're inside the `pi-cluster` directory before continuing.
> All following commands are run from there.

## Getting Started

### 1. Create your secrets file

Copy the example file and fill in your own values:

```bash
cp secrets.env.example secrets.env
```

Define each value as a `KEY=value` line, optionally in quotes. Each key replaces
the matching `{{KEY}}` placeholder in the templates. Use one line per value.
Blank lines and comments (`#`) are allowed.

### 2. Adjust the cluster configuration (optional)

Hostnames and IP addresses of all nodes are defined in `cluster-config.json`.
You can keep the defaults or adjust them to fit your network. For example,
the first node uses:

- Hostname: `pi1`
- Ethernet IP: `10.77.0.11`

All nodes are in the `10.77.0.0/24` subnet (subnet mask `255.255.255.0`).

> [!NOTE]
> If you change the IP addresses, make sure all nodes stay in the same subnet.
> Otherwise they won't be able to reach each other over Ethernet.

### 3. Fill in the cluster cutouts

Write your cluster details on the printed **[Cluster Cutouts](cluster-cutouts.pdf)**:

- **User** and **Password**: the credentials you set in `secrets.env`
- **Hostname** and **IP Address**: the values for each node from `cluster-config.json`

This way, anyone working with the cluster can see the login and network details at a glance.

### 4. Install Raspberry Pi Imager

Download and install the **[Raspberry Pi Imager](https://www.raspberrypi.com/software/)** for your operating system.

### 5. Flash the OS

Open Raspberry Pi Imager and go through the setup steps:

#### Device

Select **Raspberry Pi 5** and click **Next**.

#### OS

One node runs the desktop version, the other four run the Lite version:

| Nodes   | OS                                      | Where to find it                                                |
| ------- | --------------------------------------- | --------------------------------------------------------------- |
| 1 node  | Raspberry Pi OS Desktop (64-bit)        | Main menu → **Raspberry Pi OS (64-bit)**                        |
| 4 nodes | Raspberry Pi OS Lite (64-bit)           | **Raspberry Pi OS (other)** → **Raspberry Pi OS Lite (64-bit)** |

Select the OS and click **Next**.

#### Storage

Connect the node's NVMe SSD to your computer and select it from the list.
Click **Next**.

> [!WARNING]
> All existing data on the selected drive will be erased. Double-check that
> you've picked the SSD and not another drive.

#### Customisation

Skip this step. All settings are applied later via cloud-init.

#### Writing

Click **Write** and wait until the process is complete.

> [!IMPORTANT]
> Raspberry Pi Imager automatically ejects the SSD after writing.
> Unplug it and plug it back in so the boot partition is mounted again.
> It's needed for the next steps.

### 6. Generate the configuration

Run the following command from the root of the repository:

```bash
python3 generate.py
```

This will:

- render the files in `templates/` into `out/<hostname>/` for each node in
  `cluster-config.json`, using the values from `secrets.env`
- create an unencrypted Ed25519 SSH key pair at `ssh/id_ed25519` and
  `ssh/id_ed25519.pub` if none exists yet (existing keys are kept)
- add the key pair to each node's configuration, so the `pi` user can be
  accessed via SSH with the same key on all nodes
- write an SSH config to `ssh/config` for connecting to the nodes
- print the network settings for your computer to reach the cluster

> [!WARNING]
> All existing contents of the `out/` directory are deleted before the new
> files are generated, and `ssh/config` is overwritten. If you've made changes
> there, back them up first. Your SSH key in `ssh/` is kept and reused.

At the end, the command prints something like this:

```text
Host network settings to connect to the PI cluster:
    Configure IPv4: Manually
    IP Address:     10.77.0.254
    Subnet Mask:    255.255.255.0
    Router:         Leave blank
Check that the recommended IP address is unused before applying it.

SSH config saved to <repo>/ssh/config. Copy its contents into ~/.ssh/config to connect to your Pis.
```

> [!IMPORTANT]
> Follow both instructions from the output. Otherwise you won't be able to
> connect to the cluster:
>
> 1. Configure your computer's Ethernet connection with the printed network
>    settings.
> 2. Copy the contents of `ssh/config` into your `~/.ssh/config`.

### 7. Copy the cloud-init files to the SSD

Copy all files from the node's folder in `out/` to the **bootfs** partition of its SSD and overwrite the existing files there.

Make sure each SSD gets the files for the right node:

| Node  | OS on the SSD                    | Files to copy |
| ----- | -------------------------------- | ------------- |
| `pi1` | Raspberry Pi OS Desktop (64-bit) | `out/pi1/`    |
| `pi2` | Raspberry Pi OS Lite (64-bit)    | `out/pi2/`    |
| `pi3` | Raspberry Pi OS Lite (64-bit)    | `out/pi3/`    |
| `pi4` | Raspberry Pi OS Lite (64-bit)    | `out/pi4/`    |
| `pi5` | Raspberry Pi OS Lite (64-bit)    | `out/pi5/`    |

> [!NOTE]
> Repeat steps 5 and 7 for each SSD until all five nodes are prepared.

### 8. Boot the nodes

1. Insert each SSD into the node it was prepared for (e.g. the `pi1` SSD into the first node).
2. Connect each node to the PoE+ switch with an Ethernet cable.
3. Connect your computer to the switch as well.

On first boot, cloud-init sets up each node. This can take a few minutes.

> [!NOTE]
> Don't unplug the nodes during the first boot. If cloud-init is interrupted,
> the node may not be configured correctly.

Wait until cloud-init reports that its final stage has finished:

```text
Completed socket interaction for boot stage final
```

> [!TIP]
> If this takes too long for you, you can check the status of cloud-init yourself.
> Connect to the node via SSH (e.g. `ssh pi1`) and run:
>
> ```bash
> cloud-init status --long
> ```
>
> As long as the setup is still running, it shows `status: running`. When it is
> done, it shows `status: done`.

### 9. Install dependencies

Connect to each node via SSH, e.g.:

```bash
ssh pi1
```

A `Makefile` is already in the home directory of each node. Run the following
commands there.

First, make sure the node is connected to the internet via Wi-Fi:

```bash
make ip
```

If there is no Wi-Fi connection, run `make network` and wait a few minutes.
If the node is still not connected after 2 minutes, reset cloud-init and reboot:

```bash
sudo cloud-init clean --logs --reboot
```

Once the node is connected, install the dependencies and set up the services:

```bash
make install
make setup-services
```

| Command               | What it does                                                            |
| --------------------- | ----------------------------------------------------------------------- |
| `make ip`             | Shows the node's network interfaces and IP addresses                    |
| `make network`        | Checks the internet connection and applies the network config if needed |
| `make install`        | Installs all dependencies (Podman, podman-compose, Neovim, curl, git)   |
| `make setup-services` | Enables rootless Podman services and starts Glances                     |

> [!TIP]
> Run `make` without arguments to list all available commands.

Repeat this for all nodes (`pi1` to `pi5`).

## You're all set

Your cluster is now up and running.

To learn more about the software running on the nodes, see the
**[Software Overview](docs/software.md)**. For all other guides, check out the **[documentation](docs/)**.

## License

Copyright © 2026 Technische Hochschule Nürnberg Georg Simon Ohm

This work is licensed under [CC BY-SA 4.0](./LICENSE).
