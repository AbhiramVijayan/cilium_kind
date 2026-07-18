from flask import Flask, jsonify

app = Flask(__name__)

products = [
    {"id":1,"name":"Laptop","price":1200},
    {"id":2,"name":"Phone","price":800},
    {"id":3,"name":"Keyboard","price":100}
]

@app.route("/health")
def health():
    return "OK"

@app.route("/api/products")
def get_products():
    return jsonify(products)

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=8080)