import unittest
from gateway import Gateway

class TestS03Baseline(unittest.TestCase):
    def test_direct_client_rate_limited(self):
        gw = Gateway(max_requests=3)
        for _ in range(3):
            self.assertEqual(gw.handle_request("198.51.100.10")["status"], 200)
        with self.assertRaises(PermissionError):
            gw.handle_request("198.51.100.10")

    def test_trusted_proxy_uses_forwarded_ip(self):
        gw = Gateway(max_requests=2, trusted_proxies={"10.0.0.1"})
        self.assertEqual(gw.handle_request("10.0.0.1", {"X-Forwarded-For": "198.51.100.20"})["client_ip"], "198.51.100.20")
