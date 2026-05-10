# CHAPTER 8

# 8. SYSTEM TESTING

Testing refers to the process of evaluating a software product to assess its quality, functionality, security and performance. In software engineering testing is the systematic activity of executing a program with the intent of finding defects before the product is handed over to the end user. A well tested system inspires confidence, while a system that has been released without rigorous testing is almost guaranteed to fail on the very first day of production and to damage the reputation of the development team.

The biometric voting system described in this report has been tested in several complementary ways, each of which is designed to uncover a different category of defects. This chapter describes the testing objectives, the levels of testing that were applied, and a representative sample of the test cases that were executed against the finished application.

## 8.1 Testing Objectives

The biometric voting system combines a graphical user interface, a local relational database, two independent biometric pipelines, a symmetric cryptographic layer and a blockchain style tamper evident ledger. Each of these subsystems has its own failure modes, and the testing effort had to cover all of them.

The first testing objective was to confirm that the **functional requirements** of the system, as described in the problem definition chapter, have been correctly implemented. This includes the ability to log in as an officer, to enrol a new voter, to pre register a booth, to re authenticate at the booth login screen, to verify a voter identifier, to capture a live face, to capture a live fingerprint, to cast a vote, to commit the vote to the blockchain ledger, to show a vote receipt, and to display the final election results.

The second testing objective was to confirm that the **security properties** of the system hold in practice. This includes the encryption of biometric templates at rest, the refusal to accept a registration with a duplicate fingerprint, the refusal to allow a second vote from the same voter, the correct rejection of an impostor at the dual biometric authentication step, the append only nature of the blockchain ledger and the correct verification of the hash chain by the `verify_chain` routine.

The third testing objective was to confirm that the **non functional requirements** of the system, namely usability, performance, portability and robustness, have been met. The user interface has to be simple enough for a voter who has never used a computer before to follow without any training. The application has to enrol a voter in under ten seconds and authenticate a voter in under five seconds. It has to run on both Windows eleven and Ubuntu Linux without any change to the source code. And it has to survive an unplugged fingerprint sensor, a disconnected webcam, a corrupted database and a sudden power failure without losing any previously committed vote.

The fourth and final testing objective was to confirm that the **blockchain ledger** behaves correctly in every situation. This includes the creation of the genesis block on the very first cast vote, the correct assignment of a monotonically increasing block index, the correct computation of the previous block hash, the refusal of the `verify_chain` routine to accept a chain in which a single byte has been flipped and the correct reconstruction of the chain after a deliberate simulated tampering event.

## 8.2 Levels of Testing

In order to uncover the errors present in different phases of the project, the testing effort was organised around the classical levels of testing, namely black box testing, white box testing, unit testing, integration testing, system testing and acceptance testing. Each of these levels targets a different aspect of the software, and each of them is described in detail below.

### 8.2.1 Black Box Testing

Black box testing, also called behavioural testing, is a technique in which the tester treats the system as an opaque box with known inputs and expected outputs. The tester does not look at the source code and does not know how the system is implemented internally. Test cases are designed purely on the basis of the specification of the system, and the tester checks whether the observed output for each input matches the expected one.

A number of black box testing techniques were applied to the biometric voting system. **Equivalence partitioning** was used to group the possible values of each input field into a small number of classes, for example the Voter Identifier field was partitioned into empty, too short, legal and already used. **Boundary value analysis** was used to test the edge cases of each numeric field, for example the Age field was tested with the values seventeen, eighteen, one hundred and twenty and one hundred and twenty one. **Cause and effect graphing** was used to test combinations of inputs, for example the effect of an eligible voter with a successful face match but a failed fingerprint match. **State based testing** was used to verify the transitions of the `voting_status` column between `not_voted` and `already_voted`, and to confirm that no other value is ever produced.

Concrete black box test cases included the following. A voter with the identifier V dash zero zero zero one was successfully registered, successfully authenticated and successfully cast a vote for candidate number two. The voter was then sent back through the whole workflow with the same identifier and the system correctly rejected him at the Voter Verification step with the message Already Voted. A new officer with a wrong password was denied access at the login screen. A new voter with an age of seventeen was rejected at the Voter Registration step with the message Voter must be at least eighteen years old. A registered voter with a different face presented at the Dual Biometric Authentication step was rejected with a failed face match. A registered voter with the correct face but a wrong finger was rejected with a failed fingerprint match. A registered voter with both the correct face and the correct finger was accepted and allowed to cast a vote.

