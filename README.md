# Automated Network Configuration Drift Detection & Remediation

A containerized **NetDevOps** automation framework built with **Python (Netmiko)**, **Docker**, and **FRRouting (FRR)**. It continuously audits live router configurations against a Git-tracked **Intended State (Golden Config)**, detects unauthorized manual changes (*configuration drift*), and automatically remediates non-compliant devices.

## Architecture

```text
+-------------------------------------------------------------------+
|                 Python NetDevOps Engine (Host)                    |
|   [inventory.yaml] + [intended_configs/*.cfg]                     |
|          |                                                        |
|          +---> drift_remediator.py (SSH / Netmiko)                |
+----------|--------------------|--------------------|--------------+
           | TCP:2201           | TCP:2202           | TCP:2203
           v                    v                    v
   +---------------+    +---------------+    +---------------+
   |    R1-CORE    |    |    R2-MUC     |    |    R3-BER     |
   |  10.255.255.1 |    |  10.255.255.2 |    |  10.255.255.3 |
   +-------+-------+    +-------+-------+    +-------+-------+
           |                    |                    |
           +--------------------+--------------------+
                     Management & OSPF Area 0
                         (172.25.0.0/24)
```

## Key Features

- **Infrastructure as Code (IaC) Topology:** Spins up a 3-router OSPF backbone (`R1-CORE`, `R2-MUC`, `R3-BER`) in seconds using `docker-compose`.
- **Automated Compliance Auditing:** Connects via SSH, parses live `vtysh` running configurations, and compares them line-by-line against defined golden templates.
- **Self-Healing Remediation (`--remediate`):** Pushes missing or altered configuration blocks automatically and persists changes (`write memory`).
- **Drift Chaos Testing (`simulate_drift.py`):** Injects realistic configuration errors to validate end-to-end detection and recovery.

## Tech Stack

- Python 3, Netmiko
- Docker & Docker Compose
- FRRouting (FRR), OSPF
- YAML (inventory), plain-text golden configs

## Project Structure

```text
.
├── Dockerfile                # Custom Alpine + FRR + OpenSSH image
├── entrypoint.sh             # Starts FRR daemons & SSH service
├── docker-compose.yml        # 3-router FRR lab topology
├── inventory.yaml            # Device inventory (hosts, ports, credentials)
├── intended_configs/         # Golden configs (one .cfg per router)
├── drift_remediator.py       # Audit + remediation engine
├── simulate_drift.py         # Drift injection (chaos test)
└── requirements.txt          # Python dependencies
```

## Quick Start

**1. Spin up the virtual FRRouting network**

```bash
docker compose up -d --build
```

**2. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**3. Run initial compliance check & remediation**

```bash
python drift_remediator.py --remediate
```

**4. Test drift detection & self-healing**

```bash
# Inject configuration drift into the routers
python simulate_drift.py

# Detect drift only (audit mode)
python drift_remediator.py

# Detect and automatically fix drift
python drift_remediator.py --remediate
```

## How It Works

1. `simulate_drift.py` introduces unauthorized changes on the routers.
2. `drift_remediator.py` connects to each device over SSH and compares the live config with its golden config.
3. Deviations are reported per device.
4. With `--remediate`, the missing or altered lines are pushed back, marked as `[FIXED]`, and saved with `write memory`.

## Author

**Algan Ayzit** — [alganayzit.com](https://alganayzit.com)
