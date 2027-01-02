from flask import Flask, request, jsonify, render_template
import os

from llm import get_ollama_response, get_ollama_embedding
from db import update_memory, init_db, update_chat_history
from memory import make_content_args
from tts import speak

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def handle_input():
    data = request.get_json() 

    if 'message' not in data or data['message'] == "":
        return jsonify({"error": "No valid data received"}), 400

    ollama_embedding = get_ollama_embedding(data['message'])
    ollama_prompt_args = make_content_args(data['message'], ollama_embedding)
    ollama_response = get_ollama_response(ollama_prompt_args)

    update_memory(data['message'], ollama_embedding)
    update_chat_history(data['message'], ollama_response)

    speak(ollama_response)
    return jsonify(ollama_response)

@app.route('/api/chat/embedding', methods=['POST'])
def handle_embedding():
    data = request.get_json() 

    if 'message' not in data or data == "":
        return jsonify({"error": "No valid data received"}), 400

    embedding_list = get_ollama_embedding(data['message'])
    return jsonify(embedding_list)

if __name__ == '__main__':
    init_db()
    app.run(port=int(os.environ.get("PORT", 8080)), threaded=True, debug=False)
