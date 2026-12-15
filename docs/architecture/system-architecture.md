# System Architecture

## 1. Overview

Environment Intelligence is a distributed environmental monitoring
platform designed to collect, process, store and visualize telemetry
from physical devices, simulated sensors and external data sources.

The system combines IoT devices, ROS 2, containerized services,
relational databases and observability tools.

**Architecture status:** planned architecture under development.

## 2. Design Principles

- Modular architecture.
- Independent data sources.
- Reproducible deployments.
- Consistent telemetry formats.
- Separation of application data and operational metrics.
- Replaceable simulated and physical data sources.
- Automated testing.
- Least privilege access.
- Incremental development.

## 3. High-Level Architecture

```mermaid
flowchart TD
    subgraph Sources["Data Sources"]
        A["Climate Station"]
        B["Soil Station"]
        C["Arduino UNO"]
        D["Python Simulator"]
        E["External Weather API"]
    end

    subgraph Transport["Communication Layer"]
        F["MQTT Broker"]
        G["USB Serial"]
        H["HTTP"]
    end

    subgraph Processing["Processing Layer"]
        I["MQTT Bridge"]
        J["Serial Bridge"]
        K["Weather Node"]
        L["ROS 2"]
        M["Database Writer"]
        N["Anomaly Detector"]
        O["Diagnostics"]
    end

    subgraph Storage["Storage Layer"]
        P["PostgreSQL"]
        Q["File Storage"]
        R["Prometheus"]
    end

    subgraph Observability["Visualization and Alerting"]
        S["Grafana"]
        T["Alertmanager"]
    end

    A --> F
    B --> F
    D --> F
    C --> G
    E --> H

    F --> I
    G --> J
    H --> K

    I --> L
    J --> L
    K --> L

    L --> M
    L --> N
    L --> O
    L -->|"rosbag2 recordings"| Q

    N -->|"Anomaly events"| M
    M --> P
    O -->|"Metrics"| R

    P --> S
    R --> S
    R --> T
```

## 4. Infrastructure

| Component | Purpose |
|---|---|
| Development workstation | Development, testing and device programming |
| Linux server | Application hosting and data processing |
| Docker Engine | Container execution |
| Docker Compose | Multi-service deployment |
| GitHub | Source control and collaboration |
| GitHub Actions | Automated testing and delivery |

The initial deployment uses a single Linux server.

High availability and distributed deployment may be considered
after measuring actual resource usage and reliability requirements.

## 5. Data Sources

### 5.1. Climate Station

Hardware:

- ESP32-S3.
- SHT31.
- BH1750.
- SSD1306 OLED.

Measurements:

- Air temperature.
- Relative air humidity.
- Illuminance.

Communication protocol: MQTT.

### 5.2. Soil Station

Hardware:

- ESP32-S3.
- DS18B20.
- Two capacitive soil moisture sensors.
- SSD1306 OLED.

Measurements:

- Soil temperature.
- Relative soil moisture for two independent channels.

Soil moisture sensors require individual calibration.

Communication protocol: MQTT.

### 5.3. Power Monitoring

The INA219 module provides electrical measurements for
one selected station at a time.

Measurements:

- Voltage.
- Current.
- Power consumption.

Measurements include the monitored device identifier.

### 5.4. Arduino Station

The Arduino UNO provides an additional source of analog measurements.

Components:

- NTC thermistors.
- Photoresistors.
- Passive electronic components.

Communication interface: USB serial.

### 5.5. Simulator

The Python simulator generates reproducible telemetry
without physical hardware.

Supported scenarios will include:

- Normal sensor readings.
- Gradual environmental changes.
- Missing measurements.
- Invalid payloads.
- Duplicate messages.
- Delayed messages.
- Sensor failures.
- High-frequency telemetry.

The simulator will use the same telemetry contract
as physical sensor stations.

### 5.6. External Data Sources

External APIs provide environmental context.

Planned integrations:

- Open-Meteo.
- OpenAQ, optionally.

External API failures must not interrupt local telemetry collection.

### 5.7. Optional Camera

An ESP32-S3 camera board with an OV5640 sensor may provide
periodic environmental snapshots.

Images will be stored in file storage.

PostgreSQL will contain image metadata and file references.

## 6. Communication Layer

| Technology | Responsibility |
|---|---|
| MQTT | Device telemetry transport |
| Eclipse Mosquitto | MQTT message broker |
| USB Serial | Arduino communication |
| HTTP | External APIs and camera snapshots |
| ROS 2 | Internal communication between processing nodes |

MQTT connects physical and simulated stations to the server.

ROS 2 distributes normalized measurements between internal
processing components.

## 7. ROS 2 Architecture

