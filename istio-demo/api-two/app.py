from flask import Flask, jsonify, request
import socket
import os
from datetime import datetime

app = Flask(__name__)

@app.route("/calculate")
def calculate():

    operation = request.args.get("op")
    a = float(request.args.get("a", 0))
    b = float(request.args.get("b", 0))

    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":

        if b == 0:
            return jsonify({"error": "Division by zero"}), 400

        result = a / b

    else:
        return jsonify({
            "error": "Supported operations: add, subtract, multiply, divide"
        }), 400

    return jsonify({
        "service": "Calculator API",
        "version": "v1",
        "hostname": socket.gethostname(),
        "pod_ip": socket.gethostbyname(socket.gethostname()),
        "node": os.getenv("NODE_NAME", "Unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "operation": operation,
        "a": a,
        "b": b,
        "result": result
    })


@app.route("/health")
def health():
    return "OK"

@app.route("/")
def home():
    return jsonify({
        "service": "Calculator API",
        "version": "v1",
        "hostname": socket.gethostname(),
        "pod_ip": socket.gethostbyname(socket.gethostname()),
        "node": os.getenv("NODE_NAME", "Unknown"),
        "timestamp": datetime.utcnow().isoformat(),
        "message": "Welcome to the Calculator API"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)