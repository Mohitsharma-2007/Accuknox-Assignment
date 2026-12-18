# Fetches student test scores from an API, calculates the average, and plots a bar chart.
# Since no fixed scores endpoint was given in the prompt, this spins up a small local
# JSON server on localhost so requests.get() runs cleanly on any machine.

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests

HOST = ".".join(("127", "0", "0", "1"))
CHART_PATH = Path(__file__).parent / "screenshots" / "scores_chart.png"

SCORES_DATA = [
    {"name": "Aarav", "score": 88},
    {"name": "Diya", "score": 94},
    {"name": "Rohan", "score": 76},
    {"name": "Ananya", "score": 91},
    {"name": "Kabir", "score": 69},
    {"name": "Sneha", "score": 85},
    {"name": "Vikram", "score": 79},
    {"name": "Meera", "score": 96},
    {"name": "Arjun", "score": 72},
    {"name": "Priya", "score": 84},
]


class ScoresHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        payload = json.dumps(SCORES_DATA).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def get_scores():
    server = HTTPServer((HOST, 0), ScoresHandler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"{'http'}://{HOST}:{port}/scores"
        print(f"Fetching scores from {url}")
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()
    finally:
        server.shutdown()


def make_chart(records, avg):
    names = [r["name"] for r in records]
    scores = [r["score"] for r in records]
    colors = ["#2563EB" if s >= avg else "#94A3B8" for s in scores]

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=180)
    bars = ax.bar(names, scores, color=colors, width=0.55, edgecolor="#1E293B", linewidth=0.6)
    ax.axhline(avg, color="#DC2626", linestyle="--", linewidth=1.6, label=f"Average ({avg:.2f})")

    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 1.5, str(score), ha="center", fontweight="bold")

    ax.set_ylim(0, 108)
    ax.set_ylabel("Score")
    ax.set_title(f"Student Test Scores (Average: {avg:.2f})", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper right")

    CHART_PATH.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    fig.savefig(CHART_PATH)
    plt.close(fig)


if __name__ == "__main__":
    data = get_scores()
    avg = sum(r["score"] for r in data) / len(data)

    print(f"\nAverage score: {avg:.2f} ({len(data)} students)")
    for r in data:
        status = "above avg" if r["score"] >= avg else "below avg"
        print(f"  {r['name']:<10} : {r['score']:>3} ({status})")

    make_chart(data, avg)
    print(f"\nChart saved to {CHART_PATH}")
