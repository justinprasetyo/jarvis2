from flask import Flask, Response, request, jsonify
from flask_cors import CORS 


app = Flask(__name__)
CORS(app)

@app.route('/api/chat', methods=['POST'])
def handle_input():
    data = request.get_json() 

    if data is None:
        return jsonify({"error": "No valid data received"}), 400