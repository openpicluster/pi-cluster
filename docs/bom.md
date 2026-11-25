# Bill of Materials (BOM)

This document lists the hardware components required
to assemble a single Raspberry Pi node.

## Hardware Components

| Component      | Quantity | Specifications | Link |
|----------------|----------|----------------|------|
| Raspberry Pi 5 | 1        | 8 GB RAM       | [Product](https://www.raspberrypi.com/products/raspberry-pi-5/) |
| NVMe SSD | 1 | Samsung PM981, 512 GB | [Product](https://www.amazon.com/Samsung-PM981-Polaris-512GB-MZVLB512HAJQ-00000/dp/B07CZ42G6F) |
| PoE+ NVMe SSD Shield | 1 | Geekworm X1012, PCIe, M.2 NVMe | [Product](https://geekworm.com/products/x1012) |
| Active Cooler | 1 | Raspberry Pi Active Cooler | [Product](https://www.raspberrypi.com/products/active-cooler/) |
| NVMe Enclosure | 1 | UGREEN, USB-C, M.2 NVMe | [Product](https://www.amazon.de/dp/B0D53K7HK9) |
| microSD Card | 1 | SanDisk Ultra, 32 GB, UHS-I | [Product](https://www.sandisk.com/products/memory-cards/microsd-cards/sandisk-ultra-uhs-i-microsd?sku=SDSQUA4-032G-GN6MA) |

## Storage Configuration

- NVMe SSD: Operating system and data storage.
- microSD Card: Configuration files only.

## Power Supply

Each Raspberry Pi node requires a suitable power supply.
Power can be provided either via USB-C or via PoE+
using a compatible network switch.
