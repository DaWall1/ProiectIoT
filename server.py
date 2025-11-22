# server.py
from flask import Flask, request, jsonify, Response
import time
import json
import datetime
import mysql.connector
from flask import redirect
import threading
from flask_socketio import SocketIO, emit
from pyngrok import ngrok

poll_condition = threading.Condition()
new_data_available = False

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Dummy shared state
latest_data = {
    "value": 0,           # analogică în mV
    "value_raw": 0,       # digitală brută
    "ora_exacta": None
}
adc_requested = False  # Flag pentru cerere ADC



@app.route('/')
def index():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Live Data from 3 Sensors - 1 Microcontroller</title>
        <link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Roboto">
        <script src="https://cdn.socket.io/4.3.2/socket.io.min.js"></script>
        <style>
            body {
                margin: 0;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: #87CEFA;
                display: flex;
                flex-direction: column;
                align-items: center;
                min-height: 100vh;
                padding-top: 30px;
            }
            h1 {
                color: #00796b;
                margin-bottom: 20px;
            }
            .sensor-container {
                display: flex;
                gap: 20px;
                flex-wrap: wrap;
                justify-content: center;
                margin-bottom: 30px;
            }
            .sensor-panel {
                background: white;
                border-radius: 12px;
                padding: 20px;
                width: 350px;
                box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
            }
            .data-section {
                text-align: left;
            }
            .coords {
                display: flex;
                justify-content: space-between;
                font-weight: bold;
                margin-top: 10px;
            }
            #map {
                height: 350px;
                width: 90%;
                border-radius: 12px;
                margin-top: 20px;
            }
        </style>
    </head>
    <body>
        <h1>Proiect DACIOT 2025 - 3 Senzori pe același microcontroller</h1>

        <!-- Sensors -->
        <div class="sensor-container">
            <!-- Sensor 1 -->
            <div class="sensor-panel">
                <h2>Sensor 1</h2>
                <div class="data-section">
                    <h3>Valoarea digitală ADC:</h3>
                    <p id="value_raw_1">Se așteaptă valori...</p>
                    <h3>Valoarea analogică ADC (mV):</h3>
                    <p id="value_1">Se așteaptă valori...</p>
                    <h4>Momentul măsurării:</h4>
                    <p id="timestamp_1">Se așteaptă valori...</p>
                </div>
            </div>

              

            <!-- Sensor 2 -->
            <div class="sensor-panel">
                <h2>Sensor 2</h2>
                <div class="data-section">
                    <h3>Valoarea digitală ADC:</h3>
                    <p id="value_raw_2">Se așteaptă valori...</p>
                    <h3>Valoarea analogică ADC (mV):</h3>
                    <p id="value_2">Se așteaptă valori...</p>
                    <h4>Momentul măsurării:</h4>
                    <p id="timestamp_2">Se așteaptă valori...</p>
                </div>
            </div>

            

            <!-- Sensor 3 -->
            <div class="sensor-panel">
                <h2>Sensor 3</h2>
                <div class="data-section">
                    <h3>Valoarea digitală ADC:</h3>
                    <p id="value_raw_3">Se așteaptă valori...</p>
                    <h3>Valoarea analogică ADC (mV):</h3>
                    <p id="value_3">Se așteaptă valori...</p>
                    <h4>Momentul măsurării:</h4>
                    <p id="timestamp_3">Se așteaptă valori...</p>
                </div>
            </div>
        </div>

         <script src="https://cdn.socket.io/4.3.2/socket.io.min.js"></script>
<script>
    const socket = io();

    socket.on('new_data', function(data) {
        const id = data.sensor_id;
        document.getElementById("value_" + id).innerText = data.value;
        document.getElementById("value_raw_" + id).innerText = data.value_raw;
        document.getElementById("timestamp_" + id).innerText = data.ora_exacta;
    });
