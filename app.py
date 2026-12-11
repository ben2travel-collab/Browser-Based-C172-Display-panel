from flask import Flask, render_template
from flask_socketio import SocketIO
import socket
import struct
import threading

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

UDP_IP = "0.0.0.0"
UDP_PORT = 49005


def xplane_listener():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    print(f"Listening for full C172 Panel telemetry on port {UDP_PORT}...")

    while True:
        data, _ = sock.recvfrom(2048)
        if data[0:4] == b'DATA':
            payload = data[5:]
            flight_data = {}

            for i in range(0, len(payload), 36):
                block = payload[i:i + 36]
                if len(block) == 36:
                    values = struct.unpack('<i8f', block)
                    idx = values[0]

                    # --- MAIN SIX PACK ---
                    if idx == 3:
                        flight_data['airspeed'] = values[1]  # Indicated KIAS
                        flight_data['tas'] = values[2]  # vtru_ktas (True Airspeed)
                    elif idx == 4:
                        flight_data['vsi'] = values[3]  # Vertical Speed (ft/min)
                    elif idx == 6:
                        flight_data['oat'] = values[1]  # Outside Air Temp (Celsius)
                    elif idx == 16:
                        flight_data['turnRate'] = values[3]  # Yaw rate (Turn Coordinator)
                    elif idx == 17:
                        flight_data['pitch'] = values[1]  # Pitch degrees
                        flight_data['roll'] = values[2]  # Roll degrees
                        flight_data['heading_mag'] = values[4]  # Magnetic heading (Directional Gyro)
                    elif idx == 18:
                        flight_data['slip'] = values[2]  # Dampened Sideslip (Inclinometer ball)
                    elif idx == 20:
                        flight_data['altitude'] = values[6]  # Indicated Altitude (accounts for baro setting)
                        # --- AUTOPILOT ---
                    elif idx == 118:
                        # values[0] or values[1] is usually the commanded heading bug depending on the aircraft
                        flight_data['heading_bug'] = values[2]

                    # --- ENGINE & SYSTEMS ---
                    elif idx == 7:
                        flight_data['baro'] = values[1] # Barometric Values
                        flight_data['vacuum'] = values[3]  # System pressure / Vacuum suction
                    elif idx == 37:
                        flight_data['rpm'] = values[1]  # Engine RPM
                    elif idx == 45:
                        flight_data['fuel_flow'] = values[1]  # Fuel flow
                    elif idx == 47:
                        flight_data['egt'] = values[1]  # Exhaust Gas Temp
                    elif idx == 49:
                        flight_data['oil_press'] = values[1]  # Oil Pressure
                    elif idx == 50:
                        flight_data['oil_temp'] = values[1]  # Oil Temp
                    elif idx == 52:
                        flight_data['amps'] = values[1]  # Alternator Amps
                    elif idx == 54:
                        flight_data['volts'] = values[1]  # System Volts
                    elif idx == 62:
                        flight_data['fuel_left'] = values[1]  # Left tank weight/qty
                        flight_data['fuel_right'] = values[2]  # Right tank weight/qty
                        # --- ELECTRICAL / BATTERY ---

                    elif idx == 54:
                        #print(f"Row 54 (Volts): {values}")
                        flight_data['volts'] = values[1]
                        flight_data['batt_switch'] = 1.0  # Force the display ON

                    elif idx == 57:
                        #print(f"Row 57 (Switch): {values}")
                        # Usually values[0] or values[1]
                        flight_data['batt_switch'] = values[0]

                        # --- NAVIGATION RADIOS ---
                    elif idx == 98:
                        flight_data['nav1_obs'] = values[1]  # NAV 1 OBS dial
                        flight_data['nav2_obs'] = values[2]  # NAV 2 OBS dial
                    elif idx == 99:
                        flight_data['nav1_cdi'] = values[1]  # NAV 1 Localizer deviation (dots)
                        flight_data['nav1_gs'] = values[2]  # NAV 1 Glideslope deviation (dots)
                        flight_data['nav1_to_from'] = values[3]  # NAV 1 Flag (0=Off, 1=To, 2=From)
                    elif idx == 100:
                        flight_data['nav2_cdi'] = values[1]  # NAV 2 Localizer deviation (dots)
                        flight_data['nav2_to_from'] = values[3]  # NAV 2 Flag (0=Off, 1=To, 2=From)
                    elif idx == 101:
                        flight_data['adf_bearing'] = values[1]  # Relative ADF bearing
                    
            # Broadcast the complete dictionary to the web frontend
            if flight_data:
                socketio.emit('telemetry', flight_data)


@app.route('/')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    listener_thread = threading.Thread(target=xplane_listener, daemon=True)
    listener_thread.start()
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, use_reloader=False)