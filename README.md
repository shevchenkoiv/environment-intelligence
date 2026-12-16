# Environment Intelligence

A distributed environmental monitoring platform combining IoT,
robotics, data engineering and DevOps practices.

Part of the Engineering Data Lab (EDL) project series.

## Project Status

**In development — telemetry processing and validation.**

## Overview

Environment Intelligence is designed to collect, process, store
and visualize environmental data from physical sensors, simulated
devices and external APIs.

The project focuses on building a reproducible and observable
infrastructure while developing practical skills in Linux,
DevOps, Site Reliability Engineering and robotics.

## Objectives

- Collect environmental measurements from multiple sources.
- Integrate physical and simulated sensor data.
- Process telemetry using Python and ROS 2.
- Store historical measurements in PostgreSQL.
- Monitor applications and infrastructure.
- Detect anomalies and stale sensor data.
- Automate testing and deployment.
- Evaluate system reliability and performance.

## Planned Architecture

```mermaid
flowchart TD
    A["ESP32-S3 Stations"] --> B["MQTT Broker"]
    C["Python Simulator"] --> B
    B --> D["Python MQTT Bridge"]
    E["Arduino UNO"] --> F["Serial Bridge"]
    G["External Weather API"] --> H["Weather Node"]

    D --> I["ROS 2"]
    F --> I
    H --> I

    I --> J["Database Writer"]
    I --> K["Data Analysis"]
    I --> L["Diagnostics"]

    J --> M["PostgreSQL"]
    L --> N["Prometheus"]

    M --> O["Grafana"]
    N --> O
    N --> P["Alertmanager"]
```

## Documentation

- [System Architecture](docs/architecture/system-architecture.md)
- [Telemetry Contract](docs/architecture/telemetry-contract.md)

## Technology Stack

| Category | Technologies |
|---|---|
| Operating System | Ubuntu Linux |
| Version Control | Git, GitHub |
| Programming | Python, Bash, C/C++ |
| Containerization | Docker, Docker Compose |
| Robotics | ROS 2 |
| Messaging | MQTT, Eclipse Mosquitto |
| Database | PostgreSQL, SQL |
| Monitoring | Prometheus, Grafana |
| Alerting | Alertmanager |
| Testing | Pytest, ShellCheck |
| CI/CD | GitHub Actions |
| Optional Infrastructure | Ansible, Kubernetes, Nginx |

## Planned Data Sources

| Source | Description |
|---|---|
| Climate Station | Air temperature, humidity and illuminance |
| Soil Station | Soil temperature and relative moisture |
| Power Monitoring | Voltage, current and power consumption |
| Arduino Station | Analog sensor measurements |
| Weather API | External weather observations |
| Simulator | Reproducible virtual sensor data |
| Camera | Optional environmental snapshots |

## Planned Hardware

| Component | Purpose |
|---|---|
| ESP32-S3 | Wireless sensor stations |
| SHT31 | Air temperature and humidity |
| BH1750 | Illuminance |
| DS18B20 | Soil temperature |
| Capacitive Soil Moisture V1.2 | Relative soil moisture |
| INA219 | Power monitoring |
| SSD1306 | Local data visualization |
| Arduino UNO R3 | Analog sensor experiments |
| OV5640 | Optional image acquisition |

## Planned Repository Structure

| Directory | Purpose |
|---|---|
| `.github/workflows/` | CI/CD workflows |
| `database/` | Database migrations and SQL queries |
| `datasets/` | Small test datasets and documentation |
| `docs/` | Architecture and operational documentation |
| `firmware/` | Microcontroller firmware |
| `hardware/` | Hardware specifications and schematics |
| `monitoring/` | Monitoring and alerting configuration |
| `ros2_ws/` | ROS 2 workspace |
| `scripts/` | Automation and operational scripts |
| `services/` | Application services and simulators |
| `tests/` | Automated tests |

## DevOps and SRE Practices

The project will cover:

- Reproducible development environments.
- Containerized applications.
- Continuous integration and delivery.
- Infrastructure monitoring.
- Resource management.
- Centralized metrics and application logging.
- Backup and recovery.
- Failure simulation.
- Incident investigation.
- Performance and load testing.
- Service level indicators and objectives.

## Roadmap

### Infrastructure

- [x] Prepare Ubuntu Server.
- [x] Configure SSH access.
- [x] Install Docker Engine and Docker Compose.
- [x] Verify container networking and persistent storage.
- [x] Prepare server directories.
- [x] Initialize local Git repository.
- [x] Publish GitHub repository.

### Software Development

- [x] Define telemetry data contracts.
- [x] Implement telemetry validation.
- [x] Implement duplicate and conflict detection.
- [x] Add telemetry unit tests.
- [ ] Implement a virtual climate station.
- [ ] Deploy MQTT broker.
- [ ] Integrate ROS 2.
- [ ] Implement PostgreSQL storage.
- [ ] Configure Prometheus and Grafana.
- [ ] Implement automated tests.
- [ ] Configure CI/CD.

### Hardware Integration

- [ ] Prepare ESP32-S3 firmware.
- [ ] Integrate climate sensors.
- [ ] Integrate soil sensors.
- [ ] Implement power monitoring.
- [ ] Integrate Arduino measurements.

### Reliability

- [ ] Implement alerting.
- [ ] Perform backup and recovery tests.
- [ ] Simulate service failures.
- [ ] Perform load testing.
- [ ] Document operational procedures.

## Getting Started

Deployment instructions will be added as the first working
version becomes available.