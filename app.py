from flask import Flask, request, jsonify, render_template
from flask_cors import CORS 
import requests
import json
import os

from llm import get_ollama_response, get_ollama_embedding
from db import update_memory

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def handle_input():
    data = request.get_json() 

    if 'message' not in data or data['message'] == "":
        return jsonify({"error": "No valid data received"}), 400

    ollama_response = get_ollama_response(data['message'])
    ollama_embedding = get_ollama_embedding(data['message'])
    update_memory(data['message'], ollama_embedding)
    return jsonify(ollama_response)

@app.route('/api/chat/embedding', methods=['POST'])
def handle_embedding():
    data = request.get_json() 

    if 'message' not in data or data == "":
        return jsonify({"error": "No valid data received"}), 400

    embedding_list = get_ollama_embedding(data['message'])
    return jsonify(embedding_list)

if __name__ == '__main__':
    app.run(port=int(os.environ.get("PORT", 8080)), threaded=True, debug=False)