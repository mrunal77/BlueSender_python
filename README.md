# BlueSender

**BlueSender** is a cross‑platform desktop application written in Python that enables
sending and receiving data over Bluetooth Low Energy (BLE).  It provides a clean UI
built with **PyQt6** and leverages the **bleak** library for Bluetooth communication.

## Features

* **Device scanning** – discover nearby BLE devices.
* **Send text messages** – transmit short messages to a selected device.
* **Receive messages** – start a listener (future work will include file transfer).
* **Cross‑platform** – runs on Windows, macOS and Linux.
* **Modern UI** – uses a consistent blue colour palette defined in `styles.py`.

## Quick start

```bash
# Install dependencies (requires Python 3.8+)
pip install -r requirements.txt

# Run the application
python main.py
```

> **Note:** Bluetooth operations need appropriate hardware and OS permissions. On
> Linux you may need to run the program with `sudo` or add your user to the `bluetooth`
> group.

## Project structure

```
BlueSender_python/
├─ gui.py               # PyQt6 UI implementation
├─ bluetooth_handler.py # Core BLE logic (scan, connect, send)
├─ styles.py            # Qt stylesheet and colour constants
├─ SPEC.md              # Design specification (layout, UI states, acceptance criteria)
├─ index.html           # Static marketing landing page
└─ requirements.txt    # Runtime dependencies
```

## Development

### Running the UI in a headless environment
For CI you can use a virtual frame buffer:

```bash
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99
python main.py
```

### Tests
A minimal test suite lives in the `tests/` directory.  Run the tests with:

```bash
python -m unittest discover -s tests
```

The tests mock out `bleak` to avoid requiring actual Bluetooth hardware.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Add tests for your changes.
4. Submit a pull request.

Please follow the coding style used throughout the project (PEP 8, type hints).

## License

This project is provided as‑is under the MIT License.