# CHAPTER 6

# 6. SYSTEM DESIGN

System design is the stage at which the abstract requirements described in the previous chapters are transformed into a concrete technical plan that the development team can follow. The design describes the overall shape of the system, the interaction between its components, the flow of data through those components and the schema of the database that holds the persistent state. This chapter presents the system design of the proposed biometric voting system in six sections, namely the system architecture, the data flow diagram, the unified modelling language diagrams, the database schema, the blockchain ledger design and the module level breakdown.

## 6.1 System Architecture

The system architecture of the proposed biometric voting system follows a classical three layer design. At the top sits the **presentation layer**, implemented entirely in Tkinter, which contains every user facing screen from the officer login page through the vote casting screen and the election results dashboard. The presentation layer is organised as a collection of independent screen classes, each of which is a subclass of `tkinter.Frame` and each of which exposes an `on_show` method that is called by the main application whenever the screen becomes the currently visible one. A top level `VotingApp` class inherits from `tkinter.Tk` and acts as the application shell. It holds references to every other component, manages the stack of screens, builds the role specific sidebar navigation menu, and exposes helper methods such as `show_screen`, `set_status`, `reset_for_next_voter` and `logout`.

The **business logic layer** sits immediately below the presentation layer and contains the project specific rules of the voting system. The central class of this layer is `RegistrationService`, which lives in `core/registration.py` and is responsible for validating voter input, for running the duplicate face and duplicate fingerprint checks, for encrypting the biometric templates and for generating the SHA two hundred and fifty six registration hash. The business logic layer also contains the cryptographic helpers in `security/encryption.py` and `security/hashing.py`, the face encoder in `biometrics/face_encoder.py`, the fingerprint matcher in `biometrics/fingerprint_matcher.py` and the blockchain block producer that commits every cast vote to the ledger.

The **data access layer** sits at the bottom and is implemented as a small collection of Data Access Object classes, one per table. These classes live in the `database` package and include `VoterDAO`, `VoteDAO`, `OfficerDAO`, `BoothDAO` and `AuditDAO`. Each DAO provides a focused set of methods such as `create_voter`, `get_voter`, `voter_exists`, `update_voting_status` and `get_all_voters`, and each method wraps a small number of parameterised SQL statements executed through the central `DatabaseManager` class. The `DatabaseManager` itself handles the opening of the SQLite connection, the execution of every SQL statement, the committing of every transaction and the initial creation of the schema through the `init_schema` method.

A vertical **security cross cut** runs through all three layers. The cross cut includes the Fernet based encryption of biometric templates at rest, the SHA two hundred and fifty six hashing of registration records and cast votes, the hash chained audit log, the blockchain ledger of cast votes, the role separated officer login flow and the Booth Login screen that forces the officer to re authenticate before any ballot can be cast.

The **external devices** of the architecture are the laptop webcam, which is driven by the OpenCV VideoCapture interface, and the R307 optical fingerprint sensor, which is driven by the project specific `R307Sensor` class wrapped around the `pyfingerprint` library. Both devices are optional at startup. The webcam can be replaced by a pre recorded test image during development, and the R307 sensor can be left unplugged, in which case the fingerprint capture layer falls back to a deterministic simulation mode that produces reproducible minutiae from a seed derived from the voter identifier.

### Block Diagram (Text Description)

An ASCII sketch of the high level architecture is shown below.

    +---------------------------------------------------------------+
    |                       PRESENTATION LAYER                       |
    |                            (Tkinter)                           |
    |                                                                |
    |  Login  ->  Dashboard  ->  Registration  ->  Booth Login  ->   |
    |  Verification  ->  Authentication  ->  Voting  ->  Results     |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    |                    BUSINESS LOGIC LAYER                        |
    |                                                                |
    |  RegistrationService   FaceEncoder   FingerprintMatcher        |
    |  CryptoService         HashingUtils  BlockchainLedger          |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    |                     DATA ACCESS LAYER                          |
    |                                                                |
    |  VoterDAO  VoteDAO  OfficerDAO  BoothDAO  AuditDAO             |
    +---------------------------------------------------------------+
                                  |
                                  v
    +---------------------------------------------------------------+
    |                     PERSISTENCE LAYER                          |
    |                        (SQLite WAL)                            |
    |                                                                |
    |  voters   votes   candidates   booths   officers               |
    |  audit_logs   blockchain_blocks   voting_sessions              |
    +---------------------------------------------------------------+

    External devices:
        Laptop Webcam ------> OpenCV VideoCapture
        R307 Sensor   ------> pyfingerprint over USB COM

