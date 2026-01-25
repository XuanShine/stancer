import pytest
from apps.stancerhotel import api
import stancer

# Configure Stancer for Test Mode
stancer.Config().keys = ['ptest_1IojqUShb8El3gqO1WOAwBUS.', 'stest_x5URnCVxlaMwwHIZNhFSIwZn']
stancer.Config().mode = stancer.Config.TEST_MODE

def test_get_customer():
    # Real call to Stancer API in TEST mode
    cust = api.get_customer("Test Integration User", "integration@example.com", "+33612345678")
    
    assert cust.id is not None
    assert cust.id.startswith("cust_")

def test_create_link():
    # Real call to Stancer API in TEST mode
    cust = api.get_customer("Buyer", "buyer@example.com", "+33611111111")
    
    res = api.create_link(cust, 15.50, "Integration Test Payment", "order_int_123")
    
    assert "id" in res
    assert "url" in res
    assert res["id"].startswith("paym_")
    assert "stancer.com" in res["url"]

def test_list_payments():
    # Real call to Stancer API in TEST mode
    res = api.list_payments(limit=5)
    
    assert isinstance(res, list)
    # Even if empty, it should be a list. If not empty, check structure.
    if len(res) > 0:
        p = res[0]
        assert "id" in p
        assert p["id"].startswith("paym_")
        assert "amount" in p
        assert "status" in p
    
    cust = api.get_customer("Buyer", "buyer@example.com", "+33611111111")
    api.create_link(cust, 15.50, "Integration Test Payment", "order_int_123")
    res2 = api.list_payments(limit=5)
    assert isinstance(res, list)
    # Even if empty, it should be a list. If not empty, check structure.
    assert len(res) >= 1
    p = res[0]
    assert "id" in p
    assert p["id"].startswith("paym_")
    assert "amount" in p
    assert "status" in p
