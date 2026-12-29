from flask import Flask, request, jsonify, render_template
from flask_cors import CORS 
import requests
import json
import os

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def handle_input():
    data = request.get_json() 

    if 'message' not in data or data is None:
        return jsonify({"error": "No valid data received"}), 400

    ollama_response = requests.post(
        'http://localhost:11434/api/chat',
        json={
            "model": "qwen3.5:9b",
            "messages": [{
                "role": "user",
                "content": data['message']
            }],
            "think": False,
            "streaming": False,
            "options": {
            #"num_predict": 500000
        }
        })
    response_arr = ollama_response.text.strip().split('\n')
    full_response = ""
    for per_token_res in response_arr:
        print(json.loads(per_token_res)['message']['content'])
        full_response += json.loads(per_token_res)['message']['content']
    return jsonify(full_response)

if __name__ == '__main__':
    app.run(port=int(os.environ.get("PORT", 8080)), threaded=True, debug=False)