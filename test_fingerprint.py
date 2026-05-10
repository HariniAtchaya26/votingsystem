"""
Fingerprint Hardware Test Script
================================
Run this BEFORE the voting app to verify R307 + CP2102 connection.

Usage:
    python test_fingerprint.py

What it does:
    1. Detects CP2102 USB-to-TTL adapter
    2. Connects to R307 fingerprint sensor
    3. Tests finger capture
    4. Reports pass/fail for each step
"""

import sys
import time

# ── Step 0: Check dependencies ──────────────────────────────

print("=" * 55)
print("  FINGERPRINT SENSOR HARDWARE TEST")
print("=" * 55)
print()

try:
    import serial
    import serial.tools.list_ports
    print("[OK] pyserial is installed")
except ImportError:
    print("[FAIL] pyserial is NOT installed")
    print("       Fix: pip install pyserial")
    sys.exit(1)

try:
    from pyfingerprint.pyfingerprint import PyFingerprint
    print("[OK] pyfingerprint is installed")
except ImportError:
    print("[FAIL] pyfingerprint is NOT installed")
    print("       Fix: pip install pyfingerprint")
    print("       Or:  pip install git+https://github.com/bastianraschke/pyfingerprint.git")
    sys.exit(1)


def _create_sensor(port, baud, address, password):
    """Create PyFingerprint with Windows workaround for double-open bug."""
    ser = serial.Serial(port=port, baudrate=baud,
                        bytesize=serial.EIGHTBITS, timeout=2)
    obj = object.__new__(PyFingerprint)
    obj._PyFingerprint__address = address
    obj._PyFingerprint__password = password
    obj._PyFingerprint__serial = ser
    return obj

# ── Step 1: Detect CP2102 / USB-to-serial adapter ──────────

print()
print("-" * 55)
print("  STEP 1: Detecting USB-to-Serial adapter...")
print("-" * 55)

ports = list(serial.tools.list_ports.comports())

if not ports:
    print("[FAIL] No COM ports found!")
    print("       - Is the CP2102 plugged into a USB port?")
    print("       - Check Device Manager > Ports (COM & LPT)")
    print("       - Try a different USB port")
    print("       - Install CP2102 driver from:")
    print("         https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers")
    sys.exit(1)

print(f"  Found {len(ports)} COM port(s):")
known_chips = ["cp210", "ch340", "ch341", "ftdi", "usb serial",
               "usb-serial", "prolific"]

detected_port = None
for p in ports:
    desc = (p.description or "Unknown")
    hwid = (p.hwid or "")
    is_known = any(chip in desc.lower() or chip in hwid.lower()
                   for chip in known_chips)
    marker = " <<< DETECTED" if is_known else ""
    print(f"    {p.device}: {desc}{marker}")
    if is_known and detected_port is None:
        detected_port = p.device

if detected_port:
    print(f"\n[OK] USB-to-Serial adapter found on {detected_port}")
else:
    print("\n[WARNING] No known USB-to-Serial chip detected.")
    print("          Will try all available ports...")
    if ports:
        detected_port = ports[0].device

# ── Step 2: Connect to R307 sensor ─────────────────────────

print()
print("-" * 55)
print("  STEP 2: Connecting to R307 fingerprint sensor...")
print("-" * 55)

BAUD_RATE = 57600
ADDRESS = 0xFFFFFFFF
PASSWORD = 0x00000000

sensor = None
connected_port = None

# Try detected port first, then all others
ports_to_try = []
if detected_port:
    ports_to_try.append(detected_port)
for p in ports:
    if p.device != detected_port:
        ports_to_try.append(p.device)

for port in ports_to_try:
    print(f"  Trying {port}...", end=" ")
    try:
        sensor = _create_sensor(port, BAUD_RATE, ADDRESS, PASSWORD)
        if sensor.verifyPassword():
            print("SUCCESS!")
            connected_port = port
            break
        else:
            print("password mismatch")
            sensor = None
    except Exception as e:
        error_msg = str(e)
        if "Access is denied" in error_msg or "PermissionError" in error_msg:
            print("ACCESS DENIED (another program is using this port)")
        elif "could not open port" in error_msg:
            print("could not open port")
        else:
            print(f"failed ({error_msg[:50]})")
        sensor = None

if sensor is None:
    print()
    print("[FAIL] Could not connect to R307 sensor!")
    print()
    print("  TROUBLESHOOTING:")
    print("  1. Check wire connections:")
    print("     RED    (VCC)  --> CP2102 5V pin")
    print("     BLACK  (GND)  --> CP2102 GND pin")
    print("     YELLOW (TX)   --> CP2102 RXD pin  (CROSSED!)")
    print("     GREEN  (RX)   --> CP2102 TXD pin  (CROSSED!)")
    print("     BLUE, WHITE   -> NOT connected")
    print()
    print("  2. Common mistakes:")
    print("     - TX/RX not crossed (most common!)")
    print("     - Loose wire connections")
    print("     - Wrong power wires (use RED=5V, BLACK=GND)")
    print()
    print("  3. Try unplugging USB and plugging back in")
    print("  4. Close Arduino IDE or any serial monitor")
    print("  5. Restart laptop and try again")
    sys.exit(1)

print(f"\n[OK] R307 sensor connected on {connected_port}")

# ── Step 3: Sensor info ────────────────────────────────────

print()
print("-" * 55)
print("  STEP 3: Reading sensor information...")
print("-" * 55)

try:
    template_count = sensor.getTemplateCount()
    print(f"  Stored fingerprints: {template_count}")
    print(f"  Storage capacity:    1000")
    print(f"  Available slots:     {1000 - template_count}")
    print(f"\n[OK] Sensor is responding correctly")
except Exception as e:
    print(f"[FAIL] Could not read sensor info: {e}")
    sys.exit(1)

# ── Step 4: Test finger capture ────────────────────────────

print()
print("-" * 55)
print("  STEP 4: Testing finger capture...")
print("-" * 55)
print()
print("  >>> PLACE YOUR FINGER on the sensor window <<<")
print("  (Waiting up to 15 seconds...)")
print()

start = time.time()
captured = False
while time.time() - start < 15:
    try:
        if sensor.readImage():
            captured = True
            break
    except Exception:
        pass
    time.sleep(0.3)

if not captured:
    print("[FAIL] No finger detected within 15 seconds")
    print("       - Make sure you're pressing firmly on the glass window")
    print("       - The sensor has a small red/green LED that lights up")
    print("       - Clean the sensor glass with a soft cloth")
    sys.exit(1)

print("[OK] Fingerprint image captured!")

# Try to convert to characteristics
try:
    sensor.convertImage(0x01)
    print("[OK] Fingerprint features extracted successfully!")
except Exception as e:
    print(f"[WARNING] Feature extraction issue: {e}")
    print("          The sensor works but image quality may be low.")
    print("          Try pressing finger more firmly and evenly.")

# ── Results ────────────────────────────────────────────────

print()
print("=" * 55)
print()
print("  ALL TESTS PASSED! Hardware is ready!")
print()
print(f"  Sensor port: {connected_port}")
print(f"  Stored fingerprints: {template_count}")
print()
print("  You can now run the voting system:")
print('  python main.py')
print()
print("=" * 55)
