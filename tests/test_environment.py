"""
Test suite to verify the Python environment is correctly configured.
This ensures all required dependencies are installed and importable.
"""

import pytest


def test_core_dependencies_import():
    """Verify all core dependencies can be imported."""
    import pandas
    import maxminddb
    import google.protobuf
    import yaml
    import netaddr
    import requests
    
    assert pandas.__version__ == "3.1.2"
    assert maxminddb.__version__ == "2.6.2"
    assert google.protobuf.__version__ == "5.29.4"
    assert yaml.__version__ == "6.0.4"
    assert netaddr.__version__ == "1.3.0"
    assert requests.__version__ == "2.32.3"


def test_pytest_working():
    """Verify pytest itself is working correctly."""
    assert pytest.__version__ == "8.3.4"


def test_ipaddress_builtin():
    """Verify the built-in ipaddress module is available."""
    import ipaddress
    
    # Test basic functionality
    ip = ipaddress.ip_address("1.1.1.1")
    assert ip.version == 4
    
    network = ipaddress.ip_network("1.0.0.0/24")
    assert network.num_addresses == 256


def test_netaddr_functionality():
    """Verify netaddr library works correctly."""
    from netaddr import IPAddress, IPNetwork
    
    ip = IPAddress("192.168.1.1")
    assert ip.version == 4
    
    network = IPNetwork("10.0.0.0/8")
    assert network.size == 16777216


def test_pandas_basic():
    """Verify pandas can create and manipulate DataFrames."""
    import pandas as pd
    
    df = pd.DataFrame({
        'country_code': ['JP', 'US', 'JP'],
        'ip_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0']
    })
    
    jp_only = df[df['country_code'] == 'JP']
    assert len(jp_only) == 2


def test_yaml_parsing():
    """Verify PyYAML can parse configuration."""
    import yaml
    
    config = """
    version: "1.0"
    test:
      enabled: true
      count: 42
    """
    
    data = yaml.safe_load(config)
    assert data['version'] == "1.0"
    assert data['test']['enabled'] is True
    assert data['test']['count'] == 42
