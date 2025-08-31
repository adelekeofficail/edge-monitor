# Edge Monitor – Design Document

## 1. Architectural Choices
This project is built as a lightweight Python package that can run on Linux edge devices.

**Metrics collection (`metrics.py`)**: Collects CPU, RAM, and disk usage using `psutil`. For GPU monitoring, it first tries the NVIDIA NVML library; if that isn’t available, it falls back to the `nvidia-smi` command. Temperature readings are also included if supported by the system.  
**Main loop (`monitor.py`)**: Runs every N seconds to gather metrics. A background thread is used to handle logging and publishing, so the monitoring loop itself stays responsive and doesn’t block workloads.  
**Data transfer (`transfer.py`)**: Metrics can be published over MQTT with TLS or mutual TLS, making the solution ready for integration with AWS IoT Core or other secure brokers.  


## 2. Trade-offs Considered
**Python vs. C++**: I chose Python for faster development and easier cross-platform support, even though it is less efficient than C++ at runtime. For a monitoring tool, the trade-off in performance is acceptable.  
**Threading vs. Async I/O**: A background thread was chosen for simplicity and reliability. Async I/O could have been used for more control, but it adds unnecessary complexity for this use case.  
**MQTT vs. REST APIs**: MQTT was selected because it is lightweight, efficient over unstable networks, and commonly used in IoT. REST APIs would have been easier to integrate with web systems, but they are heavier and less suited for continuous telemetry.  


## 3. Scaling Across Thousands of Devices
Each device publishes to its own MQTT topic `protex/edge/{device_id}/metrics`.  
AWS IoT Core can handle millions of device connections, and rules can route messages into S3, Kinesis, or Timestream for further processing.  
Metrics are batched and published at intervals, which reduces network overhead while still providing enough visibility.  
Devices operate independently, so if one fails, it doesn’t affect the others. This makes the system fault-tolerant.  


## 4. Security Considerations
**Configuration**: No credentials or secrets are hardcoded. All certificates, keys, and hostnames are provided through environment variables.  
**Authentication**: Devices use mutual TLS with X.509 certificates for strong identity verification.  
**Encryption**: TLS ensures metrics are encrypted in transit and cannot be intercepted or modified.  
**Data exposure**: The tool only collects system resource usage (CPU, RAM, GPU, disk). It does not collect or transmit sensitive application or user data.  
**Deployment**: Can be run inside a Docker container or as a systemd service, which helps enforce least-privilege execution and improves isolation.  