### 8.2.2 White Box Testing

White box testing, also called structural testing, is a technique in which the tester has full knowledge of the internal structure of the system and writes test cases that exercise specific code paths. Its goal is to maximise code coverage and to catch defects that are not visible from the outside, for example an unused branch in a conditional or a dead loop in an error handler.

Two main white box testing techniques were applied to the project. **Control flow testing** was used to design test cases that cover every branch of every conditional statement inside the `RegistrationService.register_voter` method. The method contains a sequence of six conditional checks, and the test suite includes at least one case that exercises the true branch and at least one case that exercises the false branch of every one of them. **Data flow testing** was used to follow the life cycle of the face embedding variable from the moment it is produced by `FaceEncoder.encode_face` through the encryption step, the database insert, the later decryption and the final comparison against the fresh embedding. The goal was to confirm that the variable is always used in a consistent way and that no intermediate copy of the plaintext embedding is ever left in memory longer than necessary.

### 8.2.3 Unit Testing

Unit testing is the testing of individual functions or methods in isolation from the rest of the system. Each unit test prepares a small amount of input data, calls the method under test and asserts that the output matches the expected value. Unit tests are typically written in the same language as the system itself and are executed through a test runner such as the Python `unittest` module or the `pytest` framework.

The following are some of the representative unit tests that were written for the biometric voting system.

The first unit test, named `test_crypto_roundtrip`, creates a fresh `CryptoService`, encrypts a random one hundred and twenty eight dimensional float64 array, decrypts the resulting token and asserts that the decrypted bytes are exactly equal to the original bytes. This test confirms that the Fernet based encryption and decryption pipeline is reversible and that no bytes are lost along the way.

The second unit test, named `test_registration_hash_is_deterministic`, calls `hash_registration` twice with the same input arguments and asserts that the two resulting SHA two hundred and fifty six digests are identical. It then modifies one of the input arguments by a single character and asserts that the resulting digest is different. This test confirms the determinism and the sensitivity of the registration hash function.

The third unit test, named `test_vote_hash_changes_with_timestamp`, calls `hash_vote` twice with the same voter identifier, candidate identifier and booth identifier but with different timestamps, and asserts that the two resulting digests are different. This test confirms that two consecutive votes from the same voter, which should never happen in practice but which could be produced by a bug, would nonetheless be stored under two different hashes and therefore never collide in the database.

The fourth unit test, named `test_voter_status_transitions`, creates a fresh voter row, asserts that the `voting_status` column reads `not_voted`, calls `VoterDAO.update_voting_status` with the value `already_voted`, fetches the row again and asserts that the column now reads `already_voted`. This test confirms the state transition of the single column that enforces the one vote per voter invariant.

The fifth unit test, named `test_blockchain_genesis_block`, creates a fresh database, appends the first block and asserts that the `block_index` is one, that the `prev_block_hash` is sixty four zeros and that the row is correctly persisted. The test then appends a second block and asserts that the `block_index` is two and that the `prev_block_hash` equals the hash of the first block.

The sixth unit test, named `test_blockchain_verify_chain_detects_tampering`, appends three blocks to a fresh chain, verifies the chain and asserts that the verification succeeds. It then directly updates the `vote_hash` of the second block through a raw SQL statement, verifies the chain again and asserts that the verification now raises an exception. This is the most important unit test of the entire project because it confirms the tamper evident property of the blockchain ledger.

### 8.2.4 Integration Testing

Integration testing is the testing of several modules combined together. Even if each individual module passes its unit tests, the interaction between modules can still produce unexpected behaviour because of argument mismatches, unexpected timing or subtle assumptions about the order in which methods are called. Integration testing is the level at which these inter module defects are caught.

The following are some of the integration test scenarios that were executed against the biometric voting system.

