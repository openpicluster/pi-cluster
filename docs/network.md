# Network

This document describes the cluster network and how to connect to the nodes from your computer.

## Cluster Network

All nodes are connected via Ethernet to a central PoE switch, which provides both networking and power. Every node has a static IP address in the `10.77.0.0/24` subnet. The switch has no uplink, so the cluster network is isolated and works without a router. Internet access is provided via Wi-Fi.

The `/etc/hosts` file on every node lists the other nodes, so they can reach each other by hostname (e.g. `ping pi2`).

The same SSH key pair (private and public key) is installed on every node, so the nodes can connect to each other via SSH without a password (e.g. `ssh pi2`).

## Connecting from Your Computer

Since there is no DHCP server, your computer needs a static IP address in the cluster subnet.

1. Connect your computer to the PoE switch via Ethernet.

2. On your computer, apply the host network settings printed when running
   `make generate`:

   ```text
   Host network settings to connect to the Pi cluster:
       Configure IPv4: Manually
       IP Address:     10.77.0.254
       Subnet Mask:    255.255.255.0
       Router:         Leave blank

   SSH config saved to <repo>/ssh/config. Copy its contents into ~/.ssh/config to connect to your Pis.
   ```

   Open your computer's network settings and configure the Ethernet connection
   to the switch manually with these values. The address is the last usable one
   in the subnet, so it won't conflict with the nodes. Make sure it is unused first.

3. Copy the contents of the generated `ssh/config` into your `~/.ssh/config`.

4. Connect to a node:

   ```bash
   ssh pi1
   ```
