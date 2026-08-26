from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

AWS_RECOMMEND = "https://t8cba9rtnh.execute-api.us-east-1.amazonaws.com/prod/recommend"
AWS_BOT = "https://t8cba9rtnh.execute-api.us-east-1.amazonaws.com/prod/bot"

@app.route('/recommend', methods=['POST', 'OPTIONS'])
def recommend():
    if request.method == 'OPTIONS':
        return '', 204
    try:
        data = request.get_json()
        response = requests.post(AWS_RECOMMEND, json=data)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/bot', methods=['POST', 'OPTIONS'])
def bot():
    if request.method == 'OPTIONS':
        return '', 204
    try:
        data = request.get_json()
        response = requests.post(AWS_BOT, json=data)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Local proxy running on http://localhost:5001")
    app.run(host='localhost', port=5001, debug=True)
