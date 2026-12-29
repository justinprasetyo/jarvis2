import requests, json

def get_ollama_response(message):
    ollama_response = requests.post(
        'http://localhost:11434/api/chat',
        json={
            "model": "qwen3.5:9b",
            "messages": [{
                "role": "user",
                "content": message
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
        full_response += json.loads(per_token_res)['message']['content']
    return full_response

def get_ollama_embedding(message):
    embedding_list = requests.post(
            'http://localhost:11434/api/embed',
            json={
                "model": "nomic-embed-text",
                "input": message
            })
    return embedding_list.json()['embeddings'][0]