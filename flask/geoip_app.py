from flask import Flask, request, render_template_string
import requests
import threading
import time

app = Flask(__name__)

# Template for displ form + result
HTML_TEMPLATE = """
<!doctype html>
<title>GeoIP Info</title>
<h2>Unesi IP adresu</h2>
<form method="POST">
  <input name="ip" placeholder="npr. 8.8.8.8" required>
  <input type="submit" value="Prikaži GeoIP">
</form>

{% if data %}
  <h3>GeoIP Informacije za {{ ip }}</h3>
  <ul>
    {% for key, value in data.items() %}
      <li><strong>{{ key }}</strong>: {{ value }}</li>
    {% endfor %}
  </ul>
{% endif %}
"""

# Global IP for background thread (bg refresh)
last_ip = None

def fetch_and_print_geoip():
    """Funkcija koja u petlji svake minute uzima geoip podatke za poslednji IP"""
    global last_ip
    while True:
        if last_ip:
            try:
                response = requests.get(f"http://www.geoplugin.net/json.gp?ip={last_ip}")
                if response.ok:
                    data = response.json()
                    print(f"[GeoIP Refresh for {last_ip}]")
                    for k, v in data.items():
                        print(f"{k}: {v}")
                    print("-" * 40)
                else:
                    print("Greška prilikom pozivanja API-ja.")
            except Exception as e:
                print("Greška:", e)
        time.sleep(60)  # wait 1 min

@app.route("/", methods=["GET", "POST"])
def index():
    global last_ip
    data = None
    ip = None

    # Form submission
    if request.method == "POST":
        ip = request.form.get("ip")
        last_ip = ip  # IP background check
        try:
            response = requests.get(f"http://www.geoplugin.net/json.gp?ip={ip}")
            if response.ok:
                data = response.json()
            else:
                data = {"error": "Greška pri dohvatanju podataka."}
        except Exception as e:
            data = {"error": str(e)}
    # rendering HTML template w data
    return render_template_string(HTML_TEMPLATE, data=data, ip=ip)

if __name__ == "__main__":
    # Start background thread
    thread = threading.Thread(target=fetch_and_print_geoip, daemon=True)
    thread.start()

    app.run(host="0.0.0.0", port=8080)
