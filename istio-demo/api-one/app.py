from flask import Flask, jsonify
import socket
import os
from datetime import datetime

app = Flask(__name__)

employees = [
    {
        "id": 1,
        "name": "John",
        "department": "Engineering"
    },
    {
        "id": 2,
        "name": "Alice",
        "department": "HR"
    },
    {
        "id": 3,
        "name": "David",
        "department": "Finance"
    }
]

@app.route("/employees")
def get_employees():
    return jsonify({
        "service": "Employee API",
        "version": "v1",
        "hostname": socket.gethostname(),
        "pod_ip": socket.gethostbyname(socket.gethostname()),
        "node": os.getenv("NODE_NAME", "Unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "employees": employees
    })

@app.route("/employees/<int:id>")
def get_employee(id):
    employee = next((e for e in employees if e["id"] == id), None)

    if employee:
        return jsonify(employee)

    return jsonify({"error": "Employee not found"}), 404

@app.route("/health")
def health():
    return "OK"

@app.route("/")
def home():
    return jsonify({
        "service": "Employee API",
        "version": "v1",
        "hostname": socket.gethostname(),
        "pod_ip": socket.gethostbyname(socket.gethostname()),
        "node": os.getenv("NODE_NAME", "Unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "message": "Welcome to the Employee API"
    })
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)