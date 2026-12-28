import unittest
from gateway import Gateway
from retry_proxy import ProxyConfig

class TestS03ProxyGateway(unittest.TestCase):
    def test_direct_requests_rate_limited(self):
        gw = Gateway(max_requests=3)
        for _ in range(3):
            self.assertEqual(gw.handle_request("198.51.100.10")["status"], 200)
        with self.assertRaises(PermissionError):
            gw.handle_request("198.51.100.10")

    def test_multi_hop_trusted_proxy_extracts_origin_ip(self):
        gw = Gateway(max_requests=2, proxy_config=ProxyConfig(trusted_proxies={"10.0.0.1"}))
        res = gw.handle_request("10.0.0.1", {"X-Forwarded-For": "198.51.100.44, 10.0.0.2"})
        self.assertEqual(res["client_ip"], "198.51.100.44")
        self.assertEqual(res["trace_id"], "req-default")
