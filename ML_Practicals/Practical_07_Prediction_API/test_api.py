import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

server = subprocess.Popen([sys.executable, str(Path(__file__).with_name('prediction_api.py'))],
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
try:
    for attempt in range(30):
        try:
            data = json.dumps({'features': [5.1, 3.5, 1.4, 0.2]}).encode()
            request = Request('http://127.0.0.1:8000/predict', data=data,
                              headers={'Content-Type': 'application/json'})
            with urlopen(request, timeout=2) as response:
                result = json.load(response)
            assert result['prediction'] == 'setosa', result
            print('API integration test PASSED:', result)
            break
        except OSError:
            time.sleep(0.2)
    else:
        raise RuntimeError('API server failed to start')
finally:
    server.terminate()
    server.wait(timeout=5)
