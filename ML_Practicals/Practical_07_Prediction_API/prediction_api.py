import json
import pickle
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

with Path(__file__).with_name('iris_model.pkl').open('rb') as file:
    model = pickle.load(file)  # Only load the trusted model included here.
names = ['setosa', 'versicolor', 'virginica']

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != '/predict':
            self.send_error(404, 'Use POST /predict')
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > 4096:
                raise ValueError('Request body must be 1-4096 bytes')
            payload = json.loads(self.rfile.read(length))
            features = payload['features']
            if len(features) != 4 or not all(
                    isinstance(x, (int, float)) and not isinstance(x, bool)
                    and -1000 < x < 1000 for x in features):
                raise ValueError('features must contain four finite numbers')
            prediction = int(model.predict([features])[0])
            result = {'prediction': names[prediction], 'class_id': prediction}
            status = 200
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            result, status = {'error': str(error)}, 400
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    print('Listening at http://127.0.0.1:8000/predict')
    HTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