## 6.2 Data Flow Diagram

A data flow diagram shows how data moves through a system from the moment it enters until the moment it leaves. The following subsections describe the data flow diagrams of the proposed biometric voting system at three levels of detail, namely the level zero context diagram, the level one decomposition and the level two decomposition of the critical vote casting process.

### 6.2.1 Level Zero (Context Diagram)

At the highest level the biometric voting system appears as a single bubble surrounded by three external entities, namely the Registration Officer, the Voter and the Counting Officer. The Registration Officer provides voter enrolment data, booth registration data and candidate data, and receives confirmation messages in return. The Voter provides a Voter Identifier, a live face sample and a live fingerprint sample, and receives a vote receipt at the end of the ballot. The Counting Officer provides a login credential and receives the tallied election results.

### 6.2.2 Level One (Major Processes)

At the level one decomposition the single bubble is split into seven major processes, namely Officer Authentication, Voter Registration, Booth Management, Voter Verification, Dual Biometric Authentication, Vote Casting and Result Tallying. The data stores that connect these processes are the Officers table, the Voters table, the Booths table, the Candidates table, the Votes table, the Audit Log and the Blockchain Ledger. Each of the seven processes reads from and writes to a specific subset of the data stores.

Officer Authentication takes a username and a password, reads the `officers` table, writes an entry into the audit log and emits an Officer Session object that is consumed by every subsequent process. Voter Registration takes personal details and biometric samples, reads the `voters` table to check for duplicates, writes a new row into the `voters` table after encrypting the biometric templates, and appends a registration event to the audit log. Booth Management takes a booth identifier and a human readable name and writes a new row into the `booths` table. Voter Verification takes a voter identifier, reads the `voters` table and emits a Voter Profile object if the voter exists, is eligible and has not yet voted. Dual Biometric Authentication takes a live face sample and a live fingerprint sample, reads the stored encrypted templates, decrypts them on the fly, runs the two comparisons and emits a Success or Failure signal. Vote Casting takes a candidate selection and a Voter Profile, writes a new row into the `votes` table, flips the voting status of the voter, commits a new block to the blockchain ledger and returns a Vote Receipt. Result Tallying reads the `votes` table and the `candidates` table and computes the total number of votes per candidate along with the percentage.

### 6.2.3 Level Two (Vote Casting Process)

At the level two decomposition the Vote Casting process is expanded into five sub processes. The first sub process is Candidate Selection, in which the voter picks one of the candidate cards on the ballot screen. The second sub process is Confirmation, in which the voter sees a modal dialog that asks whether the selection is final. The third sub process is Vote Payload Construction, in which the system builds a JSON dictionary with the voter identifier, the candidate identifier, the booth identifier and the current timestamp. The fourth sub process is Vote Hash Computation, in which the JSON payload is sorted by key, serialised and passed through SHA two hundred and fifty six to produce the `vote_hash`. The fifth sub process is Block Commit, in which a new row is inserted into the `blockchain_blocks` table with a monotonically increasing `block_index`, the current timestamp, the `vote_hash`, the hash of the previous block, a proof of work nonce and the booth identifier. The `block_index` is then written back to the `votes` row so that the cast vote can always be traced to the block into which it was sealed.

## 6.3 Unified Modelling Language Diagrams

The unified modelling language is a family of graphical notations used to describe the structure and behaviour of an object oriented software system. This section presents four UML diagrams of the proposed biometric voting system, namely the use case diagram, the class diagram, the sequence diagram and the collaboration diagram.

### 6.3.1 Use Case Diagram

A use case diagram describes the interactions between the external actors of a system and the visible functions that the system provides. The biometric voting system has three primary actors, namely the Registration Officer, the Voter and the Counting Officer. The Registration Officer participates in six use cases, namely Login, Register Voter, Register Booth, Manage Candidates, View Voter List and Start Voting Session. The Voter participates in three use cases, namely Enter Voter Identifier, Present Biometrics and Cast Vote. The Counting Officer participates in two use cases, namely Login and View Results. A set of four secondary use cases represent actions that happen automatically without direct user interaction, namely Encrypt Biometric Template, Hash Registration Record, Compute Vote Hash and Commit Vote to Blockchain.

