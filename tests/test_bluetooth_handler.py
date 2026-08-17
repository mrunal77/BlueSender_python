import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from bluetooth_handler import BluetoothHandler, DiscoveredDevice


class TestBluetoothHandler(unittest.IsolatedAsyncioTestCase):
    async def test_scan_devices_returns_discovered(self):
        """Ensure ``scan_devices`` returns the mocked discovered devices.

        The real implementation waits up to ``timeout`` seconds while repeatedly
        checking ``scanner.discovered_devices``.  To make the test deterministic we
        provide a ``timeout`` larger than the internal sleep interval and mock the
        ``start`` coroutine so that it completes immediately.
        """
        mock_device = MagicMock()
        mock_device.name = "TestDevice"
        mock_device.address = "00:11:22:33:44:55"

        # Mock scanner with an already‑populated ``discovered_devices`` dict.
        mock_scanner = MagicMock()
        mock_scanner.discovered_devices = {"00:11:22:33:44:55": mock_device}
        # ``BleakScanner.start`` is awaited in the code – make it an async mock.
        mock_scanner.start = AsyncMock(return_value=None)
        mock_scanner.stop = AsyncMock(return_value=None)

        with patch('bluetooth_handler.BleakScanner', return_value=mock_scanner):
            handler = BluetoothHandler()
            # Use a timeout > 0.5 s to allow at least one iteration of the loop.
            devices = await handler.scan_devices(timeout=1.0)
            self.assertEqual(len(devices), 1)
            dev = devices[0]
            self.assertIsInstance(dev, DiscoveredDevice)
            self.assertEqual(dev.name, "TestDevice")
            self.assertEqual(dev.address, "00:11:22:33:44:55")

    async def test_send_message_successful(self):
        # Mock BleakClient and its services/characteristics
        mock_char = MagicMock()
        mock_char.uuid = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"  # TX UUID
        mock_service = MagicMock()
        mock_service.characteristics = [mock_char]
        mock_client = MagicMock()
        mock_client.is_connected = True
        mock_client.services = [mock_service]
        mock_client.write_gatt_char = AsyncMock(return_value=None)

        with patch('bluetooth_handler.BleakClient', return_value=mock_client):
            handler = BluetoothHandler()
            # Pretend we are already connected
            handler._client = mock_client
            result = await handler.send_message("hello")
            self.assertTrue(result)
            mock_client.write_gatt_char.assert_awaited_once()

    async def test_send_message_fails_when_not_connected(self):
        handler = BluetoothHandler()
        # No client set -> is_connected is False
        result = await handler.send_message("test")
        self.assertFalse(result)

    async def test_start_and_stop_listening(self):
        """Verify that ``start_listening`` sets the flag and returns True and
        ``stop_listening`` clears the flag.
        """
        handler = BluetoothHandler()
        # Initially not listening
        self.assertFalse(handler._is_listening)
        started = await handler.start_listening()
        self.assertTrue(started)
        self.assertTrue(handler._is_listening)
        # Stop listening
        await handler.stop_listening()
        self.assertFalse(handler._is_listening)


if __name__ == "__main__":
    unittest.main()