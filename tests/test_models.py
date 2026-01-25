import pytest
from apps.stancerhotel.common import db
from apps.stancerhotel import models

def test_db_tables():
    # Verify that tables are defined
    assert "customers" in db.tables
    assert "paiements" in db.tables
    assert "instructions" in db.tables

def test_insert_customer():
    # Test inserting a customer
    cid = db.customers.insert(name="Test User", email="test@example.com", mobile="123456789")
    db.commit()
    
    customer = db.customers(cid)
    assert customer.name == "Test User"
    assert customer.email == "test@example.com"
    
    # Cleanup
    db(db.customers.id == cid).delete()
    db.commit()

def test_paiements_relation():
    # Test relation
    cid = db.customers.insert(name="Customer 1")
    iid = db.instructions.insert(customer=cid, room="101")
    pid = db.paiements.insert(customer=cid, instruction=iid, amount=100.0)
    db.commit()
    
    payment = db.paiements(pid)
    assert payment.customer == cid
    assert payment.instruction == iid
    
    # Cleanup
    db(db.paiements.id == pid).delete()
    db(db.instructions.id == iid).delete()
    db(db.customers.id == cid).delete()
    db.commit()
