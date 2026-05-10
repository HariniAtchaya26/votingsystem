"""Biometric Voting System - Main Entry Point"""
import os
import sys

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from database.officer_dao import OfficerDAO
from database.booth_dao import BoothDAO
from security.encryption import CryptoService
from device.r307_sensor import R307Sensor
from biometrics.face_capture import FaceCapture
from biometrics.face_encoder import FaceEncoder
from biometrics.fingerprint_capture import FingerprintCapture
from biometrics.fingerprint_matcher import FingerprintMatcher
from blockchain.chain import BlockchainLedger
from gui.app import VotingApp
from gui.login_screen import LoginScreen
from gui.registration_dashboard import RegistrationDashboard
from gui.counting_dashboard import CountingDashboard
from gui.booth_login_screen import BoothLoginScreen
from gui.registration_screen import RegistrationScreen
from gui.verification_screen import VerificationScreen
from gui.authentication_screen import AuthenticationScreen
from gui.voting_screen import VotingScreen
from gui.candidates_screen import CandidatesScreen
from gui.results_screen import ResultsScreen
from gui.booth_registration_screen import BoothRegistrationScreen
from gui.voter_list_screen import VoterListScreen
from gui.blockchain_screen import BlockchainScreen
from gui.booth_stats_screen import BoothStatsScreen
from config.constants import ROLE_REGISTRATION_OFFICER, ROLE_COUNTING_OFFICER


def main():
    # Initialize services
    db = DatabaseManager()
    db.init_schema()

    # Ensure NOTA candidate exists
    existing = db.fetch_one("SELECT 1 FROM candidates WHERE is_nota = 1")
    if not existing:
        db.execute(
            "INSERT INTO candidates (name, party, is_nota) VALUES (?, ?, ?)",
            ("NOTA", "None of the Above", 1)
        )

    # Seed default officers if none exist
    officer_dao = OfficerDAO(db)
    if not officer_dao.officer_exists("admin1"):
        officer_dao.create_officer(
            "admin1", "admin123",
            "Registration Officer", ROLE_REGISTRATION_OFFICER)
    if not officer_dao.officer_exists("admin2"):
        officer_dao.create_officer(
            "admin2", "admin456",
            "Counting Officer", ROLE_COUNTING_OFFICER)

    # Seed sample polling booths on first boot
    booth_dao = BoothDAO(db)
    if booth_dao.get_booth_count() == 0:
        for bid, bname, loc in [
            ("B001", "Gandhi Nagar Community Hall", "Ward 12, Gandhi Nagar"),
            ("B002", "Nehru Primary School",        "Ward 7, RS Puram"),
            ("B003", "Patel Municipal Center",      "Ward 19, Saibaba Colony"),
            ("B004", "Ambedkar Recreation Hall",    "Ward 23, Singanallur"),
            ("B005", "Bharathi College Campus",     "Ward 3, Peelamedu"),
        ]:
            booth_dao.create_booth(bid, bname, loc)

    # Initialise the blockchain ledger (creates genesis block if missing)
    BlockchainLedger(db).ensure_genesis()

    crypto = CryptoService()

    # R307 fingerprint sensor (auto-detects USB COM port)
    r307 = R307Sensor()
    r307.connect()

    face_capture = FaceCapture()
    face_encoder = FaceEncoder()
    fp_capture = FingerprintCapture(r307_sensor=r307)
    fp_matcher = FingerprintMatcher()

    # Create app
    app = VotingApp(db, crypto, face_capture, face_encoder,
                    fp_capture, fp_matcher, r307)

    # Register screens
    app.register_screen("login", LoginScreen)
    app.register_screen("reg_dashboard", RegistrationDashboard)
    app.register_screen("count_dashboard", CountingDashboard)
    app.register_screen("booth_registration", BoothRegistrationScreen)
    app.register_screen("voter_list", VoterListScreen)
    app.register_screen("booth_login", BoothLoginScreen)
    app.register_screen("registration", RegistrationScreen)
    app.register_screen("verification", VerificationScreen)
    app.register_screen("authentication", AuthenticationScreen)
    app.register_screen("voting", VotingScreen)
    app.register_screen("candidates", CandidatesScreen)
    app.register_screen("results", ResultsScreen)
    app.register_screen("blockchain", BlockchainScreen)
    app.register_screen("booth_stats", BoothStatsScreen)

    # Start at login screen
    app.show_screen("login")

    # Handle close
    app.protocol("WM_DELETE_WINDOW", app.on_close)

    app.mainloop()


if __name__ == "__main__":
    main()
