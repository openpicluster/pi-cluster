# Software Overview

This document describes the software components used to configure, manage, and operate the Open Pi Cluster.

## Operating System

| Software                     |                | Operating System | Architecture | Nodes |
|------------------------------|----------------|------------------|--------------|-------|
| Raspberry Pi OS Lite         | 64-bit (ARM64) | 4                |              |       |
| Raspberry Pi OS with Desktop | 64-bit (ARM64) | 1                |              |       |

## Software Components

| Category   |                   | Description                                      | Link                                            |
|------------|-------------------|--------------------------------------------------|-------------------------------------------------|
| cloud-init | Provisioning      | Automated initial configuration of cluster nodes | [Website](https://cloud-init.io/)               |
| Podman     | Container Runtime | Running and managing containers                  | [Website](https://podman.io/)                   |
| Glances    | Monitoring        | Real-time monitoring of system resources         | [Website](https://nicolargo.github.io/glances/) |

## Automation

| Tool     | Description                                                                          | Link                                          |
|----------|--------------------------------------------------------------------------------------|-----------------------------------------------|
| Python   | Generates provisioning config for all nodes (hostnames, network, SSH keys, etc.)     | [Website](https://www.python.org/)            |
| GNU Make | Task runner for project workflows (installing dependencies, starting services, etc.) | [Website](https://www.gnu.org/software/make/) |
