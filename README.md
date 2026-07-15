# LAN Device Scanner

A self-hosted web app that scans your local WiFi network and shows which devices are connected — built for home users and small offices who want a quick, no-install way to check "who's on my network" from any browser.

![Screenshot](screenshot.png)

## Features

- One-tap network scan triggered from a mobile-friendly web page
- Discovers every device on the local subnet, including IP address, MAC address, and hostname (via reverse DNS)
- Automatically labels your own machine ("This PC") and the router
- Live device count and last-scanned timestamp
- Runs locally on your PC and is accessible from any device on the same WiFi network (e.g. your phone)

## Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, vanilla JavaScript (no build step, no frameworks)
- **Networking:** Windows `ping` and `arp` commands via `subprocess`, concurrent scanning with `ThreadPoolExecutor`

## Getting Started

### Prerequisites

- Windows (the scanner relies on the Windows `ping` and `arp -a` command output format)
- Python 3.10+

### Installation

```bash
git clone https://github.com/Lzefron/LanDeviceScanner.git
cd LanDeviceScanner
python -m venv venv
venv\Scripts\activate
pip install flask
```

### Running

```bash
python app.py
```

The app starts on port 5000 and prints a URL you can open on your phone or PC, as long as the device is on the same WiFi network, e.g.:

```
Open this on your phone (same WiFi): http://192.168.1.42:5000
```

Open that URL in a browser and tap **Scan Now** to list connected devices.