The include relationships of the diagram are as follows. Register Voter includes Encrypt Biometric Template and includes Hash Registration Record. Cast Vote includes Compute Vote Hash and includes Commit Vote to Blockchain. Start Voting Session includes Login a second time, which models the Booth Login re authentication step. Every login use case includes an Append to Audit Log sub use case, which is itself a small hash chained write to the `audit_logs` table.

### 6.3.2 Class Diagram

The class diagram of the proposed system contains a small number of primary classes that together implement the entire application. The class `VotingApp` inherits from `tkinter.Tk` and acts as the application shell. It holds references to `DatabaseManager`, `CryptoService`, `FaceCapture`, `FaceEncoder`, `FingerprintCapture`, `FingerprintMatcher` and `R307Sensor`, and maintains the currently logged in officer, the currently selected booth identifier and the currently authenticated voter identifier.

The class `DatabaseManager` wraps a single SQLite connection and exposes the three methods `execute`, `fetch_one` and `fetch_all`. Its `init_schema` method creates the eight tables of the database on the first run of the application.

The data access object classes are `VoterDAO`, `VoteDAO`, `OfficerDAO`, `BoothDAO` and `AuditDAO`. Each of them takes a `DatabaseManager` in its constructor and exposes a focused set of methods such as `create_voter`, `get_voter`, `voter_exists` and `update_voting_status` on the voter side.

The cryptographic classes are `CryptoService`, which wraps a Fernet instance and exposes `encrypt`, `decrypt` and `hash_sha256`, and the module level functions `hash_registration` and `hash_vote` inside `security/hashing.py`.

The biometric classes are `FaceCapture`, which wraps a single OpenCV video capture, `FaceEncoder`, which wraps the `face_recognition`, `FaceRecognizerSF` or Haar backends depending on availability, `FingerprintCapture`, which talks to the R307 sensor through the `R307Sensor` class, and `FingerprintMatcher`, which compares two `FingerprintData` instances and returns a similarity score between zero and one.

The screen classes all inherit from `tkinter.Frame` and include `LoginScreen`, `RegistrationDashboard`, `CountingDashboard`, `RegistrationScreen`, `BoothRegistrationScreen`, `VoterListScreen`, `BoothLoginScreen`, `VerificationScreen`, `AuthenticationScreen`, `VotingScreen`, `CandidatesScreen` and `ResultsScreen`. Each of them takes the `VotingApp` instance in its constructor and uses it to navigate between screens and to access the shared services.

The class `BlockchainLedger` is a lightweight helper that exposes a single method named `append_block` which takes a `vote_hash` and a `booth_id`, reads the current tip of the chain from the `blockchain_blocks` table, computes the next block index and the next proof of work nonce, and inserts the new block. It also exposes a `verify_chain` method that replays every block in sequence and confirms that every `prev_block_hash` matches the hash of the previous block. The ledger is the central mechanism by which the tamper evident property of the cast votes is enforced.

### 6.3.3 Sequence Diagram

A sequence diagram shows how objects interact with one another over time, with the vertical axis representing the passage of time and the horizontal axis representing the different actors and objects. The following narrative describes the sequence diagram of the end to end voting process.

The sequence begins when the Voter walks up to the booth and the polling officer has already logged in and selected the booth identifier. The officer clicks the Start Voting Session button on the Registration Dashboard and the `VotingApp` navigates to the `VerificationScreen`. The Voter enters his or her Voter Identifier and clicks Verify. The `VerificationScreen` calls `VoterDAO.get_voter`, which runs a parameterised SELECT against the `voters` table. If the row exists and the `voting_status` column reads `not_voted` and the `is_eligible` column reads one, the `VerificationScreen` navigates to the `AuthenticationScreen` and passes the voter identifier along.

