from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print("Mo trinh duyet: http://127.0.0.1:8080")
HTTPServer(("127.0.0.1", 8080), SimpleHTTPRequestHandler).serve_forever()
