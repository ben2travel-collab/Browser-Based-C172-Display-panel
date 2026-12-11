# Cessna 172SP Web Instrument Panel for X-Plane 11

A real-time, web-based Cessna 172SP instrument panel (Six-Pack, Nav/ADF radios, and Engine/System gauges) driven by X-Plane 11 UDP telemetry via Python, Flask, and Socket.IO.

---

## 1. File System Setup

Ensure your project directory matches the following structure so that Flask can properly serve the HTML template and gauge artwork:

```text
C172-Web-Panel/
├── app.py                  # Main Python UDP listener and Flask web server
├── Launch_Panel.bat        # Optional desktop shortcut script (see Section 5)
├── templates/
│   └── index.html          # Frontend instrument layout, CSS, and telemetry JS
└── static/
    ├── AirSpeedBack.png    # All gauge background plates, bezels, and needles
    ├── AltDial.png
    └── ...                 # (Place all custom gauge .png assets here)
```

---

## 2. Python Installation & Setup (Windows)

1. **Install Python:**
   * Download the latest Python 3 installer for Windows from [python.org](https://www.python.org/downloads/).
   * **CRITICAL:** During installation, check the box at the bottom that says **"Add Python to PATH"** before clicking *Install Now*.

2. **Install Required Libraries:**
   * Open Command Prompt (`cmd`) or PowerShell.
   * Navigate to your project folder:
     ```cmd
     cd C:\path\to\your\C172-Web-Panel
     ```
   * Install Flask and Flask-SocketIO:
     ```cmd
     pip install flask flask-socketio
     ```

3. **Run the Server:**
   * Start the telemetry listener by running:
     ```cmd
     python app.py
     ```
   * The server will begin listening for X-Plane telemetry on UDP port `49005` and host the web interface at `http://localhost:5000`.

---

## 3. X-Plane 11 Data Output Configuration

To feed live flight data to the dashboard, configure X-Plane's network output:

1. Launch X-Plane 11 and open **Settings** (top-right gear icon) -> **Data Output**.
2. In the **Network Configuration** section (bottom right):
   * Check **Send network data output**.
   * Set **IP Address** to `127.0.0.1` (if running on the same PC) or the local IP address of the PC running the Python script.
   * Set **Port** to `49005`.
3. In the main **Data Output** list, check the **Network via UDP** (4th checkbox column) for the following exact rows:

| Row # | X-Plane Data Group | Driven Dashboard Instruments |
| :--- | :--- | :--- |
| **3** | Speeds | Airspeed Indicator (IAS & TAS ring) |
| **4** | Mach, VVI, G-load | Vertical Speed Indicator (VSI) |
| **6** | Atmosphere: aircraft | Davtron OAT (Outside Air Temperature) |
| **7** | System pressures | Altimeter QNH Ring & Vacuum Suction Gauge |
| **16** | Angular velocities | Turn Coordinator (Airplane bank rate) |
| **17** | Pitch, roll, & headings | Attitude Indicator & Heading Indicator |
| **18** | AoA, side-slip, paths | Turn Coordinator (Inclinometer slip ball) |
| **20** | Latitude, longitude, altitude | Altimeter (100s, 1,000s, and 10,000s needles) |
| **37** | Engine RPM | Tachometer |
| **45** | Fuel flow | EGT / Fuel Flow Gauge (Right needle) |
| **47** | EGT | EGT / Fuel Flow Gauge (Left needle) |
| **49** | Oil pressure | Oil Temp / Pressure Gauge (Right needle) |
| **50** | Oil temperature | Oil Temp / Pressure Gauge (Left needle) |
| **52** | Generator amperage | Vacuum / Ammeter Gauge (Right needle) |
| **54** | Battery voltage | Davtron Volts Display |
| **62** | Fuel weights | Fuel Quantity Gauge (Left & Right tanks) |
| **98** | NAV 1/2 OBS | VOR 1 & VOR 2 OBS Compass Cards |
| **99** | NAV 1 deflections | VOR 1 CDI, Glideslope, and TO/FROM Flags |
| **100** | NAV 2 deflections | VOR 2 CDI and TO/FROM Flag |
| **101** | ADF 1/2 status | ADF Homing Needle |
| **118** | Autopilot modes / values | Heading Indicator Bug *(Optional)* |

---

## 4. Calibrating & Locking Gauge Positions

The dashboard includes a built-in visual layout editor so you can align and resize instruments to fit any monitor or physical bezel cutout.

1. **Enable Calibration Mode:**
   * Click the blue **Enable Calibration Mode** button at the bottom of the screen.
   * Gauges will display a dashed yellow border.
2. **Reposition & Resize:**
   * **Move:** Click and drag the center of any gauge to move it.
   * **Resize:** Click and drag the bottom-right corner handle of any gauge to scale it.
3. **Export Layout JSON:**
   * Once satisfied with your layout, click the green **Export Layout to Screen** button.
   * A text box will appear containing a JSON dictionary of exact `top`, `left`, `width`, and `height` pixel coordinates for every gauge ID (e.g., `"gauge-airspeed"`).
   * Copy this JSON text to your clipboard and click **Close JSON**.
4. **Lock in Positions Permanently:**
   * Open `templates/index.html` in a text editor.
   * Locate each gauge wrapper `<div id="gauge-..." class="gauge-wrapper..." style="...">` and update its inline `style` values (`top`, `left`, `width`, `height`) to match your exported JSON.
   * Save `index.html` and refresh your browser. Your layout is now permanently locked in.

---

## 5. Launching in Chrome Kiosk Mode (.bat File)

To run the panel full-screen without browser address bars, tabs, or window borders—and automatically start the Python backend—create a `.bat` file on your Desktop:

1. Right-click on your Windows Desktop and select **New -> Text Document**.
2. Paste the following script into the file (update the `cd` path to match where you saved your project):

```batch
@echo off
title C172 Panel Server

:: 1. Navigate to the project directory and start the Python server in the background
cd /d "C:\path\to\your\C172-Web-Panel"
start /min "C172 Telemetry" cmd /c "python app.py"

:: 2. Wait 3 seconds for Flask to initialize
timeout /t 3 /nobreak >nul

:: 3. Launch Google Chrome in full-screen Kiosk Mode
start "" "chrome.exe" --kiosk --app=http://localhost:5000

exit
```

3. Click **File -> Save As...**
4. Change **Save as type** to **All Files (*.*)** and name the file `Launch_C172_Panel.bat`.
5. Double-click `Launch_C172_Panel.bat` to launch your panel. *(Tip: Press `Alt + F4` to exit Chrome Kiosk mode when finished).*
