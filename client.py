

# client.py

import requests
import time

last_value = 0

while True:
    try:
        response = requests.get(f'http://localhost:5000/poll?last_value={last_value}')
        data = response.json()
        if data["new_value"] != last_value:
            print("New data received:", data["new_value"])
            last_value = data["new_value"]
        else:
            print("No new data")
    except Exception as e:
        print("Error:", e)

    time.sleep(1)
