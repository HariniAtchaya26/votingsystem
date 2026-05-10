"""Generate a clean PDF version of the Setup Guide."""
import os
from fpdf import FPDF

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


class SetupGuidePDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, "Biometric Voting System - Complete Setup Guide",
                      align="C")
            self.ln(4)
            self.set_draw_color(15, 118, 110)
            self.line(10, 12, 200, 12)
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def part_title(self, num, title):
        self.add_page()
        self.ln(5)
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(15, 118, 110)
        self.cell(0, 12, f"PART {num}", align="C",
                  new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(17, 24, 39)
        self.cell(0, 10, title, align="C",
                  new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.set_draw_color(15, 118, 110)
        self.line(60, self.get_y(), 150, self.get_y())
        self.ln(8)

    def heading(self, text):
        self.ln(3)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(15, 118, 110)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def subheading(self, text):
        self.ln(2)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(17, 24, 39)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bold_body(self, text):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def bullet(self, text, indent=10):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        self.set_x(x + indent)
        self.cell(5, 5.5, "-")
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def numbered(self, num, text, indent=10):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        self.set_x(x + indent)
        self.cell(8, 5.5, f"{num}.")
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def wire_table(self):
        self.ln(2)
        headers = ["R307 Wire", "Color", "Connect To", "CP2102 Pin"]
        col_w = [35, 25, 60, 35]
        # Header
        self.set_font("Helvetica", "B", 10)
        self.set_fill_color(15, 118, 110)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_w[i], 8, h, border=1, fill=True, align="C")
        self.ln()
        # Rows
        rows = [
            ["Power (5V)", "RED", "----------->", "5V"],
            ["Ground (GND)", "BLACK", "----------->", "GND"],
            ["RXD (receive)", "YELLOW", "-- CROSS -->", "TX"],
            ["TXD (send)", "GREEN", "-- CROSS -->", "RX"],
        ]
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        for ri, row in enumerate(rows):
            if ri % 2 == 0:
                self.set_fill_color(240, 245, 245)
            else:
                self.set_fill_color(255, 255, 255)
            for i, val in enumerate(row):
                self.cell(col_w[i], 7, val, border=1, fill=True, align="C")
            self.ln()
        self.ln(4)

    def warning_box(self, text):
        self.ln(2)
        self.set_fill_color(254, 242, 242)
        self.set_draw_color(239, 68, 68)
        x = self.get_x()
        y = self.get_y()
        self.rect(x, y, 190, 12, style="DF")
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(185, 28, 28)
        self.set_xy(x + 4, y + 2)
        self.multi_cell(182, 5, text)
        self.ln(4)

    def success_box(self, text):
        self.ln(2)
        self.set_fill_color(236, 253, 245)
        self.set_draw_color(16, 185, 129)
        x = self.get_x()
        y = self.get_y()
        # Calculate height needed
        lines = text.count("\n") + 1
        h = max(12, lines * 5.5 + 4)
        self.rect(x, y, 190, h, style="DF")
        self.set_font("Courier", "", 9)
        self.set_text_color(6, 95, 70)
        self.set_xy(x + 4, y + 2)
        self.multi_cell(182, 5, text)
        self.ln(4)

    def add_table(self, headers, rows, col_widths=None):
        if col_widths is None:
            col_widths = [190 / len(headers)] * len(headers)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(15, 118, 110)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True, align="C")
        self.ln()
        self.set_font("Helvetica", "", 9)
        self.set_text_color(30, 30, 30)
        for ri, row in enumerate(rows):
            if ri % 2 == 0:
                self.set_fill_color(240, 245, 250)
            else:
                self.set_fill_color(255, 255, 255)
            for i, val in enumerate(row):
                self.cell(col_widths[i], 7, str(val), border=1, fill=True)
            self.ln()
        self.ln(4)


