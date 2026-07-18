import os
import requests

from flask import Flask

app = Flask(__name__)

PRODUCT_SERVICE = os.getenv(
    "PRODUCT_SERVICE",
    "http://product-service:8080"
)

@app.route("/health")
def health():
    return "OK"

@app.route("/")
def home():

    response = requests.get(
        f"{PRODUCT_SERVICE}/api/products"
    )

    return response.text

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=8080)