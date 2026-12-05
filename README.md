# Ground Control Station

A modular UAV Ground Control Station written in Python.

## Technologies

- Python
- PySide6
- pymavlink
- OpenCV
- PX4 / Gazebo

## Installation

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-dev.txt

## Run

    python -m gcs

## Tests

    python -m pytest

## Modules

| Module | Responsibility |
|--------|----------------|
| core | Shared data models |
| telemetry | MAVLink communication |
| ui | Main application interface |
| video | Camera and video streaming |
| flight_logger | Flight data recording |
| simulation | Simulation and testing |

## Development

See CONTRIBUTING.md.