def build_setup_guide():
    pdf = SetupGuidePDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ── COVER PAGE ──
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(0, 15, "BIOMETRIC VOTING SYSTEM", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 18)
    pdf.set_text_color(17, 24, 39)
    pdf.cell(0, 12, "Complete Setup Guide", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_draw_color(15, 118, 110)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(15)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "R307 Fingerprint Sensor + CP2102 USB Adapter + Laptop",
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.cell(0, 8, "Step-by-step instructions for complete beginners",
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(0, 8, "Read this guide step by step. Do not skip any step.",
             align="C", new_x="LMARGIN", new_y="NEXT")

    # ══════════════════════════════════════════════════════════
    #  PART 1: KNOW YOUR PARTS
    # ══════════════════════════════════════════════════════════
    pdf.part_title("1", "KNOW YOUR PARTS")

    pdf.body("You need 3 things to set up the system:")

    pdf.subheading("1. Laptop")
    pdf.bullet("Windows 10 or Windows 11")
    pdf.bullet("Must have a webcam (built-in or USB webcam)")
    pdf.bullet("Must have at least 1 free USB port")

    pdf.subheading("2. R307 Fingerprint Sensor")
    pdf.bullet("A small black box with a glass window on top")
    pdf.bullet("This is where voters place their finger")
    pdf.bullet("It has a cable coming out with colored wires")

    pdf.subheading("3. CP2102 USB-to-TTL Adapter")
    pdf.bullet("A tiny circuit board (about the size of a USB pen drive)")
    pdf.bullet("One end is a USB plug (this goes into your laptop)")
    pdf.bullet("The other end has metal pins with labels printed on the board")

    # ══════════════════════════════════════════════════════════
    #  PART 2: CONNECT THE SENSOR
    # ══════════════════════════════════════════════════════════
    pdf.part_title("2", "CONNECT THE FINGERPRINT SENSOR")

    pdf.heading("Step 1: Look at the R307 sensor wires")
    pdf.body("Your sensor cable has these wires:")
    pdf.add_table(
        ["Wire Color", "What it does"],
        [
            ["RED", "Power (5V)"],
            ["BLACK", "Ground (GND)"],
            ["YELLOW", "RXD (receives data)"],
            ["GREEN", "TXD (sends data)"],
        ],
        col_widths=[50, 140])
    pdf.body("There may be a 5th wire (white). Ignore it. Do not connect it.")

    pdf.heading("Step 2: Look at the CP2102 adapter pins")
    pdf.body("Turn the CP2102 adapter so you can read the tiny labels printed "
             "on it. You will see labels like: 5V, GND, TX, RX (and maybe "
             "3.3V, DTR). You only need 4 pins: 5V, GND, TX, RX")

    pdf.heading("Step 3: Connect the wires")
    pdf.warning_box("IMPORTANT: Unplug the CP2102 from the laptop before connecting wires.")
    pdf.body("Connect exactly like this:")
    pdf.wire_table()

    pdf.subheading("Why YELLOW and GREEN are crossed:")
    pdf.bullet("The sensor RECEIVES data on YELLOW (RXD) --> connects to CP2102 TX (which SENDS)")
    pdf.bullet("The sensor SENDS data on GREEN (TXD) --> connects to CP2102 RX (which RECEIVES)")
    pdf.ln(2)
    pdf.warning_box("WRONG: YELLOW to RX, GREEN to TX.   CORRECT: YELLOW to TX, GREEN to RX.")

    pdf.heading("Step 4: How to physically connect the wires")
    pdf.subheading("Method A: Female Jumper Wires (Best method)")
    pdf.numbered(1, "Take 4 female-to-female jumper wires")
    pdf.numbered(2, "Twist each R307 bare wire onto one end of a jumper wire")
    pdf.numbered(3, "Plug the other end of the jumper wire onto the CP2102 pin")
    pdf.numbered(4, "Wrap each connection with tape so no bare metal is exposed")

    pdf.subheading("Method B: Direct wrapping")
    pdf.numbered(1, "Carefully wrap each R307 bare wire around the correct CP2102 pin")
    pdf.numbered(2, "Use tape to hold each wire in place")
    pdf.numbered(3, "Make sure no two bare wires touch each other")

    pdf.subheading("Method C: Breadboard")
    pdf.numbered(1, "Push the CP2102 pins into a breadboard")
    pdf.numbered(2, "Push the R307 bare wires into the same rows as the matching pins")

    pdf.heading("Step 5: Plug into laptop")
    pdf.numbered(1, "Double-check all 4 wire connections one more time")
    pdf.numbered(2, "Make sure no bare wires are touching each other")
    pdf.numbered(3, "Plug the CP2102 USB end into any USB port on your laptop")

    # ══════════════════════════════════════════════════════════
    #  PART 3: CP2102 DRIVER
    # ══════════════════════════════════════════════════════════
    pdf.part_title("3", "INSTALL THE CP2102 DRIVER")

    pdf.body("Your laptop needs a small program (driver) to talk to the CP2102.")

    pdf.heading("Step 1: Check if it installed automatically")
    pdf.numbered(1, "Plug in the CP2102 to the laptop USB port")
    pdf.numbered(2, "Wait 30 seconds")
    pdf.numbered(3, "Press Windows key + X on your keyboard")
    pdf.numbered(4, 'Click "Device Manager"')
    pdf.numbered(5, 'Look for "Ports (COM & LPT)" and click the arrow next to it')
    pdf.numbered(6, 'If you see "Silicon Labs CP210x USB to UART Bridge (COM3)" '
                     "- the driver is already installed. Skip to PART 4.")

    pdf.heading("Step 2: If the driver did NOT install automatically")
    pdf.numbered(1, "Open your web browser")
    pdf.numbered(2, "Go to: https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers")
    pdf.numbered(3, 'Download "CP210x Universal Windows Driver"')
    pdf.numbered(4, "Open the downloaded zip file and extract all files to a folder")
    pdf.numbered(5, 'Find the file ending in .inf, right-click it, click "Install"')
    pdf.numbered(6, "Unplug the CP2102, plug it back in")
    pdf.numbered(7, "Open Device Manager again and check Ports (COM & LPT)")

    # ══════════════════════════════════════════════════════════
    #  PART 4: INSTALL PYTHON
    # ══════════════════════════════════════════════════════════
    pdf.part_title("4", "INSTALL PYTHON")

    pdf.heading("Step 1: Download Python")
    pdf.numbered(1, "Open your web browser")
    pdf.numbered(2, "Go to: https://www.python.org/downloads/")
    pdf.numbered(3, 'Click the big yellow button "Download Python 3.x.x"')

    pdf.heading("Step 2: Install Python")
    pdf.numbered(1, "Double-click the downloaded file")
    pdf.warning_box('VERY IMPORTANT: Check the box "Add Python to PATH" at the bottom!')
    pdf.numbered(2, 'Click "Install Now"')
    pdf.numbered(3, "Wait for it to finish, then click Close")

    pdf.heading("Step 3: Verify Python is installed")
    pdf.numbered(1, "Press Windows key + R, type cmd, press Enter")
    pdf.numbered(2, "Type: python --version")
    pdf.numbered(3, "You should see: Python 3.14.3 (or similar)")
    pdf.ln(1)
    pdf.body("If it opens the Microsoft Store instead: go to Settings > Apps > "
             "Advanced app settings > App execution aliases > Turn OFF python.exe "
             "and python3.exe, then try again.")

    # ══════════════════════════════════════════════════════════
    #  PART 5: INSTALL SOFTWARE
    # ══════════════════════════════════════════════════════════
    pdf.part_title("5", "INSTALL THE VOTING SOFTWARE")

    pdf.heading("Step 1: Open Command Prompt")
    pdf.body("Press Windows key + R, type cmd, press Enter.")

    pdf.heading("Step 2: Go to the project folder")
    pdf.body('Type this and press Enter:')
    pdf.success_box('cd "D:\\New folder\\Voting-system"')

    pdf.heading("Step 3: Install required packages")
    pdf.body("Type this and press Enter:")
    pdf.success_box("pip install numpy Pillow cryptography opencv-python pyfingerprint pyserial")
    pdf.body("Wait for everything to download. If you see 'Successfully installed...' it worked.")

    pdf.body("If pyfingerprint fails, try:")
    pdf.success_box("pip install pyfingerprint==1.5")

    pdf.heading("Step 4: Verify packages")
    pdf.body("Type this and press Enter:")
    pdf.success_box('python -c "import cv2, numpy, PIL, cryptography; print(\'All packages OK\')"')
    pdf.body('You should see: All packages OK')

    # ══════════════════════════════════════════════════════════
    #  PART 6: TEST SENSOR
    # ══════════════════════════════════════════════════════════
    pdf.part_title("6", "TEST THE FINGERPRINT SENSOR")

    pdf.body("Make sure the CP2102 is plugged in and wires are connected, "
             "then run:")
    pdf.success_box('cd "D:\\New folder\\Voting-system"\npython test_fingerprint.py')

    pdf.heading("What SUCCESS looks like:")
    pdf.success_box("[OK] CP2102 detected on COM3\n"
                    "[OK] R307 sensor connected\n"
                    "[OK] Place your finger on the sensor...\n"
                    "[OK] Fingerprint captured successfully!")

    pdf.heading("Troubleshooting:")
    pdf.add_table(
        ["Problem", "What to do"],
        [
            ["No CP2102 detected", "Is CP2102 plugged in? Check Device Manager"],
            ["Sensor not responding", "Check wires. Are YELLOW/GREEN crossed?"],
            ["Access denied on COM", "Close other programs. Restart laptop."],
        ],
        col_widths=[55, 135])

    # ══════════════════════════════════════════════════════════
    #  PART 7: RUN THE APP
    # ══════════════════════════════════════════════════════════
    pdf.part_title("7", "RUN THE VOTING SYSTEM")

    pdf.body("Open Command Prompt and run:")
    pdf.success_box('cd "D:\\New folder\\Voting-system"\npython main.py')
    pdf.body("The voting app will open on your screen.")

    # ══════════════════════════════════════════════════════════
    #  PART 8: HOW TO USE
    # ══════════════════════════════════════════════════════════
    pdf.part_title("8", "HOW TO USE THE VOTING SYSTEM")

    pdf.heading("Officer Login Accounts")
    pdf.add_table(
        ["Username", "Password", "Role"],
        [
            ["admin1", "admin123", "Registration Officer (registers voters)"],
            ["admin2", "admin456", "Counting Officer (views results)"],
        ],
        col_widths=[30, 30, 130])

    pdf.heading("A. Register a Booth (do this first, one time)")
    pdf.numbered(1, "Log in as admin1 / admin123")
    pdf.numbered(2, 'Click "Register Booth"')
    pdf.numbered(3, "Enter Booth ID (e.g., BOOTH-01), Booth Name, and Location")
    pdf.numbered(4, 'Click "Register Booth"')
    pdf.numbered(5, "Go back to dashboard")

    pdf.heading("B. Add Candidates (do this once)")
    pdf.numbered(1, 'From dashboard, click "Candidates"')
    pdf.numbered(2, "Enter candidate name and party")
    pdf.numbered(3, 'Click "Add Candidate" - repeat for all candidates')
    pdf.numbered(4, "NOTA (None of the Above) is added automatically")

    pdf.heading("C. Register a Voter")
    pdf.numbered(1, 'From dashboard, click "Register Voter"')
    pdf.numbered(2, "Select booth from dropdown (Voter ID is auto-generated)")
    pdf.numbered(3, "Fill in: Full Name, Age (18-120), Phone (10-15 digits), Address")
    pdf.numbered(4, 'Click "Capture Face" - webcam turns on')
    pdf.numbered(5, 'Click the big "CAPTURE & ENCODE FACE" button (turns teal when camera is on)')
    pdf.numbered(6, 'Click "Capture Fingerprint" - place finger on R307 sensor, lift, place again')
    pdf.numbered(7, 'Click "Register Voter" - note down the Voter ID')

    pdf.heading("D. Cast a Vote")
    pdf.numbered(1, 'Click "Start Vote Casting" - select booth, authenticate')
    pdf.numbered(2, "Enter voter's Voter ID and click Verify")
    pdf.numbered(3, "Face verification: voter looks at webcam")
    pdf.numbered(4, "Fingerprint verification: voter places finger on sensor")
    pdf.numbered(5, "If both pass, voter selects candidate and clicks Confirm & Cast Vote")
    pdf.numbered(6, "Vote receipt with SHA-256 hash is shown")

    pdf.heading("E. View Results")
    pdf.numbered(1, "Log in as admin2 / admin456")
    pdf.numbered(2, 'Click "Results" to see vote counts and percentages')

    pdf.heading("F. Delete a Voter (if registered by mistake)")
    pdf.numbered(1, 'Click "Voter List" from dashboard')
    pdf.numbered(2, "Click on the voter's row to open details")
    pdf.numbered(3, 'Click the red "Delete Voter" button and confirm')
    pdf.body("This removes the voter from the database AND erases their "
             "fingerprint from the sensor.")

    # ══════════════════════════════════════════════════════════
    #  QUICK REFERENCE + CHECKLIST
    # ══════════════════════════════════════════════════════════
    pdf.part_title("", "QUICK REFERENCE & CHECKLIST")

    pdf.heading("Wire Connection Reference")
    pdf.wire_table()

    pdf.heading("Final Checklist")
    checks = [
        "CP2102 is plugged into laptop USB",
        "RED wire connected to CP2102 5V pin",
        "BLACK wire connected to CP2102 GND pin",
        "YELLOW wire connected to CP2102 TX pin (crossed!)",
        "GREEN wire connected to CP2102 RX pin (crossed!)",
        "No bare wires are touching each other",
        'Device Manager shows CP2102 under "Ports (COM & LPT)"',
        "Python is installed (python --version works)",
        "Packages installed (numpy, Pillow, cryptography, opencv-python, pyfingerprint, pyserial)",
        "python main.py launches the app",
        "Webcam works during registration",
        "Fingerprint sensor works during registration",
    ]
    for c in checks:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 30, 30)
        x = pdf.get_x()
        pdf.set_x(x + 10)
        pdf.cell(5, 6, "[ ]")
        pdf.cell(0, 6, f"  {c}", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.heading("Safety Rules")
    pdf.numbered(1, "ALWAYS unplug USB before changing wire connections")
    pdf.numbered(2, "Do not let bare wires touch each other - can damage sensor")
    pdf.numbered(3, "Keep the sensor glass window clean - wipe with soft cloth")
    pdf.numbered(4, "Do not force the USB plug - it should slide in smoothly")

    # Save
    pdf_path = os.path.join(OUT_DIR, "Setup_Guide.pdf")
    pdf.output(pdf_path)
    print(f"PDF saved: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    build_setup_guide()
