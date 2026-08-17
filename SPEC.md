# BlueSender - Cross-Platform Bluetooth Sender/Receiver

## Project Overview
- **Project Name**: BlueSender
- **Type**: Desktop GUI Application
- **Core Functionality**: Send and receive data via Bluetooth to/from other devices
- **Target Users**: Users who need to transfer text/files between devices via Bluetooth
- **Platform Support**: Windows, macOS, Linux

## Technology Stack
- **GUI Framework**: PyQt6 (cross-platform)
- **Bluetooth Library**: bleak (cross-platform BLE support)
- **Python Version**: 3.8+

## UI/UX Specification

### Layout Structure
- **Main Window**: Single window application (800x600 default, resizable)
- **Layout**: Vertical layout with three main sections:
  1. Header/Title Bar
  2. Tab-based content area (Send / Receive)
  3. Status Bar

### Visual Design
- **Color Palette**:
  - Primary: #2196F3 (Blue)
  - Secondary: #1976D2 (Dark Blue)
  - Accent: #03A9F4 (Light Blue)
  - Background: #F5F5F5 (Light Gray)
  - Surface: #FFFFFF (White)
  - Text Primary: #212121
  - Text Secondary: #757575
  - Success: #4CAF50 (Green)
  - Error: #F44336 (Red)
  - Warning: #FF9800 (Orange)

- **Typography**:
  - Font Family: System default (Segoe UI on Windows, SF Pro on macOS, Ubuntu on Linux)
  - Title: 18pt bold
  - Headers: 14pt semibold
  - Body: 12pt regular
  - Small/Labels: 10pt

- **Spacing**:
  - Base unit: 8px
  - Margins: 16px
  - Padding: 8px/16px
  - Component spacing: 12px

- **Visual Effects**:
  - Subtle shadows on cards (2px blur, 10% opacity)
  - Rounded corners on buttons (4px radius)
  - Smooth transitions (200ms)

### Components

#### Header Section
- App title "BlueSender" with Bluetooth icon
- Device connection status indicator (dot: green=connected, gray=disconnected)
- Device name label

#### Send Tab
- **Device Selection**:
  - "Scan Devices" button
  - ComboBox showing discovered devices
  - Refresh button
  
- **Message Input**:
  - TextEdit for message content (multiline)
  - Character count label
  
- **File Input** (optional):
  - File path display
  - "Browse" button to select file
  - File size label
  
- **Send Button**:
  - Primary action button
  - Disabled when no device selected
  - Shows progress during transfer

#### Receive Tab
- **Listener Status**:
  - Toggle switch to start/stop listening
  - Status label (Listening/Stopped)
  
- **Received Data Display**:
  - ListWidget showing received messages/files
  - Timestamp for each item
  - Clear button
  
- **Auto-accept**:
  - Checkbox for auto-accepting connections

#### Status Bar
- Connection status
- Last action result
- Transfer progress

### Component States
- **Buttons**: Default, Hover (lighten 10%), Active (darken 5%), Disabled (50% opacity)
- **Inputs**: Default, Focus (blue border), Error (red border)
- **Toggle**: On (blue), Off (gray)

## Functionality Specification

### Core Features

1. **Device Scanning**
   - Scan for nearby Bluetooth LE devices
   - Display device name and address
   - Auto-refresh option
   - Show signal strength indicator

2. **Send Data**
   - Send text messages to selected device
   - Send files (with progress indication)
   - Connection management (connect/disconnect)
   - Error handling for failed transfers

3. **Receive Data**
   - Start/stop BLE advertising and listening
   - Receive text messages
   - Receive files (with save dialog)
   - Auto-save option

4. **Cross-Platform Compatibility**
   - Windows 10/11 support
   - macOS support
   - Linux support (bluez)

### User Interactions
1. User opens app → Auto-scan for devices
2. User clicks "Scan" → Refresh device list
3. User selects device → Enable send button
4. User enters message → Update character count
5. User clicks "Send" → Show progress, then success/error
6. User toggles "Listen" → Start/stop receiving
7. Received data appears in list → User can view/copy/save

### Edge Cases
- No Bluetooth adapter available → Show error message
- Bluetooth disabled → Prompt user to enable
- Device disconnects during transfer → Show error, allow retry
- No devices found → Show "No devices found" message
- Transfer fails → Show error with reason

## Acceptance Criteria

### Visual Checkpoints
- [ ] App window opens at 800x600
- [ ] Blue color scheme is applied
- [ ] Tab navigation works between Send/Receive
- [ ] Device list populates after scan
- [ ] Send button enables when device selected
- [ ] Status bar updates with actions

### Functional Checkpoints
- [ ] Device scanning discovers nearby BLE devices
- [ ] Can connect to a selected device
- [ ] Text messages can be sent
- [ ] Receiving mode can be started/stopped
- [ ] Received messages display in list
- [ ] Error states display appropriately

### Cross-Platform
- [ ] Runs on Windows without modification
- [ ] Runs on macOS without modification
- [ ] Runs on Linux without modification
