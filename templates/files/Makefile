.DEFAULT_GOAL := help

.PHONY: install
install: ## Install all dependencies
	sudo apt update
	sudo apt install -y \
		podman \
		podman-compose \
		neovim \
		curl \
		git

.PHONY: setup-services
setup-services: ## Enable rootless Podman services and start glances
	sudo loginctl enable-linger pi
	systemctl --user enable --now podman.socket podman-restart.service
	podman compose -f /home/pi/container_srv/glances/compose.yaml up --no-recreate -d || true

.PHONY: ip
ip: ## Show network interfaces and IPs
	@ip -br addr

.PHONY: network
network: ## Render network-config via cloud-init and apply netplan if there is no internet connection
	@if ping -c 1 -W 2 deb.debian.org > /dev/null 2>&1; then \
		echo "==> Internet ok, skipping netplan apply"; \
	else \
		echo "==> No internet, rendering network-config and running netplan apply"; \
		sudo cloud-init devel net-convert -p /boot/firmware/network-config -k yaml -D debian -O netplan -d /; \
		sudo netplan apply; \
	fi

.PHONY: help
help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
