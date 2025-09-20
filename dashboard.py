from flask import Flask, jsonify, render_template
from proxy_server import bandwidth_log, domain_visits

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/bandwidth")
def bandwidth():
    return jsonify(bandwidth_log)

@app.route("/top_domains")
def top_domains():
    from collections import Counter
    top = dict(Counter(domain_visits).most_common(10))
    return jsonify(top)

if __name__ == "__main__":
    app.run(port=5000)