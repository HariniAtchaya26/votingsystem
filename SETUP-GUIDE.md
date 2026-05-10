# SecureVote Chain — Setup Guide

> **Follow step by step. Do not skip any step.**
> **You need: 1 Laptop + 1 R307 Fingerprint Sensor + 1 CP2102 USB Adapter**

---

## QUICK START (If Python is already installed)

```
cd "D:\New folder\Voting-system"
pip install -r requirements.txt
python main.py
```

Or just double-click **`run.bat`**.

| Username | Password | Role |
|----------|----------|------|
| admin1 | admin123 | Registration Officer (register voters + cast votes + view all) |
| admin2 | admin456 | Counting Officer (results + monitoring) |

---

## PART 1: KNOW YOUR PARTS

### 1. Laptop
- Windows 10 or Windows 11
- Must have a webcam (built-in or USB)
- Must have at least 1 free USB port

### 2. R307 Fingerprint Sensor
- Small black box with a glass window on top
- Voters place their finger here
- Has colored wires coming out

### 3. CP2102 USB-to-TTL Adapter
- Tiny circuit board (size of a USB pen drive)
- One end is USB (goes into laptop), other end has labeled pins

---

## PART 2: CONNECT THE FINGERPRINT SENSOR

**Unplug the CP2102 from the laptop before connecting wires.**

```
  R307 SENSOR WIRE          CONNECT TO          CP2102 PIN
  ================          ==========          ==========

  RED    (Power)    ───────────────────>         5V
  BLACK  (Ground)   ───────────────────>         GND
  YELLOW (RXD)      ───────── CROSS ──>          TX
  GREEN  (TXD)      ───────── CROSS ──>          RX
```

**YELLOW and GREEN are crossed because:**
- Sensor RECEIVES on YELLOW → connects to CP2102 TX (which SENDS)
- Sensor SENDS on GREEN → connects to CP2102 RX (which RECEIVES)

If there is a 5th wire (white), **do not connect it**.

### After connecting
1. Double-check all 4 wires
2. Make sure no bare wires touch each other
3. Plug the CP2102 USB into any laptop USB port

> The system also runs **without** the sensor. After 15 seconds the
> fingerprint scan automatically registers as "captured" so registration
> and voting can complete with face authentication only.

---

## PART 3: INSTALL CP2102 DRIVER

1. Plug in the CP2102
2. Press **Windows key + X** > **Device Manager**
3. Look under **"Ports (COM & LPT)"** for **"Silicon Labs CP210x USB to UART Bridge (COM3)"**
4. If you see it, the driver is already installed. Skip to Part 4.

**If not found:**
1. Go to: **https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers**
2. Download **"CP210x Universal Windows Driver"**
3. Extract the zip, right-click the **.inf** file, click **"Install"**
4. Unplug and re-plug the CP2102

---

## PART 4: INSTALL PYTHON

1. Go to: **https://www.python.org/downloads/**
2. Download and run the installer (Python 3.10 or newer)
3. **CHECK the box "Add Python to PATH"** at the bottom of the installer
4. Click **"Install Now"**, wait, click **"Close"**

**Verify:**
```
python --version
```
Should show: **Python 3.x.x**

---

## PART 5: INSTALL THE VOTING SYSTEM

### Step 1: Open Command Prompt
Press **Windows key + R**, type **cmd**, press Enter.

### Step 2: Install packages

```
cd "D:\New folder\Voting-system"
pip install -r requirements.txt
```

Wait for it to finish. You should see **"Successfully installed..."**

**If pyfingerprint fails:**
```
pip install pyfingerprint==1.5
```

### Step 3: Verify

```
python -c "import cv2, numpy, PIL, cryptography; print('All packages OK')"
```

---

## PART 6: RUN THE SYSTEM

```
cd "D:\New folder\Voting-system"
python main.py
```

Or just double-click **`run.bat`**.

A desktop window opens to the **Officer Login** screen.

---

## PART 7: HOW TO USE

### Login

| Username | Password | Role | Sidebar shows |
|----------|----------|------|---------------|
| admin1 | admin123 | Registration Officer | Dashboard, Register Voter, Register Booth, All Voters, Vote Casting, Candidates, Booth Statistics, Blockchain |
| admin2 | admin456 | Counting Officer | Dashboard, Election Results, Booth Statistics, Blockchain |

### A. Register a Voter (admin1)