</script>


        <!-- One Map for the microcontroller -->
        <div class="coords">
            <span>Latitudine: <span id="lat">37.4220656</span></span>
            <span>Longitudine: <span id="lng">-122.0840897</span></span>
        </div>
        <div id="map"></div>

        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <script>
            document.addEventListener("DOMContentLoaded", function() {
                const lat = parseFloat(document.getElementById("lat").innerText);
                const lng = parseFloat(document.getElementById("lng").innerText);
                const map = L.map('map').setView([lat, lng], 13);
                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                  attribution: '© OpenStreetMap contributors',
                }).addTo(map);
                L.marker([lat, lng]).addTo(map).bindPopup("Microcontroller location").openPopup();
            });
        </script>
    </body>
    </html>
    """
    

    return Response(html_content, mimetype='text/html')

  



#update

@app.route('/sensor_update', methods=['POST'])
def update():
    data = request.get_json()
    sensor_id = data.get("sensor_id")   # <-- New
    latest_data["value"] = data.get("value", latest_data.get("value"))
    latest_data["value_raw"] = data.get("value_raw", latest_data.get("value_raw"))
    latest_data["ora_exacta"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute(
            "INSERT INTO sensor_readings (val_analogică, val_digitală, device_id, sensor_id, timestamp) VALUES (%s, %s, %s, %s, %s)",
            (latest_data["value"], latest_data["value_raw"], "esp32-002", sensor_id, latest_data["ora_exacta"])
        )
        connection.commit()
    except Exception as e:
        return jsonify({"error": f"DB insert failed: {str(e)}"}), 500

    # Emit which sensor got updated
    socketio.emit('new_data', {
        "sensor_id": sensor_id,
        "value": latest_data["value"],
        "value_raw": latest_data["value_raw"],
        "ora_exacta": latest_data["ora_exacta"]
    })

    return jsonify({
        "message": f"Sensor {sensor_id} value updated and broadcasted",
        "value": latest_data["value"],
        "value_raw": latest_data["value_raw"],
        "ora_exacta": latest_data["ora_exacta"]
    })


@app.route('/gps', methods=['POST'])
def gps():
    data = request.get_json()
    latest_data["lat"] = data.get("lat", latest_data.get("lat"))
    latest_data["lng"] = data.get("lng", latest_data.get("lng"))
    latest_data["ora_exacta"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute(
            "INSERT INTO sensor_readings ( lat, lng, device_id, timestamp) VALUES (%s, %s, %s, %s, %s, %s)",
            (latest_data["lat"], latest_data["lng"], "esp32-002", latest_data["ora_exacta"])
        )
        connection.commit()
    except Exception as e:
        return jsonify({"error": f"DB insert failed: {str(e)}"}), 500

    socketio.emit('new_data', {
        
        "lat": latest_data["lat"],
        "lng": latest_data["lng"],
        "ora_exacta": latest_data["ora_exacta"]
    })

    return jsonify({
        "message": "GPS data updated and broadcasted",
        "lat": latest_data["lat"],
        "lng": latest_data["lng"],
        "ora_exacta": latest_data["ora_exacta"]
    })




# WebSocket connection log
@socketio.on('connect')
def handle_connect():
    print("Client connected")

@socketio.on('disconnect')
def handle_disconnect():
    print("Client disconnected")



# Verificarea conexiunii


def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Lapin$136",
        database="iot_bd"
    )

connection = get_db_connection()
cursor = connection.cursor()


    
@app.route('/graph')
def graph():
    try:
        

        cursor.execute("SELECT val_digitală, val_analogică FROM sensor_readings ORDER BY timestamp ASC")
        rows = cursor.fetchall()

        # Separate into two lists: timestamps and temperatures
        # timestamps = [row[0].strftime('%Y-%m-%d %H:%M:%S') for row in rows]

        digital_values = [row[0] for row in rows]
        analog_values = [row[1] for row in rows]

      # Convert to JSON format
        digital_values_json = json.dumps(digital_values)
        analog_values_json = json.dumps(analog_values)
       


        # HTML with embedded data and Chart.js for plotting
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Temperature Graph</title>
            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            <script src="https://cdn.jsdelivr.net/npm/chartjs-adapter-date-fns"></script>
            


          <style>
        body {{
            margin: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(to right, #e0f7fa, #fffde7);
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 50px 20px;
        }}

        h1 {{
            color: #00796b;
            margin-bottom: 30px;
        }}

        canvas {{
            background-color: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
        }}

        .btn-home {{
            margin-top: 40px;
            background-color: #0288d1;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-size: 1em;
            cursor: pointer;
            transition: background-color 0.2s;
        }}

        .btn-home:hover {{
            background-color: #0277bd;
        }}
    </style>

        </head>
        <body>
            <h1>Valoarea analogică în funcție de cea digitală</h1>
            <canvas id="tempChart" width="900" height="400"></canvas>
            <button class="btn-home" onclick="location.href='/'">Înapoi la pagina principală</button> 
            
            <script>
                const labels = {digital_values_json};
                const data = {{
                    labels: labels,
                    datasets: [{{
                        label: 'Temperature (°C)',
                        data: {analog_values_json},
                        borderColor: 'rgba(255, 99, 132, 1)',
                        backgroundColor: 'rgba(255, 99, 132, 0.2)',
                        tension: 0,
                        fill: true
                    }}]
                }};

                const config = {{
                    type: 'line',
                    data: data,
                    options: {{
                        scales: {{
                            x: {{
                                type: 'time',
                                time: {{
                                    unit: 'minute'
                                }},
                                title: {{
                                    display: true,
                                    text: 'Valoare digitală'
                                }}
                            }},
                            y: {{
                                title: {{
                                    display: true,
                                    text: 'Valoare analogică(mV)'
                                }}
                            }}
                        }}
                    }}
                }};

                new Chart(document.getElementById('tempChart'), config);
            </script>
        </body>
        </html>
        """
        return Response(html_content, mimetype='text/html')
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/trigger_adc', methods=['POST'])
def trigger_adc():
    global adc_requested
    adc_requested = True
    return jsonify({"status": "ADC request set to TRUE"})


@app.route('/check_adc_request', methods=['GET'])
def check_adc_request():
    global adc_requested
    if adc_requested:
        adc_requested = False  # Resetăm pentru one-shot
        return jsonify({"trigger": True})
    else:
        return jsonify({"trigger": False})




    



if __name__ == '__main__': socketio.run(app, host='0.0.0.0', port=5000, debug=True)