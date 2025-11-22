
# Cod pentru simularea actualizării datelor
 
import requests
import time
from datetime import datetime

# Current timestamp in seconds
current_timestamp = time.time()
readable_date = datetime.fromtimestamp(current_timestamp).isoformat()
print("Current timestamp:", readable_date)

value = int(input("Enter new analog value to send to server: "))
value_raw = int(input("Enter corresponding raw (digital) value: "))
# lat = float(input("Enter latitude: "))
# lng = float(input("Enter longitude: "))

# Send POST request to server with updated values including coordinates
response = requests.post("http://localhost:5000/sensor_update", json={
    "value": value,
    "value_raw": value_raw,
    "ora_exacta": readable_date,
    
})

print("Server responded with:", response.text)