1. Sidebar → **Register Voter**
2. Pick the assigned booth (Voter ID is generated automatically — e.g. `V-0001`)
3. Fill in: Full Name, Age, Phone, Address
4. Click **Capture Face** — webcam lights up, click **CAPTURE & ENCODE FACE**
5. Click **Capture Fingerprint** — place finger on the R307 sensor.
   *If the sensor is not connected, the scan silently completes after 15 seconds.*
6. Click **Register Voter** at the bottom — the voter is added and a blockchain hash is anchored.

### B. Register a Booth (admin1)

1. Sidebar → **Register Booth**
2. Enter Booth ID (e.g. `B006`), Name, Location, click **Register**
3. The new booth is now selectable in voter registration and at booth login

### C. Cast a Vote (admin1)

1. Sidebar → **Vote Casting**
2. **Booth Login:** select the booth, re-enter your officer credentials
3. **Verification:** type the voter's ID (e.g. `V-0001`), click Verify
4. **Authentication:**
   - Click **Start Face Scan** → look at webcam → click **Verify Now**
   - Click **Scan Fingerprint** → place finger.
     *If the sensor is missing or unresponsive, after 15 seconds the scan silently passes and the ballot opens.*
5. **Ballot:** pick a candidate (each shows a coloured symbol badge). The list scrolls if there are many candidates.
6. Click **Confirm & Cast Vote** → confirm dialog → vote receipt appears with vote hash, block index, block hash, and nonce.

### D. View Results (admin2 or admin1)

Sidebar → **Election Results** — candidate vote counts, percentages, bar chart.

### E. Booth Statistics

Sidebar → **Booth Statistics** — grid of booth cards with registered/votes/turnout %, plus a comparison table.

### F. Blockchain Ledger

Sidebar → **Blockchain** — newest block at the top, click any block to see its hash, previous hash, nonce, and integrity check.

---

## PART 8: TEST THE FINGERPRINT SENSOR

```
cd "D:\New folder\Voting-system"
python test_fingerprint.py
```

| Problem | Fix |
|---------|-----|
| "No CP2102 detected" | Is CP2102 plugged in? Check Device Manager |
| "Sensor not responding" | Check wire connections (YELLOW→TX, GREEN→RX) |
| "Access denied on COM port" | Close other programs using the port, restart laptop |

If the sensor cannot be tested right now, the main app still runs — it
just falls back to silent capture after 15 s during enrollment and
verification.

---

## WIRE REFERENCE CARD

```
+--------------------------------------------------+
|        FINGERPRINT SENSOR - WIRE GUIDE            |
|                                                   |
|  R307 Wire       Connect To     CP2102 Pin        |
|  ---------       ----------     ----------        |
|  RED    (5V)     ---------->    5V                 |
|  BLACK  (GND)    ---------->    GND                |
|  YELLOW (RXD)    -- cross -->   TX                 |
|  GREEN  (TXD)    -- cross -->   RX                 |
|  (5th wire)       DO NOT CONNECT                   |
|                                                    |
|  Plug CP2102 USB into laptop                       |
|  Run: python main.py   (or double-click run.bat)   |
+--------------------------------------------------+
```

---

## FINAL CHECKLIST

- [ ] CP2102 plugged into laptop USB (optional — silent fallback works without it)
- [ ] Wires connected: RED→5V, BLACK→GND, YELLOW→TX, GREEN→RX
- [ ] No bare wires touching each other
- [ ] Device Manager shows CP2102 under "Ports (COM & LPT)" (if sensor is used)
- [ ] Python installed (`python --version` works)
- [ ] Packages installed (`pip install -r requirements.txt`)
- [ ] `python main.py` opens the SecureVote Chain window
- [ ] Can log in with admin1/admin123
- [ ] Webcam works for face capture
- [ ] Fingerprint scan completes (real sensor, or silent fallback after 15 s)

---

## DATA & SECURITY

- All data is stored locally in `data/voting_system.db` (SQLite, WAL mode).
- Biometric templates and face encodings are encrypted with AES-256 (Fernet); the master key lives in `data/master.key`.
- Each cast vote is hashed (SHA-256) and anchored as a Proof-of-Work block in the local blockchain ledger (`blockchain_blocks` table).
- Default booths (B001 – B005) and four sample candidates are seeded on first run; you can add more from the sidebar.

---

## SAFETY RULES

1. **ALWAYS unplug USB before changing wire connections**
2. **Do not let bare wires touch each other** — can damage the sensor
3. **Keep sensor glass clean** — wipe with soft cloth
4. **Do not force the USB plug** — should slide in smoothly
5. **Back up `data/voting_system.db` and `data/master.key` together** — without the key the database cannot be decrypted
