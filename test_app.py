"""Tests for the calculator API. Run: python -m pytest test_app.py"""
import app as calc

calc.init_db()
client = calc.app.test_client()

def test_calculate():
    res = client.post("/api/calculate", json={"expression": "25*4+100/2"})
    assert res.get_json()["result"] == 150

def test_divide_by_zero_is_rejected():
    res = client.post("/api/calculate", json={"expression": "10/0"})
    assert res.status_code == 400
