"""
test_mock.py - Quick smoke test for all mock hardware components.
Run from the rpi/ directory: python test_mock.py
"""
import sys
import os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hardware.controller import HardwareController
from cloud.supabase_client import SupabaseClient

print("\n=== JunkVend Mock Hardware Test ===\n")

hw    = HardwareController()
cloud = SupabaseClient()

print("\n--- [1] QR Scanner ---")
qid     = hw.scan_qr_code()
citizen = cloud.get_citizen(qid)
print(f"    Citizen: {citizen['name']} | Balance: PHP {citizen['balance']:.2f}")

print("\n--- [2] IR Bottle Sensor ---")
present = hw.is_bottle_in_cradle()
print(f"    Bottle present: {present}")

print("\n--- [3] AI Classifier ---")
result   = hw.capture_and_classify()
category = result["class_name"]
conf     = result["confidence"]
print(f"    Class: {category} | Confidence: {conf*100:.1f}%")

print("\n--- [4] Load Cell Weight ---")
weight = hw.read_weight(category)
valid  = hw.validate_weight(category, weight)
print(f"    Weight: {weight}g | Valid: {valid}")

print("\n--- [5] Servo Gate ---")
hw.accept_bottle()

print("\n--- [6] Ultrasonic Bin Level ---")
fill_pct = hw.read_bin_fill_percent()
print(f"    Fill level: {fill_pct}%")

print("\n--- [7] Thermal Receipt Printer ---")
import datetime
hw.print_receipt({
    "citizen_id":      qid,
    "citizen_name":    citizen["name"],
    "bottle_category": category,
    "weight_g":        weight,
    "credited_amount": 1.00,
    "new_balance":     citizen["balance"] + 1.00,
    "reference_no":    "JV-TEST-001",
    "timestamp":       datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
})

print("\n--- [8] Cloud Transaction Record ---")
cloud.record_transaction({
    "citizen_id":      qid,
    "bottle_category": category,
    "weight_g":        weight,
    "credited_amount": 1.00,
    "new_balance":     citizen["balance"] + 1.00,
    "reference_no":    "JV-TEST-001",
})
cloud.update_balance(qid, citizen["balance"] + 1.00)

print("\n" + "="*40)
print("  ALL MOCK HARDWARE TESTS PASSED!")
print("="*40 + "\n")