```mermaid
flowchart TD
    A["mqtt_bridge_node"]
    B["serial_bridge_node"]
    C["weather_node"]
    D["simulator_node"]

    E["Sensor Topics"]

    F["sensor_fusion_node"]
    G["anomaly_detector_node"]
    H["database_writer_node"]
    I["diagnostics_node"]

    J["PostgreSQL"]
    K["Prometheus"]
    L["rosbag2"]

    A --> E
    B --> E
    C --> E
    D --> E

    E --> F
    E --> G
    E --> H
    E --> I
    E --> L

    F --> G
    G -->|"Anomaly events"| H

    H --> J
    I --> K
```

### Planned ROS 2 Nodes

| Node | Responsibility |
|---|---|
| mqtt_bridge_node | Receive and validate MQTT messages |
| serial_bridge_node | Process Arduino measurements |
| weather_node | Retrieve external weather data |
| simulator_node | Generate virtual ROS 2 measurements |
| sensor_fusion_node | Correlate measurements by source and time |
| anomaly_detector_node | Detect abnormal measurements |
| database_writer_node | Store telemetry and events |
| diagnostics_node | Monitor data freshness and processing errors |
| camera_node | Process optional camera snapshots |

The simulator supports two testing paths.

- MQTT simulation for end-to-end testing.
- Direct ROS 2 simulation for processing tests.

## 8. Data Storage

### PostgreSQL

PostgreSQL stores application data and historical measurements.

Planned tables:

- devices
- sensors
- sensor_readings
- weather_readings
- anomalies
- device_events
- power_readings
- calibrations
- camera_snapshots

The database design will include:

- Primary and foreign keys.
- UTC timestamps.
- Measurement units.
- Data quality indicators.
- Duplicate detection.
- Time-based indexes.
- Schema migrations.

### Prometheus

Prometheus stores operational time-series metrics.

Examples:

- Message throughput.
- Invalid message count.
- Database write errors.
- Processing latency.
- Last successful measurement timestamp.
- Queue depth.
- CPU and memory usage.
- Disk utilization.

### File Storage

File storage contains:

- Camera snapshots.
- ROS 2 recordings.
- Test datasets.
- Load testing reports.
- Database backups.

Large runtime files are excluded from Git.

## 9. Monitoring and Observability

```mermaid
flowchart TD
    A["Application Services"]
    B["Linux Server"]
    C["Docker Containers"]
    D["PostgreSQL"]

    E["Application Metrics"]
    F["Node Exporter"]
    G["Container Metrics"]
    H["Prometheus"]

    I["Grafana"]
    J["Alertmanager"]

    A --> E
    B --> F
    C --> G

    E --> H
    F --> H
    G --> H

    H --> I
    D --> I
    H --> J
```

### Planned Grafana Dashboards

| Dashboard | Purpose |
|---|---|
| Climate | Temperature, humidity and illuminance |
| Soil | Soil temperature and moisture |
| Device | Device availability and power consumption |
| Infrastructure | CPU, memory, disk, network and containers |

### Planned Alerts

- Missing sensor data.
- Invalid telemetry rate.
- Database write failures.
- Unavailable services.
- High processing latency.
- High disk utilization.
- Resource exhaustion.

## 10. Reliability

The project will measure the following service level indicators:

- Valid message processing rate.
- Successful database write rate.
- Measurement freshness.
- End-to-end processing latency.
- Service availability.

Service level objectives will be defined after
baseline measurements.

Planned reliability mechanisms:

- Health checks.
- Controlled retries.
- Duplicate handling.
- Resource limits.
- Graceful shutdown.
- Backup and restore testing.
- Failure simulation.
- Incident documentation.

## 11. Security

- Keep credentials outside version control.
- Use environment variables or dedicated secret files.
- Restrict unnecessary network access.
- Avoid unnecessary published container ports.
- Use non-root containers where supported.
- Apply resource limits.
- Restrict access to physical devices.
- Separate trusted hardware testing from public CI workflows.

## 12. CI/CD

```mermaid
flowchart TD
    A["Feature Branch"]
    B["Pull Request"]
    C["Code Quality Checks"]
    D["Unit Tests"]
    E["Image Build"]
    F["Integration Tests"]
    G{"Checks Passed?"}
    H["Merge to Main"]
    I["Deployment"]
    J["Smoke Tests"]

    A --> B --> C --> D --> E --> F --> G
    G -->|"No"| A
    G -->|"Yes"| H --> I --> J
```

Initial deployments will be performed manually.

Automated deployment will be introduced after
the application and recovery procedures have been validated.

## 13. Testing Strategy

| Test Type | Purpose |
|---|---|
| Unit | Validate individual functions |
| Integration | Validate communication between services |
| End-to-end | Validate the complete telemetry pipeline |
| Replay | Reproduce recorded ROS 2 data |
| Load | Measure system capacity |
| Failure | Evaluate recovery behavior |
| Hardware | Validate physical sensor integration |

## 14. Future Extensions

- Additional sensor stations.
- Environmental forecasting.
- Camera-based monitoring.
- Infrastructure automation with Ansible.
- Reverse proxy with Nginx.
- Selected Kubernetes workloads.
- Additional ROS 2 integrations.