import json
import urllib.request

class OracleClient:
    def __init__(self, url):
        self.url = url
    def query(self, records, feature_names=None):
        payload = json.dumps({'records': records, 'feature_names': feature_names}).encode()
        request = urllib.request.Request(self.url, data=payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode())
