# PCB Vision — Soldering Inspection Platform

Cross-platform PCB soldering visual inspection application supporting **Windows** and **Raspberry Pi (Linux ARM64)**.

---

## Quick Start on Raspberry Pi

Recommended OS: **Raspberry Pi OS (64-bit / Bookworm or newer)** with Python 3.10+.

### 1. Install system dependencies
```bash
sudo apt update
sudo apt install -y git python3-venv python3-pip libgl1 libglib2.0-0 libopenblas-dev
```

### 2. Clone the repository & run setup
```bash
git clone <your-repo-url> solder_Joint
cd solder_Joint
chmod +x setup_rpi.sh
./setup_rpi.sh
```

Or manually:
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Run the application
```bash
source venv/bin/activate
python app.py
```

By default on Linux/Raspberry Pi, the server binds to `0.0.0.0:5000`, so you can open it from any browser on your network at:
`http://<raspberry-pi-ip>:5000`

> **Note on DINOv2 Model**: `models/` is excluded from git. On first run without local `models/dinov2/` files, `pcb_identity.py` automatically downloads `dinov2_vits14` via `torch.hub` and caches it in `~/.cache/torch/hub`. For offline Raspberry Pi deployments, copy the `models/dinov2/` folder into the project directory.

---

## Quick Start on Windows

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

On Windows, the server defaults to `127.0.0.1:5000` and automatically opens your default browser.

---

## Optional Environment Variables

| Variable | Default | Description |
|---|---|---|
| `PCB_HOST` | `127.0.0.1` (Windows) / `0.0.0.0` (Linux) | Bind host address |
| `PCB_PORT` | `5000` | HTTP server port |
| `PCB_NO_BROWSER` | `0` | Set to `1` to disable auto-opening the browser |
