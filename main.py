import os
from flask import Flask, jsonify, request
from datetime import datetime
import threading
import json

# --- GLOBAL STATE ---
# This variable holds the data that the Joiner Bots will read.
latest_server_data = {
    "ServerId": None,
    "TimeFound": None
}

api = Flask(__name__)

# --- 1. RECEIVER ENDPOINT (The Finder Bot POSTs here) ---

@api.route('/webhook', methods=['POST'])
def receive_webhook():
    """Listens for the direct POST request from the Finder Script."""

    # 2. Receives the JSON data from the webhook.
    if not request.json:
        return jsonify({"status": "error", "message": "Content must be JSON"}), 400

    data = request.json
    new_server_id = data.get("jobId")

    if new_server_id:
        global latest_server_data

        if new_server_id != latest_server_data["ServerId"]:
            # 3. Calls your script or function with the received data.
            latest_server_data["ServerId"] = new_server_id
            latest_server_data["TimeFound"] = datetime.now().isoformat()

            print(f"--- SUCCESS: New Server ID Received --- ID: {new_server_id}")

        # 4. Sends back a response so the webhook knows it worked.
        return jsonify({"status": "success", "message": "Server ID updated"}), 200
    else:
        return jsonify({"status": "error", "message": "Missing 'jobId' in payload"}), 400


# --- 2. SERVER ENDPOINT (The Joiner Scripts GET from here) ---

@api.route('/latest_server', methods=['GET'])
def get_latest_server():
    """Serves the latest Server ID to all Joiner Scripts."""

    if latest_server_data["ServerId"]:
        return jsonify(latest_server_data), 200
    else:
        return jsonify({"error": "No hot server ID found yet"}), 404

if __name__ == '__main__':
    # Render specifies the port dynamically via the PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting Flask Bridge on port {port}...")
    api.run(host='0.0.0.0', port=port)