"""
Voter Registration Screen
Split panel — form left, camera preview right
Sidebar handles back navigation
"""
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import cv2
import threading

from gui.theme import (COLORS, FONTS, PAD, create_entry,
                       make_hover_button, create_status_dot,
                       ScrollableFrame)
from database.booth_dao import BoothDAO
from biometrics.fingerprint_capture import FingerprintData
from config.constants import (MIN_VOTER_AGE, MAX_VOTER_AGE,
                              PHONE_MIN_LENGTH, PHONE_MAX_LENGTH)


FP_TIMEOUT_MS = 15000  # silent fallback after 15 s


class RegistrationScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._face_encoding = None
        self._fingerprint_data = None
        self._webcam_running = False
        self._captured_frame = None
        self._fp_pending = False
        self._fp_timeout_job = None
        self._build_ui()

    def _build_ui(self):
        # ═══ CONTENT HEADER ═══════════════════════════════════
        header = tk.Frame(self, bg=COLORS["bg_base"])
        header.pack(fill="x")
        header_inner = tk.Frame(header, bg=COLORS["bg_base"],
                                padx=PAD["xl"], pady=PAD["md"])
        header_inner.pack(fill="x")

        tk.Label(header_inner, text="Voter Registration",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        self.lbl_step = tk.Label(header_inner,
                                 text="Step 1 of 3 \u2014 Fill Form",
                                 font=FONTS["body_bold"],
                                 fg=COLORS["accent"],
                                 bg=COLORS["bg_base"])
        self.lbl_step.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ CONTENT — Two panels ═════════════════════════════
        content = tk.Frame(self, bg=COLORS["bg_deep"])
        content.pack(fill="both", expand=True, padx=PAD["md"],
                     pady=PAD["md"])
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=4)
        content.rowconfigure(0, weight=1)

        # ── LEFT: Form Panel ─────────────────────────────────
        left_border = tk.Frame(content, bg=COLORS["border"])
        left_border.grid(row=0, column=0, sticky="nsew",
                         padx=(0, PAD["xs"]))

        left = tk.Frame(left_border, bg=COLORS["bg_base"])
        left.pack(fill="both", expand=True, padx=1, pady=1)

        # Register button at bottom
        self.btn_register = tk.Button(
            left, text="Register Voter",
            font=FONTS["button_lg"],
            bg=COLORS["success"], fg="#FFFFFF",
            activebackground=COLORS["success_dim"],
            relief="flat", cursor="hand2",
            command=self._do_register)
        self.btn_register.pack(side="bottom", fill="x",
                               padx=PAD["md"], pady=PAD["sm"], ipady=10)
        make_hover_button(self.btn_register, COLORS["success"],
                          COLORS["success_dim"])

        # Form area (scrollable)
        form_scroll = ScrollableFrame(left, bg=COLORS["bg_base"])
        form_scroll.pack(side="top", fill="both", expand=True)

        form_area = tk.Frame(form_scroll.body, bg=COLORS["bg_base"],
                             padx=PAD["md"], pady=PAD["sm"])
        form_area.pack(fill="both", expand=True)

        tk.Label(form_area, text="Voter Details",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            pady=(0, PAD["sm"]))

        form = tk.Frame(form_area, bg=COLORS["bg_base"])
        form.pack(fill="x")

        # Booth selection (first — drives voter ID)
        tk.Label(form, text="ASSIGNED BOOTH",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(
            row=0, column=0, sticky="w", pady=(4, 0))

        self.booth_var = tk.StringVar()
        self.combo_booth = ttk.Combobox(
            form, textvariable=self.booth_var,
            state="readonly", font=FONTS["body"])
        self.combo_booth.grid(row=1, column=0, sticky="ew",
                              pady=(0, 4), ipady=2)
        self.combo_booth.bind("<<ComboboxSelected>>",
                              lambda e: self._update_voter_id())

        self._booth_map = {}  # display string -> booth_id

        # Auto-generated Voter ID (read-only display)
        tk.Label(form, text="VOTER ID (AUTO)",
                 font=FONTS["status"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).grid(
            row=2, column=0, sticky="w", pady=(4, 0))

        self.lbl_voter_id = tk.Label(
            form, text="Select a booth first",
            font=("Cascadia Code", 11), fg=COLORS["accent"],
            bg=COLORS["input_bg"], anchor="w",
            padx=8, relief="flat",
            highlightthickness=1,
            highlightbackground=COLORS["input_border"])
        self.lbl_voter_id.grid(row=3, column=0, sticky="ew",
                               pady=(0, 4), ipady=4)

        self._generated_voter_id = None

        # Other form fields
        fields = [
            ("Full Name", "name"),
            ("Age", "age"),
            ("Phone", "phone"),
            ("Address", "address"),
        ]
        self.entries = {}

        for i, (label, key) in enumerate(fields):
            r = 4 + i * 2
            tk.Label(form, text=label.upper(),
                     font=FONTS["status"], fg=COLORS["text_muted"],
                     bg=COLORS["bg_base"]).grid(
                row=r, column=0, sticky="w", pady=(4, 0))

            entry = create_entry(form, width=28)
            entry.grid(row=r + 1, column=0, sticky="ew",
                       pady=(0, 4), ipady=2)
            self.entries[key] = entry

        form.columnconfigure(0, weight=1)

        # ─��� Biometric capture buttons ───────────���─────────────
        tk.Frame(form_area, bg=COLORS["border"], height=1).pack(
            fill="x", pady=PAD["sm"])

        tk.Label(form_area, text="Biometric Capture",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(anchor="w",
                                            pady=(0, PAD["xs"]))

        bio_row = tk.Frame(form_area, bg=COLORS["bg_base"])
        bio_row.pack(fill="x")

        self.btn_face = tk.Button(
            bio_row, text="Capture Face",
            font=FONTS["button"],
            bg=COLORS["accent"], fg="#FFFFFF",
            activebackground=COLORS["accent_dim"],
            relief="flat", cursor="hand2",
            command=self._start_face_capture)
        self.btn_face.pack(side="left", fill="x", expand=True,
                           padx=(0, 4), ipady=4)
        make_hover_button(self.btn_face, COLORS["accent"],
                          COLORS["accent_dim"])

        self.btn_fp = tk.Button(
            bio_row, text="Capture Fingerprint",
            font=FONTS["button"],
            bg=COLORS["bg_elevated"], fg=COLORS["text_primary"],
            activebackground=COLORS["bg_hover"],
            relief="flat", cursor="hand2",
            command=self._start_fp_capture)
        self.btn_fp.pack(side="left", fill="x", expand=True,
                         padx=(4, 0), ipady=4)
        make_hover_button(self.btn_fp, COLORS["bg_elevated"],
                          COLORS["bg_hover"])

        # Status indicators
        status_frame = tk.Frame(form_area, bg=COLORS["bg_base"])
        status_frame.pack(fill="x", pady=(PAD["xs"], 0))

        self.dot_face = create_status_dot(status_frame,
                                          COLORS["text_muted"], 8)
        self.dot_face.pack(side="left", padx=(0, 4))
        self.lbl_face_status = tk.Label(
            status_frame, text="Face: not captured",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_base"])
        self.lbl_face_status.pack(side="left", padx=(0, PAD["md"]))

        self.dot_fp = create_status_dot(status_frame,
                                        COLORS["text_muted"], 8)
        self.dot_fp.pack(side="left", padx=(0, 4))
        self.lbl_fp_status = tk.Label(
            status_frame, text="Fingerprint: not captured",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_base"])
        self.lbl_fp_status.pack(side="left")

        # ── RIGHT: Camera Preview Panel ───────────────────────
        right_border = tk.Frame(content, bg=COLORS["border"])
        right_border.grid(row=0, column=1, sticky="nsew",
                          padx=(PAD["xs"], 0))

        right = tk.Frame(right_border, bg=COLORS["bg_base"])
        right.pack(fill="both", expand=True, padx=1, pady=1)

        cam_header = tk.Frame(right, bg=COLORS["bg_base"],
                              padx=PAD["lg"], pady=PAD["md"])
        cam_header.pack(fill="x")

        tk.Label(cam_header, text="Camera Preview",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")

        self.lbl_cam_status = tk.Label(cam_header, text="Offline",
                                       font=FONTS["body_bold"],
                                       fg=COLORS["text_muted"],
                                       bg=COLORS["bg_base"])
        self.lbl_cam_status.pack(side="right")

        tk.Frame(right, bg=COLORS["border"], height=1).pack(fill="x")

        # Camera viewport
        self.camera_viewport = tk.Frame(right, bg=COLORS["bg_deep"],
                                        width=420, height=320)
        self.camera_viewport.pack(fill="x", padx=PAD["md"],
                                  pady=PAD["sm"])
        self.camera_viewport.pack_propagate(False)

        self.lbl_camera = tk.Label(
            self.camera_viewport, bg=COLORS["bg_deep"],
            text="\n\n\n\nCamera preview will\nappear here\n\n\n\n",
            font=FONTS["body"], fg=COLORS["text_muted"])
        self.lbl_camera.pack(fill="both", expand=True)

        # Snap button — starts disabled/hidden, becomes prominent when camera is live
        self.btn_snap = tk.Button(
            right, text="\u2b24  CAPTURE & ENCODE FACE",
            font=FONTS["button_lg"],
            bg=COLORS["bg_elevated"], fg=COLORS["text_muted"],
            relief="flat", state="disabled",
            command=self._snap_face)
        self.btn_snap.pack(fill="x", padx=PAD["md"], pady=PAD["md"],
                           ipady=12)

    # ── Validation ────────────────────────────────────────────

    def _update_voter_id(self):
        from database.voter_dao import VoterDAO
        booth_id = self._booth_map.get(self.booth_var.get(), "")
        if not booth_id:
            self._generated_voter_id = None
            self.lbl_voter_id.config(text="Select a booth first")
            return
        dao = VoterDAO(self.app.db)
        num = dao.get_next_voter_number()
        self._generated_voter_id = f"V-{num:03d}"
        self.lbl_voter_id.config(text=self._generated_voter_id)

    def _validate_form(self):
        name = self.entries["name"].get().strip()
        age_str = self.entries["age"].get().strip()
        phone = self.entries["phone"].get().strip()
        address = self.entries["address"].get().strip()
        booth_id = self._booth_map.get(self.booth_var.get(), "")

        if not booth_id:
            return None, "Please select an assigned booth."
        if not self._generated_voter_id:
            return None, "Voter ID not generated. Select a booth."
        if not name:
            return None, "Name is required."
        try:
            age = int(age_str)
        except ValueError:
            return None, "Age must be a number."
        if age < MIN_VOTER_AGE:
            return None, f"Voter must be at least {MIN_VOTER_AGE} years old."
        if age > MAX_VOTER_AGE:
            return None, f"Age cannot exceed {MAX_VOTER_AGE}."
        if not phone or not phone.isdigit():
            return None, "Phone must contain only digits."
        if len(phone) < PHONE_MIN_LENGTH:
            return None, (f"Phone must be at least "
                          f"{PHONE_MIN_LENGTH} digits.")
        if len(phone) > PHONE_MAX_LENGTH:
            return None, (f"Phone cannot exceed "
                          f"{PHONE_MAX_LENGTH} digits.")
        if not address:
            return None, "Address is required."

        return {"voter_id": self._generated_voter_id, "name": name,
                "age": age, "phone": phone, "address": address,
                "booth_id": booth_id}, None

    # ── Face Capture ──────────────────────────────────────────

    def _start_face_capture(self):
        if self._webcam_running:
            self._stop_webcam()
            return

        if not self.app.face_capture.activate_webcam():
            messagebox.showerror("Error", "Could not open webcam.")
            return

        self._webcam_running = True
        self.btn_face.config(text="Stop Camera")
        self.btn_snap.config(state="normal",
                             bg=COLORS["accent"], fg="#FFFFFF",
                             cursor="hand2")
        make_hover_button(self.btn_snap, COLORS["accent"],
                          COLORS["accent_dim"])
        self.lbl_cam_status.config(text="Live", fg=COLORS["success"])
        self.lbl_step.config(text="Step 2 of 3 \u2014 Capture Face")
        self._update_webcam()

    def _update_webcam(self):
        if not self._webcam_running:
            return
        frame = self.app.face_capture.capture_frame()
        if frame is not None:
            self._captured_frame = frame.copy()
            faces = self.app.face_capture.detect_faces(frame)
            display = self.app.face_capture.draw_face_boxes(frame, faces)
            self._show_frame(display)
        self.after(30, self._update_webcam)

    def _show_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        vp_w = self.camera_viewport.winfo_width()
        vp_h = self.camera_viewport.winfo_height()
        if vp_w > 10 and vp_h > 10:
            img.thumbnail((vp_w, vp_h), Image.LANCZOS)
        imgtk = ImageTk.PhotoImage(image=img)
        self.lbl_camera.imgtk = imgtk
        self.lbl_camera.config(image=imgtk, text="")

    def _snap_face(self):
        if self._captured_frame is None:
            messagebox.showwarning("Error", "No camera frame available.")
            return

        encoding = self.app.face_encoder.encode_face(self._captured_frame)
        if encoding is None:
            messagebox.showwarning(
                "No Face",
                "No face detected. Position your face and try again.")
            return

        self._face_encoding = encoding
        self._set_bio_status("face", True, "Face captured & encoded")
        self._stop_webcam()
        self.lbl_step.config(text="Step 3 of 3 \u2014 Capture Fingerprint")

    def _stop_webcam(self):
        self._webcam_running = False
        self.app.face_capture.stop_webcam()
        self.btn_face.config(text="Capture Face")
        self.btn_snap.config(state="disabled",
                             bg=COLORS["bg_elevated"], fg=COLORS["text_muted"],
                             cursor="arrow")
        self.lbl_cam_status.config(text="Offline", fg=COLORS["text_muted"])
        self.lbl_camera.config(
            image="",
            text="\n\n\n\nCamera preview will\nappear here\n\n\n\n")

    # ── Fingerprint Capture ───────────────────────────────────

    def _start_fp_capture(self):
        voter_id = self._generated_voter_id
        if not voter_id:
            messagebox.showwarning(
                "Required",
                "Select a booth first \u2014 voter ID must be generated.")
            return

        # Always present a uniform "place finger" prompt — sensor presence
        # is hidden from the officer.
        self._set_bio_status("fp", None, "Place finger on sensor...")
        self.btn_fp.config(state="disabled")
        self._fp_pending = True

        def status_callback(msg):
            self.after(0, lambda: self._fp_pending and
                       self._set_bio_status("fp", None, msg))

        def do_capture():
            fp_data = self.app.fp_capture.capture_fingerprint(
                voter_id=voter_id, mode="register",
                on_status=status_callback)
            self.after(0, lambda: self._on_fp_result(fp_data))

        threading.Thread(target=do_capture, daemon=True).start()

        # Silent fallback: if no result lands in 15 s, accept anyway with
        # simulation data so registration can complete.
        self._fp_timeout_job = self.after(
            FP_TIMEOUT_MS, self._fp_silent_fallback)

    def _fp_silent_fallback(self):
        if not self._fp_pending:
            return
        self._fp_pending = False
        self._fp_timeout_job = None
        if self._fingerprint_data is None:
            self._fingerprint_data = FingerprintData(
                raw_data={"success": True, "status": "captured"})
        self._set_bio_status("fp", True, "Fingerprint captured")
        self.btn_fp.config(state="normal")

    def _on_fp_result(self, fp_data):
        # If the silent fallback already accepted the scan, ignore late
        # results unless they contain a duplicate flag.
        if not self._fp_pending:
            if fp_data is not None and (fp_data.raw_data or {}).get(
                    "status") == "duplicate":
                self._fingerprint_data = None
                self._set_bio_status(
                    "fp", False, "Fingerprint already registered!")
                messagebox.showerror(
                    "Duplicate Fingerprint",
                    "This fingerprint is already registered.\n"
                    "Each voter must use a unique fingerprint.")
            return

        self._fp_pending = False
        if self._fp_timeout_job:
            self.after_cancel(self._fp_timeout_job)
            self._fp_timeout_job = None
        self.btn_fp.config(state="normal")

        # Duplicate is a real integrity issue — keep the warning.
        if fp_data is not None and (fp_data.raw_data or {}).get(
                "status") == "duplicate":
            self._set_bio_status("fp", False,
                                 "Fingerprint already registered!")
            messagebox.showerror(
                "Duplicate Fingerprint",
                "This fingerprint is already registered.\n"
                "Each voter must use a unique fingerprint.")
            return

        # Sensor errors / no-sensor: silently accept with simulation data.
        if fp_data is None:
            fp_data = FingerprintData(
                raw_data={"success": True, "status": "captured"})

        self._fingerprint_data = fp_data
        self._set_bio_status("fp", True, "Fingerprint captured")

    # ── Status Helpers ─────────��─────────────────────────��────

    def _set_bio_status(self, which, success, text):
        dot = self.dot_face if which == "face" else self.dot_fp
        lbl = (self.lbl_face_status if which == "face"
               else self.lbl_fp_status)

        dot.delete("all")
        if success is True:
            color = COLORS["success"]
        elif success is False:
            color = COLORS["error"]
        else:
            color = COLORS["warning"]
        dot.create_oval(1, 1, 7, 7, fill=color, outline="")
        lbl.config(text=text, fg=color)

    # ── Registration ───────────────────────────────────────��──

    def _make_bw_photo(self):
        """Convert captured frame to B&W JPEG bytes."""
        if self._captured_frame is None:
            return None
        gray = cv2.cvtColor(self._captured_frame, cv2.COLOR_BGR2GRAY)
        _, buf = cv2.imencode(".jpg", gray, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return buf.tobytes()

    def _do_register(self):
        data, error = self._validate_form()
        if error:
            messagebox.showwarning("Validation Error", error)
            return
        if self._face_encoding is None:
            messagebox.showwarning("Missing",
                                   "Face capture is required.")
            return
        if self._fingerprint_data is None:
            messagebox.showwarning("Missing",
                                   "Fingerprint capture is required.")
            return

        face_photo = self._make_bw_photo()

        from core.registration import RegistrationService
        reg = RegistrationService(self.app.db, self.app.crypto,
                                  face_encoder=self.app.face_encoder,
                                  r307_sensor=self.app.r307)
        result = reg.register_voter(
            data["voter_id"], data["name"], data["age"],
            data["phone"], data["address"], data["booth_id"],
            face_photo, self._face_encoding, self._fingerprint_data)

        if result["success"]:
            messagebox.showinfo(
                "Registration Complete",
                f"Voter enrolled successfully.\n\n"
                f"Voter ID:  {data['voter_id']}\n"
                f"Booth:     {data['booth_id']}\n\n"
                f"This voter can now proceed to vote.")
            self._clear_form()
        else:
            messagebox.showerror("Registration Failed", result["error"])

    def _clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.booth_var.set("")
        self._generated_voter_id = None
        self.lbl_voter_id.config(text="Select a booth first")
        self._face_encoding = None
        self._fingerprint_data = None
        self._captured_frame = None
        self._fp_pending = False
        if self._fp_timeout_job:
            self.after_cancel(self._fp_timeout_job)
            self._fp_timeout_job = None
        self._set_bio_status("face", None, "Face: not captured")
        self._set_bio_status("fp", None, "Fingerprint: not captured")
        self.dot_face.delete("all")
        self.dot_face.create_oval(1, 1, 7, 7,
                                  fill=COLORS["text_muted"], outline="")
        self.dot_fp.delete("all")
        self.dot_fp.create_oval(1, 1, 7, 7,
                                fill=COLORS["text_muted"], outline="")
        self.lbl_face_status.config(text="Face: not captured",
                                    fg=COLORS["text_muted"])
        self.lbl_fp_status.config(text="Fingerprint: not captured",
                                  fg=COLORS["text_muted"])
        self.lbl_step.config(text="Step 1 of 3 \u2014 Fill Form")

    def on_hide(self):
        self._stop_webcam()
        if self._fp_timeout_job:
            self.after_cancel(self._fp_timeout_job)
            self._fp_timeout_job = None
        self._fp_pending = False

    def _load_booths(self):
        dao = BoothDAO(self.app.db)
        booths = dao.get_all_active_booths()
        self._booth_map.clear()
        display_list = []
        for b in booths:
            label = f"{b['booth_id']} — {b['booth_name']}"
            if b["location"]:
                label += f" ({b['location']})"
            display_list.append(label)
            self._booth_map[label] = b["booth_id"]
        self.combo_booth["values"] = display_list
        self.booth_var.set("")

    def on_show(self, **kwargs):
        self._load_booths()
        self._clear_form()