The first integration test, named `test_full_registration_flow`, drives the application from the Officer Login screen through the Voter Registration form, captures a face from a pre recorded video file, captures a fingerprint from a simulated R307 sensor and asserts that a new row has been inserted into the `voters` table and that the stored face encoding can be successfully decrypted back into a NumPy array that is equal to the original encoding.

The second integration test, named `test_full_vote_casting_flow`, drives the application from the Booth Login screen through the Voter Verification, the Dual Biometric Authentication and the Ballot and Vote Casting screens, and asserts that a new row has been inserted into the `votes` table, that a new block has been appended to the `blockchain_blocks` table, that the `voting_status` column of the voter has been flipped to `already_voted` and that the verify_chain routine still accepts the chain.

The third integration test, named `test_double_vote_is_rejected`, runs the full vote casting flow twice for the same voter and asserts that the second run is rejected at the Voter Verification step with the message Already Voted, and that no new row has been inserted into the `votes` or the `blockchain_blocks` tables.

The fourth integration test, named `test_duplicate_face_is_rejected`, registers a voter with a given face and then attempts to register a second voter with the same face under a different identifier. The test asserts that the second registration is rejected with the Duplicate Face error message and that no new row has been inserted into the `voters` table.

The fifth integration test, named `test_audit_log_hash_chain`, starts a fresh database, performs a sequence of login, registration, failed authentication and vote casting events, and then iterates over the `audit_logs` table in order of insertion to confirm that the `prev_log_hash` of every entry matches the `log_hash` of the previous entry. This confirms that the audit log is a correctly linked hash chain.

### 8.2.5 System Testing

System testing is the testing of the complete application, compiled as a single product, against the full set of functional and non functional requirements. It is the level at which the application is treated as a finished product and is exercised exactly as an end user would exercise it.

**Functionality testing** verifies every functionality of the software against the requirements. For the biometric voting system this means running through every menu, every button, every screen and every error dialog, and confirming that the behaviour matches the specification.

**Performance testing** measures how fast the software responds. The end to end enrolment of a single voter was measured at approximately eight seconds on a laptop with an Intel Core i5 processor of the eleventh generation, dominated by the two fingerprint scan steps. The end to end authentication and vote casting of a single voter was measured at approximately five seconds, similarly dominated by the fingerprint search. Both numbers are well within the budget of a real polling station.

**Load testing** was performed by enrolling one hundred synthetic voters in a tight loop and then casting one hundred votes in a tight loop. The SQLite database handled the load without any visible slowdown, and the verify_chain routine was still able to replay the full chain of one hundred blocks in under fifty milliseconds.

**Stress testing** was performed by deliberately pulling the USB cable of the R307 sensor during an ongoing enrolment, by killing the Python process during a vote commit, by corrupting a random byte of the SQLite file and by filling the disk with random data until the application could no longer write. In each of these cases the application either recovered gracefully or reported a clear error message and refused to corrupt any previously committed vote.

**Security and portability testing** was performed by running the application on Windows eleven and on Ubuntu Linux twenty two point zero four with no changes to the source code, and by confirming that the encrypted biometric templates on disk were indistinguishable from random noise when opened in a hex editor.

### 8.2.6 Acceptance Testing

Acceptance testing is the final phase of testing, performed when the software is ready to be handed over to the user. The two sub phases of acceptance testing are alpha testing and beta testing.

**Alpha testing** is performed by the development team themselves, using the system as if it were being used in a real polling environment. The team members take turns playing the role of the polling officer, the voter and the auditor, and they deliberately try every corner case that they can think of, for example entering a non existent Voter Identifier, pressing the Back button in the middle of a vote, unplugging the sensor at the worst possible moment and closing the window during a blockchain commit.

**Beta testing** is performed by a small group of external users under real world conditions. For the biometric voting system a group of ten classmates who were not involved in the development were invited to register as voters, to authenticate themselves and to cast a simulated vote. They were asked to report any unclear instruction, any slow step and any confusing error message. Their feedback was used to polish the wording of several screens, to increase the font size on the Voter Verification screen and to add a short progress message under the Fingerprint Capture button. After the changes were applied the group was invited a second time and every one of them was able to complete the full vote casting workflow without any assistance.
