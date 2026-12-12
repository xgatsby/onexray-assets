import ipaddress
import unittest


class NetworkValidationTests(unittest.TestCase):
    def test_ipv4_network(self):
        self.assertEqual(str(ipaddress.ip_network("1.1.1.0/24")), "1.1.1.0/24")

    def test_ipv6_network(self):
        self.assertEqual(str(ipaddress.ip_network("2001:db8::/32")), "2001:db8::/32")

    def test_reject_invalid_network(self):
        with self.assertRaises(ValueError):
            ipaddress.ip_network("not-a-network")


if __name__ == "__main__":
    unittest.main()