The `AuthenticationScreen` activates the webcam through `FaceCapture.activate_webcam`, captures a live frame, runs `FaceEncoder.encode_face` on the frame and produces a fresh one hundred and twenty eight dimensional embedding. It then decrypts the stored face embedding by calling `CryptoService.decrypt` on the ciphertext pulled from the `voters` row, and calls `FaceEncoder.compare_faces` to obtain a similarity score. If the score is above zero point eight zero the face check succeeds.

The same screen then activates the R307 sensor through `FingerprintCapture.activate_sensor`, prompts the voter to place a finger on the sensor, calls `R307Sensor.search_finger` to obtain the matching template position and the confidence, decrypts the stored fingerprint template from the `voters` row and calls `FingerprintMatcher.compare` to produce a similarity score. If the score is above zero point nine zero the fingerprint check succeeds.

Only when both checks succeed does the `AuthenticationScreen` navigate to the `VotingScreen`. The voter sees the list of candidates, picks one, clicks Confirm, and the `VotingScreen` calls `VoteDAO.create_vote`, which inserts a new row into the `votes` table. Immediately after the row is inserted, the `BlockchainLedger.append_block` method is called with the newly computed `vote_hash` and the current `booth_id`. The block is inserted into the `blockchain_blocks` table and its `block_index` is written back to the `votes` row. Finally the `VoterDAO.update_voting_status` method flips the `voting_status` column to `already_voted`, the Vote Receipt is shown to the voter, and the voter leaves the booth.

### 6.3.4 Collaboration Diagram

A collaboration diagram shows the same interactions as a sequence diagram but arranged spatially instead of vertically, with the emphasis on the links between objects rather than on the passage of time. In the collaboration diagram of the biometric voting system the central object is the `VotingApp`, which is linked to every screen class, to the `DatabaseManager`, to the `CryptoService`, to the `FaceEncoder`, to the `FingerprintMatcher` and to the `R307Sensor`. Each screen class is linked to the relevant data access object classes, which in turn are all linked to the `DatabaseManager`. The `BlockchainLedger` is linked to the `DatabaseManager` and is called by the `VotingScreen` at the end of every successful vote casting. The `R307Sensor` is linked to the external physical sensor through the USB virtual COM port, and the `FaceCapture` is linked to the external webcam through the OpenCV VideoCapture interface.

## 6.4 Database Schema

The database schema contains eight tables, all of which are created automatically on the first run of the application by the `DatabaseManager.init_schema` method.

The `voters` table holds one row per enrolled voter. Its primary key is `voter_id`, a short text identifier chosen by the Registration Officer at the time of enrolment. The table stores the `name`, `age`, `phone` and `address` of the voter as plain text, the `booth_id` at which the voter is expected to cast the ballot, the JPEG encoded `face_photo` as a binary blob, the Fernet encrypted `face_encoding`, the Fernet encrypted `fingerprint_data`, the `voting_status` column which is either `not_voted` or `already_voted`, the `is_eligible` flag, the `registered_at` timestamp and the `registration_hash` SHA two hundred and fifty six digest computed over the personal details.

The `booths` table holds one row per polling booth. Its primary key is `booth_id`, and it stores the human readable `booth_name`, the `location`, an `is_active` flag and the `created_at` timestamp. Booths are pre registered by the Registration Officer before the polling starts and are selected from a dropdown on the Booth Login screen at the beginning of each voting session.

The `candidates` table holds one row per candidate. Its primary key is the auto incrementing `candidate_id`, and it stores the `name`, the `party`, an optional `symbol_path` that points to an image file for the candidate symbol and an `is_nota` flag that distinguishes the special None Of The Above candidate from the real ones.

The `votes` table holds one row per cast vote. Its primary key is the `vote_id` UUID. The table also stores the `voter_id` of the casting voter, the `candidate_id` of the chosen candidate, the `vote_hash` SHA two hundred and fifty six digest computed over the vote payload, the `booth_id` at which the vote was cast, the `timestamp` of the cast, and the `block_index` of the block into which the vote was sealed inside the blockchain ledger.

The `officers` table holds one row per polling officer. Its primary key is the auto incrementing `officer_id` and it stores the `username`, the salted `password_hash`, the `full_name`, the `role` (either `registration_officer` or `counting_officer`), an `is_active` flag and the `created_at` timestamp. The role check constraint is enforced at the database level so that no other role value can ever be inserted by mistake.

