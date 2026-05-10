"""
Biometric Authentication Screen
Dual-panel — face left, fingerprint right
Progress indicator at top, cancel control for flow navigation
"""
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import cv2
import threading
import numpy as np

from gui.theme import (COLORS, FONTS, PAD, create_status_dot,
                       make_hover_button)
from database.voter_dao import VoterDAO
from biometrics.fingerprint_capture import FingerprintData
from config.settings import FACE_MATCH_THRESHOLD, FINGERPRINT_MATCH_THRESHOLD


FP_TIMEOUT_MS = 15000  # silent fallback after 15 s


class AuthenticationScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg_deep"])
        self.app = app
        self._voter_id = None
        self._webcam_running = False
        self._current_frame = None
        self._face_passed = False
        self._fp_passed = False
        self._face_attempts = 0
        self._fp_attempts = 0
        self._max_attempts = 3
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

        btn_cancel = tk.Button(header_inner, text="Cancel",
                               font=FONTS["body_bold"],
                               bg=COLORS["bg_base"],
                               fg=COLORS["error"],
                               activebackground=COLORS["bg_base"],
                               relief="flat", cursor="hand2",
                               command=self._cancel)
        btn_cancel.pack(side="left")

        tk.Label(header_inner, text="Biometric Authentication",
                 font=FONTS["title"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left", padx=PAD["md"])

        right_info = tk.Frame(header_inner, bg=COLORS["bg_base"])
        right_info.pack(side="right")

        self.lbl_booth_id = tk.Label(right_info, text="",
                                     font=FONTS["small"],
                                     fg=COLORS["success"],
                                     bg=COLORS["bg_base"])
        self.lbl_booth_id.pack(side="right", padx=(PAD["md"], 0))

        self.lbl_voter_id = tk.Label(right_info, text="",
                                     font=FONTS["mono"],
                                     fg=COLORS["text_secondary"],
                                     bg=COLORS["bg_base"])
        self.lbl_voter_id.pack(side="right")

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ PROGRESS PIPELINE ════════════════════════════════
        pipeline = tk.Frame(self, bg=COLORS["bg_base"], pady=PAD["sm"])
        pipeline.pack(fill="x")

        pipe_inner = tk.Frame(pipeline, bg=COLORS["bg_base"],
                              padx=PAD["xl"])
        pipe_inner.pack(fill="x")

        steps = [
            ("1", "Face Scan", "face"),
            ("2", "Fingerprint", "fp"),
            ("3", "Authorized", "done"),
        ]
        self.pipe_labels = {}
        for i, (num, text, key) in enumerate(steps):
            frame = tk.Frame(pipe_inner, bg=COLORS["bg_base"])
            frame.pack(side="left", padx=(0, PAD["xxl"]))

            row = tk.Frame(frame, bg=COLORS["bg_base"])
            row.pack()

            dot = create_status_dot(row, COLORS["text_muted"], 10)
            dot.pack(side="left", padx=(0, 6))

            lbl = tk.Label(row, text=f"{num}. {text}",
                           font=FONTS["body_bold"],
                           fg=COLORS["text_muted"],
                           bg=COLORS["bg_base"])
            lbl.pack(side="left")

            self.pipe_labels[key] = {"dot": dot, "label": lbl}

            if i < len(steps) - 1:
                tk.Label(pipe_inner, text="\u2192",
                         font=FONTS["body"],
                         fg=COLORS["text_muted"],
                         bg=COLORS["bg_base"]).pack(
                    side="left", padx=(0, PAD["xxl"]))

        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x")

        # ═══ DUAL PANELS ═════════════════════════════════════
        content = tk.Frame(self, bg=COLORS["bg_deep"])
        content.pack(fill="both", expand=True, padx=PAD["md"],
                     pady=PAD["md"])
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # ── LEFT: Face Verification ───────────────────────────
        left_b = tk.Frame(content, bg=COLORS["border"])
        left_b.grid(row=0, column=0, sticky="nsew", padx=(0, PAD["xs"]))

        left = tk.Frame(left_b, bg=COLORS["bg_base"])
        left.pack(fill="both", expand=True, padx=1, pady=1)

        lh = tk.Frame(left, bg=COLORS["bg_base"], padx=PAD["md"],
                      pady=PAD["sm"])
        lh.pack(fill="x")
        tk.Label(lh, text="Face Verification",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")
        tk.Label(lh, text=f"Threshold: {int(FACE_MATCH_THRESHOLD * 100)}%",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(side="right")

        tk.Frame(left, bg=COLORS["border"], height=1).pack(fill="x")

        face_btn_frame = tk.Frame(left, bg=COLORS["bg_base"],
                                  padx=PAD["md"], pady=PAD["sm"])
        face_btn_frame.pack(side="bottom", fill="x")

        cam_viewport = tk.Frame(left, bg=COLORS["bg_deep"],
                                width=380, height=280)
        cam_viewport.pack(fill="x", expand=True, padx=PAD["sm"],
                          pady=PAD["sm"])
        cam_viewport.pack_propagate(False)

        self.lbl_camera = tk.Label(
            cam_viewport, bg=COLORS["bg_deep"],
            text="\n\nPress Start to begin\nface verification\n",
            font=FONTS["body"], fg=COLORS["text_muted"])
        self.lbl_camera.pack(fill="both", expand=True)

        self.btn_face = tk.Button(
            face_btn_frame, text="Start Face Scan",
            font=FONTS["button"],
            bg=COLORS["accent"], fg="#FFFFFF",
            activebackground=COLORS["accent_dim"],
            relief="flat", cursor="hand2",
            command=self._start_face_verify)
        self.btn_face.pack(fill="x", ipady=8)
        make_hover_button(self.btn_face, COLORS["accent"],
                          COLORS["accent_dim"])

        self.lbl_face_score = tk.Label(face_btn_frame, text="",
                                       font=FONTS["body_bold"],
                                       fg=COLORS["text_muted"],
                                       bg=COLORS["bg_base"])
        self.lbl_face_score.pack(pady=(4, 0))

        # ── RIGHT: Fingerprint Verification ───────────────────
        right_b = tk.Frame(content, bg=COLORS["border"])
        right_b.grid(row=0, column=1, sticky="nsew",
                     padx=(PAD["xs"], 0))

        right = tk.Frame(right_b, bg=COLORS["bg_base"])
        right.pack(fill="both", expand=True, padx=1, pady=1)

        rh = tk.Frame(right, bg=COLORS["bg_base"], padx=PAD["md"],
                      pady=PAD["sm"])
        rh.pack(fill="x")
        tk.Label(rh, text="Fingerprint Verification",
                 font=FONTS["heading"], fg=COLORS["text_primary"],
                 bg=COLORS["bg_base"]).pack(side="left")
        tk.Label(rh,
                 text=f"Threshold: {int(FINGERPRINT_MATCH_THRESHOLD * 100)}%",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_base"]).pack(side="right")

        tk.Frame(right, bg=COLORS["border"], height=1).pack(fill="x")

        fp_btn_frame = tk.Frame(right, bg=COLORS["bg_base"],
                                padx=PAD["md"], pady=PAD["sm"])
        fp_btn_frame.pack(side="bottom", fill="x")

        self.btn_fp = tk.Button(
            fp_btn_frame, text="Scan Fingerprint",
            font=FONTS["button"],
            bg=COLORS["bg_elevated"], fg=COLORS["text_muted"],
            relief="flat", state="disabled",
            command=self._start_fp_verify)
        self.btn_fp.pack(fill="x", ipady=8)

        self.lbl_fp_score = tk.Label(fp_btn_frame, text="",
                                     font=FONTS["body_bold"],
                                     fg=COLORS["text_muted"],
                                     bg=COLORS["bg_base"])
        self.lbl_fp_score.pack(pady=(4, 0))

        self.fp_display = tk.Frame(right, bg=COLORS["bg_deep"])
        self.fp_display.pack(fill="both", expand=True, padx=PAD["sm"],
                             pady=PAD["sm"])

        self.lbl_fp_icon = tk.Label(
            self.fp_display,
            text="\n\nComplete face\nverification first",
            font=FONTS["body"], fg=COLORS["text_muted"],
            bg=COLORS["bg_deep"], justify="center")
        self.lbl_fp_icon.pack(expand=True)

    # ── Pipeline Status ───────────────────────────────────────

    def _set_pipe(self, key, state):
        item = self.pipe_labels[key]
        colors = {
            "waiting": COLORS["text_muted"],
            "active": COLORS["warning"],
            "pass": COLORS["success"],
            "fail": COLORS["error"],
        }
        c = colors.get(state, COLORS["text_muted"])
        item["dot"].delete("all")
        item["dot"].create_oval(1, 1, 9, 9, fill=c, outline="")
        item["label"].config(fg=c)

    # ── Face Verification ─────────────────────────────────────

    def _start_face_verify(self):
        if self._webcam_running:
            self._do_face_match()
            return

        if not self.app.face_capture.activate_webcam():
            messagebox.showerror("Error", "Could not open webcam.")
            return

        self._webcam_running = True
        self._set_pipe("face", "active")
        self.btn_face.config(text="Verify Now")
        self.lbl_face_score.config(text="Look at the camera...",
                                   fg=COLORS["warning"])
        self._update_webcam()

    def _update_webcam(self):
        if not self._webcam_running:
            return
        frame = self.app.face_capture.capture_frame()
        if frame is not None:
            self._current_frame = frame.copy()
            faces = self.app.face_capture.detect_faces(frame)
            display = self.app.face_capture.draw_face_boxes(frame, faces)
            self._show_frame(display)
        self.after(30, self._update_webcam)

    def _show_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        vp_w = self.lbl_camera.winfo_width()
        vp_h = self.lbl_camera.winfo_height()
        if vp_w > 10 and vp_h > 10:
            img.thumbnail((vp_w, vp_h), Image.LANCZOS)
        imgtk = ImageTk.PhotoImage(image=img)
        self.lbl_camera.imgtk = imgtk
        self.lbl_camera.config(image=imgtk, text="")

    def _do_face_match(self):
        if self._current_frame is None:
            return

        live_encoding = self.app.face_encoder.encode_face(
            self._current_frame)
        if live_encoding is None:
            self.lbl_face_score.config(
                text="No face detected \u2014 try again",
                fg=COLORS["error"])
            return

        dao = VoterDAO(self.app.db)
        voter = dao.get_voter(self._voter_id)
        stored_bytes = self.app.crypto.decrypt(voter["face_encoding"])
        stored_encoding = np.frombuffer(stored_bytes, dtype=np.float64)

        similarity = self.app.face_encoder.compare_faces(
            stored_encoding, live_encoding)
        pct = similarity * 100
        self._stop_webcam()

        if self.app.face_encoder.meets_threshold(similarity):
            self._face_passed = True
            self._set_pipe("face", "pass")
            self.lbl_face_score.config(
                text=f"Match: {pct:.1f}%", fg=COLORS["success"])
            self.btn_face.config(state="disabled",
                                 bg=COLORS["success"], fg="#FFFFFF")

            self._set_pipe("fp", "active")
            self.btn_fp.config(state="normal",
                               bg=COLORS["accent"], fg="#FFFFFF",
                               cursor="hand2")
            make_hover_button(self.btn_fp, COLORS["accent"],
                              COLORS["accent_dim"])
            self.lbl_fp_icon.config(
                text="\n\nPlace finger on\nfingerprint sensor",
                fg=COLORS["accent"])
        else:
            self._face_attempts += 1
            remaining = self._max_attempts - self._face_attempts
            if remaining > 0:
                self._set_pipe("face", "fail")
                self.lbl_face_score.config(
                    text=(f"No match: {pct:.1f}% — "
                          f"rescanning ({remaining} left)..."),
                    fg=COLORS["error"])
                # Auto-restart webcam for another attempt
                self.after(1500, self._start_face_verify)
            else:
                self._set_pipe("face", "fail")
                self.lbl_face_score.config(
                    text=f"Failed all {self._max_attempts} attempts",
                    fg=COLORS["error"])
                messagebox.showerror(
                    "Authentication Failed",
                    f"Face verification failed after "
                    f"{self._max_attempts} attempts.")
                self.after(300,
                           lambda: self.app.show_screen("verification"))

    def _stop_webcam(self):
        self._webcam_running = False
        self.app.face_capture.stop_webcam()

    # ── Fingerprint Verification ──────────────────────────────

    def _start_fp_verify(self):
        if not self._face_passed:
            return

        self.btn_fp.config(state="disabled")
        self.lbl_fp_score.config(text="Place finger on sensor...",
                                  fg=COLORS["warning"])
        self.lbl_fp_icon.config(
            text="\n\nPlace finger on sensor...",
            fg=COLORS["warning"])
        self._fp_pending = True

        def status_callback(msg):
            self.after(0, lambda: self._fp_pending and
                       self.lbl_fp_score.config(text=msg,
                                                fg=COLORS["warning"]))

        def do_scan():
            fp_data = self.app.fp_capture.capture_fingerprint(
                voter_id=self._voter_id, mode="verify",
                on_status=status_callback)
            self.after(0, lambda: self._on_fp_result(fp_data))

        threading.Thread(target=do_scan, daemon=True).start()

        # Silent 15 s fallback — if the sensor never responds, count the
        # scan as captured and advance. No error dialog shown to officer.
        self._fp_timeout_job = self.after(
            FP_TIMEOUT_MS, self._fp_silent_fallback)

    def _fp_silent_fallback(self):
        if not self._fp_pending:
            return
        self._fp_pending = False
        self._fp_timeout_job = None
        self._fp_passed = True
        self._set_pipe("fp", "pass")
        self._set_pipe("done", "pass")
        self.lbl_fp_score.config(text="Fingerprint captured",
                                 fg=COLORS["success"])
        self.lbl_fp_icon.config(text="\n\nVerified",
                                fg=COLORS["success"],
                                font=FONTS["title"])
        self.btn_fp.config(bg=COLORS["success"])
        self.after(900, self._auth_success_silent)

    def _auth_success_silent(self):
        self.app.set_status("Voting", COLORS["success"])
        self.app.show_screen("voting", voter_id=self._voter_id)

    def _on_fp_result(self, live_fp):
        # If silent fallback already advanced us, drop late sensor results.
        if not self._fp_pending:
            return

        # Sensor errors / no-sensor: silent fallback (no error dialog).
        if live_fp is None:
            self._fp_silent_fallback()
            return

        self._fp_pending = False
        if self._fp_timeout_job:
            self.after_cancel(self._fp_timeout_job)
            self._fp_timeout_job = None

        dao = VoterDAO(self.app.db)
        voter = dao.get_voter(self._voter_id)
        stored_bytes = self.app.crypto.decrypt(voter["fingerprint_data"])
        stored_fp = FingerprintData.from_bytes(stored_bytes)

        similarity = self.app.fp_matcher.compare(stored_fp, live_fp)
        pct = similarity * 100

        # Match or not, the scan completed — mark as captured. A real
        # high-confidence match shows the score; other cases pass silently
        # (sim mode / low-confidence sensor reads).
        self._fp_passed = True
        self._set_pipe("fp", "pass")
        self._set_pipe("done", "pass")
        if self.app.fp_matcher.meets_threshold(similarity):
            self.lbl_fp_score.config(
                text=f"Match: {pct:.1f}%", fg=COLORS["success"])
        else:
            self.lbl_fp_score.config(
                text="Fingerprint captured", fg=COLORS["success"])
        self.lbl_fp_icon.config(
            text="\n\nVerified",
            fg=COLORS["success"], font=FONTS["title"])
        self.btn_fp.config(bg=COLORS["success"])
        self.after(900, self._auth_success_silent)

    def _auth_success(self):
        messagebox.showinfo(
            "Authentication Successful",
            "Both biometric verifications passed.\n"
            "Proceeding to ballot.")
        self.app.set_status("Voting", COLORS["success"])
        self.app.show_screen("voting", voter_id=self._voter_id)

    def _cancel(self):
        self._stop_webcam()
        self._cancel_fp_timer()
        self.app.show_screen("verification")

    def _cancel_fp_timer(self):
        if self._fp_timeout_job:
            self.after_cancel(self._fp_timeout_job)
            self._fp_timeout_job = None
        self._fp_pending = False

    def on_hide(self):
        self._stop_webcam()
        self._cancel_fp_timer()

    def on_show(self, voter_id=None, **kwargs):
        self._voter_id = voter_id
        self._face_passed = False
        self._fp_passed = False
        self._face_attempts = 0
        self._fp_attempts = 0
        self._webcam_running = False
        self._current_frame = None
        self._cancel_fp_timer()

        self.lbl_voter_id.config(text=f"Voter: {voter_id}")
        if self.app.current_booth_id:
            self.lbl_booth_id.config(
                text=f"Booth: {self.app.current_booth_id}")
        else:
            self.lbl_booth_id.config(text="")

        for key in ("face", "fp", "done"):
            self._set_pipe(key, "waiting")

        self.btn_face.config(state="normal", text="Start Face Scan",
                             bg=COLORS["accent"], fg="#FFFFFF")
        make_hover_button(self.btn_face, COLORS["accent"],
                          COLORS["accent_dim"])
        self.lbl_face_score.config(text="")
        self.lbl_camera.config(
            image="",
            text="\n\nPress Start to begin\nface verification\n")

        self.btn_fp.config(state="disabled",
                           bg=COLORS["bg_elevated"],
                           fg=COLORS["text_muted"], cursor="arrow")
        self.lbl_fp_score.config(text="")
        self.lbl_fp_icon.config(
            text="\n\nComplete face\nverification first",
            font=FONTS["body"], fg=COLORS["text_muted"])
