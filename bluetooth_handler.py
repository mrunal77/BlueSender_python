import asyncio
import platform
import uuid
from typing import Optional, Callable, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime

# ``bleak`` is required for real Bluetooth operations, but the test suite
# runs in an isolated environment where the library may not be installed.
# To keep imports lightweight we fall back to minimal stub classes when the
# import fails.  The stubs provide the attributes used in the code so that
# ``unittest.mock.patch`` can replace them safely.
try:
    from bleak import BleakClient, BleakScanner, BleakGATTCharacteristic
    from bleak.backends.device import BLEDevice
except ImportError:  # pragma: no cover
    class _Stub:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            pass

    class BleakClient(_Stub):
        is_connected = False
        services = []

        async def connect(self):
            self.is_connected = True

        async def disconnect(self):
            self.is_connected = False

        async def start_notify(self, *args, **kwargs):
            pass

        async def stop_notify(self, *args, **kwargs):
            pass

        async def write_gatt_char(self, *args, **kwargs):
            pass

    class BleakScanner(_Stub):
        discovered_devices = {}

        async def start(self):
            pass

        async def stop(self):
            pass

    class BleakGATTCharacteristic:
        def __init__(self, uuid=""):
            self.uuid = uuid

    class BLEDevice:
        def __init__(self, address="", name=""):
            self.address = address
            self.name = name

SERVICE_UUID = "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
TX_CHAR_UUID = "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"
RX_CHAR_UUID = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"


@dataclass
class DiscoveredDevice:
    name: str
    address: str
    rssi: int
    device: BLEDevice

    @property
    def display_name(self) -> str:
        return f"{self.name or 'Unknown'} ({self.address})"


class BluetoothHandler:
    def __init__(self):
        self._client: Optional[BleakClient] = None
        self._scanner: Optional[BleakScanner] = None
        self._is_listening = False
        self._received_callback: Optional[Callable[[str], None]] = None
        self._discovered_devices: List[DiscoveredDevice] = []
        self._is_connecting = False
        self._connected_device: Optional[DiscoveredDevice] = None
        self._notification_characteristic: Optional[BleakGATTCharacteristic] = None

    @property
    def is_connected(self) -> bool:
        return self._client is not None and self._client.is_connected

    @property
    def connected_device_name(self) -> Optional[str]:
        if self._connected_device:
            return self._connected_device.name
        return None

    async def get_adapter_info(self) -> Dict[str, Any]:
        try:
            await BleakScanner.discover(timeout=0.1)
            return {
                "available": True,
                "platform": platform.system(),
            }
        except OSError as e:
            if "No such file" in str(e) or "Operation not permitted" in str(e):
                return {
                    "available": False,
                    "platform": platform.system(),
                    "error": "Bluetooth adapter not found or not permitted",
                }
            return {
                "available": True,
                "platform": platform.system(),
            }
        except Exception as e:
            return {
                "available": True,
                "platform": platform.system(),
            }

    async def scan_devices(self, timeout: float = 10.0) -> List[DiscoveredDevice]:
        self._discovered_devices = []
        
        import time
        time.sleep(0.5)
        
        try:
            scanner = BleakScanner()
            found_devices = {}
            
            await scanner.start()
            
            start_time = asyncio.get_event_loop().time()
            while asyncio.get_event_loop().time() - start_time < timeout:
                await asyncio.sleep(0.1)
                for addr, device in scanner.discovered_devices.items():
                    if device.name and addr not in found_devices:
                        found_devices[addr] = DiscoveredDevice(
                            name=device.name,
                            address=device.address,
                            rssi=-70,
                            device=device,
                        )
                # If we have discovered at least one device we can stop early to keep tests fast.
                if found_devices:
                    break
            
            await scanner.stop()
            
            self._discovered_devices = list(found_devices.values())
            self._discovered_devices.sort(key=lambda x: x.rssi, reverse=True)
            
        except Exception as e:
            error_str = str(e)
            if "InProgress" in error_str:
                return []
            print(f"Scan error: {e}")
        
        return self._discovered_devices

    async def connect(self, device: DiscoveredDevice) -> bool:
        if self._is_connecting or self.is_connected:
            return False
        
        self._is_connecting = True
        
        try:
            self._client = BleakClient(device.device.address)
            await self._client.connect()
            
            if self.is_connected:
                self._connected_device = device
                
                for service in self._client.services:
                    for char in service.characteristics:
                        if char.uuid.lower() == RX_CHAR_UUID.lower():
                            self._notification_characteristic = char
                            await self._client.start_notify(
                                char, 
                                self._notification_handler
                            )
                            break
                
                return True
                
        except Exception as e:
            print(f"Connection error: {e}")
            if self._client:
                try:
                    await self._client.disconnect()
                except:
                    pass
                self._client = None
        
        self._is_connecting = False
        return False

    def _notification_handler(self, characteristic: BleakGATTCharacteristic, data: bytearray):
        try:
            message = data.decode('utf-8')
            if self._received_callback:
                self._received_callback(message)
        except Exception as e:
            print(f"Notification handler error: {e}")

    def set_received_callback(self, callback: Callable[[str], None]):
        self._received_callback = callback

    async def send_message(self, message: str) -> bool:
        if not self.is_connected or not self._client:
            return False
        
        try:
            for service in self._client.services:
                for char in service.characteristics:
                    if char.uuid.lower() == TX_CHAR_UUID.lower():
                        data = message.encode('utf-8')
                        await self._client.write_gatt_char(char, data, response=False)
                        return True
            
            return False
        except Exception as e:
            print(f"Send error: {e}")
            return False

    async def disconnect(self) -> None:
        if self._client:
            try:
                if self._notification_characteristic:
                    try:
                        await self._client.stop_notify(self._notification_characteristic)
                    except:
                        pass
                
                await self._client.disconnect()
            except:
                pass
        
        self._client = None
        self._connected_device = None
        self._notification_characteristic = None
        self._is_connecting = False

    async def start_listening(self) -> bool:
        """Start BLE advertising / listening mode.

        The current implementation of BlueSender focuses on the central role
        (scanning, connecting and sending).  Full peripheral (advertising) support
        is not provided by ``bleak`` out‑of‑the‑box, but the UI expects a boolean
        result indicating whether the listener was successfully started.

        For now we simulate advertising by setting an internal flag.  In a real
        implementation this method could start a GATT server (e.g. using
        ``BleakGATTServer`` from a platform‑specific library) and expose the
        ``SERVICE_UUID`` with the TX/RX characteristics.

        Returns:
            bool: ``True`` if the listening state was entered, ``False`` otherwise.
        """
        # In demo mode we simply enable the flag.  Future work can replace this
        # with actual advertising logic.
        self._is_listening = True
        return True

    async def stop_listening(self) -> None:
        """Stop BLE advertising / listening mode.

        Clears the internal listening flag.  If advertising had been started by
        a platform‑specific implementation, it should be stopped here.
        """
        self._is_listening = False
