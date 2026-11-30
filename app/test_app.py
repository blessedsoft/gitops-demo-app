import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer

from app import Handler


class AppTest(unittest.TestCase):
    def test_health_endpoint(self):
        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection(*server.server_address)
            connection.request("GET", "/healthz")
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(json.loads(response.read()), {"status": "ok", "version": "dev"})
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    unittest.main()
