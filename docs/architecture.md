# Architecture

The application uses independent Python modules.

Telemetry data is distributed to UI and logging modules
through Qt Signals and Slots.

Video processing is independent of telemetry processing.

Blocking I/O should run outside the GUI thread.

Unknown telemetry values are represented by None.
Telemetry units must be documented before integration.
