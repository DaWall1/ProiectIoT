
from flask import Flask, Response

app = Flask(__name__)

@app.route('/')
def map_page():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
      <title>Leaflet Map Example</title>
      <meta charset="utf-8" />
      <style>
        #map {
          height: 400px;
          width: 100%;
        }
      </style>
      <link
        rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      />
    </head>
    <body>
      <div id="map"></div>
      <script
        src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js">
      </script>
      <script>
        const lat = 3.9232946;
        const lng = -56.0246345;

        const map = L.map('map').setView([lat, lng], 13);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
          attribution: '© OpenStreetMap contributors',
        }).addTo(map);

        L.marker([lat, lng]).addTo(map)
          .bindPopup('Your Marker Here')
          .openPopup();
      </script>
    </body>
    </html>
    """
    return Response(html_content, mimetype='text/html')

if __name__ == '__main__':
    app.run(debug=True)
