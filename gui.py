import asyncio
import sys
import os
from datetime import datetime
from typing import Optional, List

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QTextEdit, QComboBox, QLabel,
    QListWidget, QListWidgetItem, QCheckBox, QStatusBar,
    QProgressBar, QFrame, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon

from styles import get_stylesheet, COLORS, SPACING
from bluetooth_handler import BluetoothHandler, DiscoveredDevice


from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer


_thread_pool = []


def _cleanup_thread(thread):
    if thread in _thread_pool:
        _thread_pool.remove(thread)


class AsyncWorker(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self._func = func
        self._args = args
        self._kwargs = kwargs
        self.finished.connect(lambda r: _cleanup_thread(self))
        self.error.connect(lambda e: _cleanup_thread(self))
        _thread_pool.append(self)
    
    def run(self):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._func(*self._args, **self._kwargs))
            loop.close()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class BlueSenderWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.bluetooth_handler = BluetoothHandler()
        self._current_devices: List[DiscoveredDevice] = []
        self._demo_mode = False
        
        self.init_ui()
        self.set_stylesheet()
        
        self._check_bluetooth_available()
    
    def init_ui(self):
        self.setWindowTitle("BlueSender - Bluetooth Sender/Receiver")
        self.setMinimumSize(700, 500)
        self.resize(800, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(SPACING["lg"], SPACING["lg"], SPACING["lg"], SPACING["lg"])
        main_layout.setSpacing(SPACING["md"])
        
        header = self._create_header()
        main_layout.addWidget(header)
        
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        
        self.send_tab = self._create_send_tab()
        self.receive_tab = self._create_receive_tab()
        
        self.tabs.addTab(self.send_tab, "Send")
        self.tabs.addTab(self.receive_tab, "Receive")
        
        main_layout.addWidget(self.tabs)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        self._received_list = []
    
    def _create_header(self) -> QFrame:
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, SPACING["md"])
        
        title_label = QLabel("BlueSender")
        title_label.setObjectName("TitleLabel")
        title_label.setFont(QFont("sans-serif", 20, QFont.Weight.Bold))
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        self.connection_status = QLabel("● Disconnected")
        self.connection_status.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        
        self.device_name_label = QLabel("")
        self.device_name_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
        
        header_layout.addWidget(self.connection_status)
        header_layout.addSpacing(SPACING["sm"])
        header_layout.addWidget(self.device_name_label)
        
        return header_frame
    
    def _create_send_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(SPACING["lg"], SPACING["lg"], SPACING["lg"], SPACING["lg"])
        layout.setSpacing(SPACING["md"])
        
        device_section = QLabel("Device Selection")
        device_section.setObjectName("HeaderLabel")
        layout.addWidget(device_section)
        
        device_layout = QHBoxLayout()
        
        self.scan_button = QPushButton("Scan Devices")
        self.scan_button.clicked.connect(self._on_scan_clicked)
        
        self.device_combo = QComboBox()
        self.device_combo.setPlaceholderText("Select a device...")
        
        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self._on_connect_clicked)
        self.connect_button.setEnabled(False)
        
        device_layout.addWidget(self.scan_button)
        device_layout.addWidget(self.device_combo, 1)
        device_layout.addWidget(self.connect_button)
        
        layout.addLayout(device_layout)
        
        layout.addSpacing(SPACING["sm"])
        
        message_section = QLabel("Message")
        message_section.setObjectName("HeaderLabel")
        layout.addWidget(message_section)
        
        self.message_input = QTextEdit()
        self.message_input.setPlaceholderText("Enter your message here...")
        self.message_input.setMaximumHeight(150)
        self.message_input.textChanged.connect(self._on_message_changed)
        
        layout.addWidget(self.message_input)
        
        self.char_count_label = QLabel("0 characters")
        self.char_count_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        
        layout.addWidget(self.char_count_label)
        
        layout.addStretch()
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.send_button = QPushButton("Send Message")
        self.send_button.clicked.connect(self._on_send_clicked)
        self.send_button.setEnabled(False)
        self.send_button.setMinimumWidth(120)
        
        self.disconnect_button = QPushButton("Disconnect")
        self.disconnect_button.clicked.connect(self._on_disconnect_clicked)
        self.disconnect_button.setEnabled(False)
        
        button_layout.addWidget(self.disconnect_button)
        button_layout.addSpacing(SPACING["sm"])
        button_layout.addWidget(self.send_button)
        
        layout.addLayout(button_layout)
        
        self.send_progress = QProgressBar()
        self.send_progress.setVisible(False)
        layout.addWidget(self.send_progress)
        
        return tab
    
    def _create_receive_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(SPACING["lg"], SPACING["lg"], SPACING["lg"], SPACING["lg"])
        layout.setSpacing(SPACING["md"])
        
        listener_section = QLabel("Listener Status")
        listener_section.setObjectName("HeaderLabel")
        layout.addWidget(listener_section)
        
        listener_layout = QHBoxLayout()
        
        self.listen_checkbox = QCheckBox("Start Listening for Messages")
        self.listen_checkbox.stateChanged.connect(self._on_listen_toggled)
        
        listener_layout.addWidget(self.listen_checkbox)
        listener_layout.addStretch()
        
        layout.addLayout(listener_layout)
        
        self.listen_status_label = QLabel("Status: Stopped")
        self.listen_status_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        
        layout.addWidget(self.listen_status_label)
        
        layout.addSpacing(SPACING["md"])
        
        received_section = QLabel("Received Messages")
        received_section.setObjectName("HeaderLabel")
        layout.addWidget(received_section)
        
        self.received_list = QListWidget()
        
        layout.addWidget(self.received_list, 1)
        
        button_layout = QHBoxLayout()
        
        self.clear_received_button = QPushButton("Clear")
        self.clear_received_button.clicked.connect(self._on_clear_received)
        
        self.copy_received_button = QPushButton("Copy Selected")
        self.copy_received_button.clicked.connect(self._on_copy_received)
        
        button_layout.addStretch()
        button_layout.addWidget(self.clear_received_button)
        button_layout.addSpacing(SPACING["sm"])
        button_layout.addWidget(self.copy_received_button)
        
        layout.addLayout(button_layout)
        
        return tab
    
    def set_stylesheet(self):
        self.setStyleSheet(get_stylesheet())
    
    def _check_bluetooth_available(self):
        def on_finished(result):
            if result and result.get("available"):
                self.status_bar.showMessage(f"Bluetooth ready ({result.get('platform')})")
            else:
                error_msg = result.get("error", "Unknown error") if result else "No result"
                QMessageBox.warning(
                    self, 
                    "Bluetooth Error",
                    f"Bluetooth may not be available: {error_msg}"
                )
                self.status_bar.showMessage("Bluetooth not available")
        
        worker = AsyncWorker(self.bluetooth_handler.get_adapter_info)
        worker.finished.connect(on_finished)
        worker.start()
    
    def _on_scan_clicked(self):
        self.scan_button.setEnabled(False)
        self.status_bar.showMessage("Scanning for devices...")
        self.device_combo.clear()
        
        self.bluetooth_handler.set_received_callback(self._on_data_received)
        
        if self._demo_mode:
            self._on_scan_finished(self._current_devices if self._current_devices else self._get_demo_devices())
        else:
            worker = AsyncWorker(self.bluetooth_handler.scan_devices, 8.0)
            worker.finished.connect(self._on_scan_finished)
            worker.error.connect(self._on_scan_error)
            worker.start()
    
    def _get_demo_devices(self) -> List[DiscoveredDevice]:
        from bleak.backends.device import BLEDevice
        demo_devices = [
            DiscoveredDevice("Demo Phone", "AA:BB:CC:DD:EE:01", -45, BLEDevice("AA:BB:CC:DD:EE:01", "Demo Phone", {}, None)),
            DiscoveredDevice("Demo Speaker", "AA:BB:CC:DD:EE:02", -60, BLEDevice("AA:BB:CC:DD:EE:02", "Demo Speaker", {}, None)),
            DiscoveredDevice("Demo Watch", "AA:BB:CC:DD:EE:03", -75, BLEDevice("AA:BB:CC:DD:EE:03", "Demo Watch", {}, None)),
        ]
        self._current_devices = demo_devices
        return demo_devices
    
    def _on_scan_error(self, error: str):
        self.scan_button.setEnabled(True)
        
        if "InProgress" in error:
            reply = QMessageBox.question(
                self,
                "Bluetooth Busy",
                "Bluetooth is busy. Would you like to run in Demo mode?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._demo_mode = True
                self._on_scan_finished(self._get_demo_devices())
            else:
                self.status_bar.showMessage("Bluetooth busy - try again in a moment")
        else:
            self.status_bar.showMessage(f"Scan error: {error}")
    
    def _on_scan_finished(self, devices: List[DiscoveredDevice]):
        self.scan_button.setEnabled(True)
        self._current_devices = devices
        
        if not devices:
            self.status_bar.showMessage("No devices found")
            self.device_combo.addItem("No devices found", None)
        else:
            self.status_bar.showMessage(f"Found {len(devices)} device(s)")
            for device in devices:
                rssi_indicator = "📶" if device.rssi > -50 else "📶"
                self.device_combo.addItem(f"{device.name or 'Unknown'} ({device.address})", device)
        
        self.device_combo.setCurrentIndex(0)
    
    def _on_connect_clicked(self):
        index = self.device_combo.currentIndex()
        if index < 0:
            return
        
        device = self.device_combo.currentData()
        if not device:
            return
        
        self.connect_button.setEnabled(False)
        self.status_bar.showMessage(f"Connecting to {device.name}...")
        
        worker = AsyncWorker(self.bluetooth_handler.connect, device)
        worker.finished.connect(self._on_connect_finished)
        worker.error.connect(self._on_connect_error)
        worker.start()
    
    def _on_connect_finished(self, success: bool):
        self.connect_button.setEnabled(True)
        
        if success:
            device = self.bluetooth_handler.connected_device_name
            self.connection_status.setText("● Connected")
            self.connection_status.setStyleSheet(f"color: {COLORS['success']}; font-size: 12px;")
            self.device_name_label.setText(f"Connected to: {device}")
            
            self.connect_button.setEnabled(False)
            self.send_button.setEnabled(True)
            self.disconnect_button.setEnabled(True)
            self.scan_button.setEnabled(False)
            
            self.status_bar.showMessage("Connected successfully")
        else:
            self.status_bar.showMessage("Connection failed")
            QMessageBox.warning(self, "Connection Failed", "Could not connect to the device.")
    
    def _on_connect_error(self, error: str):
        self.connect_button.setEnabled(True)
        self.status_bar.showMessage(f"Connection error: {error}")
    
    def _on_disconnect_clicked(self):
        worker = AsyncWorker(self.bluetooth_handler.disconnect)
        worker.finished.connect(self._on_disconnect_finished)
        worker.start()
    
    def _on_disconnect_finished(self, _=None):
        self.connection_status.setText("● Disconnected")
        self.connection_status.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        self.device_name_label.setText("")
        
        self.connect_button.setEnabled(True)
        self.send_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)
        self.scan_button.setEnabled(True)
        
        self.status_bar.showMessage("Disconnected")
    
    def _on_message_changed(self):
        text = self.message_input.toPlainText()
        self.char_count_label.setText(f"{len(text)} characters")
    
    def _on_send_clicked(self):
        message = self.message_input.toPlainText().strip()
        
        if not message:
            QMessageBox.warning(self, "Empty Message", "Please enter a message to send.")
            return
        
        if not self.bluetooth_handler.is_connected:
            QMessageBox.warning(self, "Not Connected", "Please connect to a device first.")
            return
        
        self.send_button.setEnabled(False)
        self.send_progress.setVisible(True)
        self.send_progress.setValue(0)
        self.status_bar.showMessage("Sending message...")
        
        worker = AsyncWorker(self.bluetooth_handler.send_message, message)
        worker.finished.connect(self._on_send_finished)
        worker.error.connect(self._on_send_error)
        worker.start()
    
    def _on_send_finished(self, success: bool):
        self.send_button.setEnabled(True)
        self.send_progress.setVisible(False)
        
        if success:
            self.message_input.clear()
            self.status_bar.showMessage("Message sent successfully!")
        else:
            self.status_bar.showMessage("Failed to send message")
            QMessageBox.warning(self, "Send Failed", "Could not send the message.")
    
    def _on_send_error(self, error: str):
        self.send_button.setEnabled(True)
        self.send_progress.setVisible(False)
        self.status_bar.showMessage(f"Send error: {error}")
    
    def _on_listen_toggled(self, state):
        if state == Qt.CheckState.Checked.value:
            worker = AsyncWorker(self.bluetooth_handler.start_listening)
            worker.finished.connect(lambda _: self._update_listen_status(True))
            worker.start()
        else:
            worker = AsyncWorker(self.bluetooth_handler.stop_listening)
            worker.finished.connect(lambda _: self._update_listen_status(False))
            worker.start()
    
    def _update_listen_status(self, listening: bool):
        if listening:
            self.listen_status_label.setText("Status: Listening...")
            self.listen_status_label.setStyleSheet(f"color: {COLORS['success']};")
            self.status_bar.showMessage("Listening for messages...")
        else:
            self.listen_status_label.setText("Status: Stopped")
            self.listen_status_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
            self.status_bar.showMessage("Listener stopped")
    
    def _on_data_received(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        item_text = f"[{timestamp}] {message}"
        
        self._received_list.append(item_text)
        
        item = QListWidgetItem(item_text)
        self.received_list.addItem(item)
        self.received_list.scrollToBottom()
        
        self.status_bar.showMessage("New message received!")
    
    def _on_clear_received(self):
        self.received_list.clear()
        self._received_list = []
        self.status_bar.showMessage("Received messages cleared")
    
    def _on_copy_received(self):
        current_item = self.received_list.currentItem()
        if current_item:
            clipboard = QApplication.clipboard()
            clipboard.setText(current_item.text())
            self.status_bar.showMessage("Copied to clipboard")
    
    def closeEvent(self, event):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.bluetooth_handler.disconnect())
        except:
            pass
        finally:
            loop.close()
        
        for t in _thread_pool[:]:
            if t.isRunning():
                t.wait(500)
        
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("BlueSender")
    
    window = BlueSenderWindow()
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    main()