The `audit_logs` table is the hash chained audit log. Its primary key is the auto incrementing `log_id`. It stores the `event_type`, the optional `voter_id`, the `booth_id`, the optional `device_id`, a JSON blob of free form `details`, the `timestamp`, the `log_hash` SHA two hundred and fifty six digest of its own contents and the `prev_log_hash` reference to the previous log entry. The two hash columns together turn the audit log into a single linked chain whose history cannot be silently rewritten.

The `blockchain_blocks` table is the blockchain ledger of cast votes. Its primary key is the `block_index`, which is a monotonically increasing integer. The table also stores the `timestamp`, the `vote_hash` of the vote that is sealed into the block, the `prev_block_hash` pointer to the previous block, the proof of work `nonce`, the `booth_id` at which the vote was cast and an `is_synced` flag that will be used in a future version of the system to mark blocks that have been replicated to an external audit server.

The `voting_sessions` table is used to model short lived one time voting tokens. Its primary key is the `session_id`, and it stores the `voter_id`, the `token_hash`, the `issued_at` and `expires_at` timestamps, the `is_used` flag and the `booth_id`. The table is part of a future extension that will allow a voter to authenticate at one terminal and cast the vote at a different terminal within the same polling station.

The `device_registry` table is used to pair the polling laptop with any additional authentication devices, for example a secondary webcam or a separate authentication tablet. Its primary key is the `device_id`.

## 6.5 Blockchain Ledger Design

The blockchain ledger is implemented as a single table named `blockchain_blocks` inside the main SQLite database file. The table has seven columns and is append only by design, because no code path anywhere in the application ever issues a DELETE or UPDATE statement against it. Each block is inserted atomically at the end of a successful vote casting transaction, which means that either the vote row and the block row are both committed together or neither of them is committed at all. The SQLite engine provides this atomicity for free through its transaction mechanism.

The `block_index` column is the primary key and is assigned by reading the current maximum value and adding one. Inside a high concurrency environment this assignment would have to be protected by a lock, but because the voting application runs on a single laptop and serves a single voter at a time, a simple `MAX + 1` query inside the same transaction as the insert is sufficient.

The `timestamp` column is the current wall clock time expressed as an ISO eight six zero one string. The timestamp is informational only and is not part of the hash, so a slight clock drift between booths does not affect the integrity of the chain.

The `vote_hash` column is the SHA two hundred and fifty six hash of the cast vote payload. The payload is a JSON dictionary containing the voter identifier, the candidate identifier, the booth identifier and the cast timestamp, serialised with sorted keys so that the hash is reproducible across platforms.

The `prev_block_hash` column is the SHA two hundred and fifty six hash of the previous block in the chain. For the very first block, the so called genesis block, the `prev_block_hash` is set to sixty four zeros. For every subsequent block the `prev_block_hash` is computed by concatenating the `block_index`, the `vote_hash`, the `prev_block_hash` and the `nonce` of the previous block and running the result through SHA two hundred and fifty six.

The `nonce` column holds a small integer that is incremented until the resulting block hash satisfies a configurable difficulty target. In the current reference implementation the difficulty target is set to zero, which means that any nonce is acceptable and the block is committed immediately. A future version of the system can raise the difficulty to introduce a proof of work step between the act of casting a vote and the commitment of the corresponding block, which would make a denial of service attack against the ledger prohibitively expensive.

The `booth_id` column is the booth at which the vote was cast. It is stored inside the block so that in a future multi booth deployment the audit service can partition the chain per booth and compare partial chains from different booths before merging them into the final global chain.

The `is_synced` column is a Boolean flag that is set to zero when the block is first created and is flipped to one when the block has been replicated to an external audit server. In the current reference implementation the flag is always zero because the audit server does not yet exist, but the column is already present in the schema so that no migration will be needed when the replication layer is added.

A companion `verify_chain` routine is exposed by the `BlockchainLedger` helper. It walks the chain from the genesis block to the tip, recomputes the expected `prev_block_hash` at every step and raises an exception if any block is inconsistent with its predecessor. The routine can be invoked from the command line at any time, including immediately after the polling is closed, and a successful verification is a strong mathematical guarantee that no cast vote has been silently modified since the moment it was committed.
