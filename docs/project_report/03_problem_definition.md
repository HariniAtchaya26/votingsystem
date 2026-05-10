# CHAPTER 3

# 3. PROBLEM DEFINITION

## 3.1 Problem Statement

Elections are the single most important exercise in a democratic society, and the trust that citizens place in the outcome of an election depends directly on the trust they place in the process by which the votes were collected, recorded and counted. In spite of decades of work on electoral reform, the voting systems that are currently in use in most countries still suffer from a number of long standing problems that together conspire to undermine that trust.

The first problem is **impersonation at the booth**. Under the current manual photo check, the polling officer compares the face of the voter standing in front of him or her with the printed photograph on a plastic voter identity card. The check takes a few seconds, the officer has to perform it several hundred times a day, and the lighting at the polling station is often poor. Under these conditions the error rate of the manual check is not zero, and there have been multiple reported cases of trained impostors successfully casting votes on behalf of other people by presenting a borrowed or forged identity card. The cost of a single successful impersonation is small in absolute terms, but the cost of many small impersonations in a tightly contested election can be enough to change the outcome.

The second problem is **multiple voting and booth capture**. In some parts of the country it is still possible for a group of organised impostors to walk into a polling station, intimidate the officers and cast dozens or hundreds of fraudulent votes within a very short span of time. The current Electronic Voting Machines place a small delay between consecutive button presses to slow down this kind of attack, but the delay is only five seconds and it is not enough to prevent a determined group.

The third problem is **after the fact tampering** of the stored votes. The cast votes inside the current Electronic Voting Machine are stored in a write once flash memory which is sealed inside the Control Unit, but the audit trail of the entire electoral process is stored in a mix of paper registers and administrative databases that are much less well protected. An insider with access to those databases could silently modify, add or remove entries, and no mathematical mechanism would make the tampering immediately detectable.

The fourth problem is **lack of auditability**. When an election dispute reaches a court, the only evidence that can be presented is the paper slip from the Voter Verifiable Paper Audit Trail of a small sample of polling stations. There is no cryptographic proof that the declared result is the sum of the individual votes, and there is no way for an independent citizen to verify the result without physically visiting each of the polling stations in the constituency.

The fifth problem is the **high cost and slow turnaround** of the current system. Printing ballot papers, shipping Electronic Voting Machines across the country, training hundreds of thousands of polling officers and counting the votes over several days is an expensive undertaking, and every day that the process takes is a day during which the country is not governed by a democratically confirmed authority.

Traditional attempts to solve these problems have focused on adding more procedural safeguards to the existing machines, on printing more audit paper, and on deploying more human observers. These attempts have had some success but they do not address the root cause of the problem, which is that the identification of the voter at the booth is performed by a human being, and that the cast votes are stored in a data structure that is not cryptographically tamper evident.

There is therefore a clear need for an **intelligent, accurate, low cost and cryptographically secure voting system** that can automatically verify the identity of every voter using two independent biometric traits, store every cast vote inside a tamper evident ledger and provide a clear, understandable justification for every authentication decision and every recorded vote. The project described in this report is a first attempt at such a system.

## 3.2 Existing System

The voting systems that are currently in operation in India and in most other democracies share a broadly similar architecture and a broadly similar set of limitations. The following subsections describe the main variants.

### 3.2.1 Traditional Paper Ballot

In a paper ballot election the voter walks up to the polling officer, shows a voter identity card, signs or places a thumb impression on the electoral register and receives a printed ballot paper. The voter then walks behind a screen, marks a cross next to the symbol of the preferred candidate, folds the ballot, drops it into a sealed wooden or metallic box and leaves. At the end of the day the boxes are transported to a central counting station where the ballots are taken out, sorted by candidate and counted by hand.

The main limitations of this system are very familiar. Paper ballots are slow to count, they are expensive to print, they are easy to spoil by accident, they can be physically stolen or destroyed, and the identification at the booth is purely manual. Nothing in the paper ballot system provides any cryptographic guarantee of integrity.

### 3.2.2 Electronic Voting Machine

The Electronic Voting Machine used in Indian general elections replaces the paper ballot with a pair of specialised microcontrollers. The Ballot Unit has a row of buttons, one per candidate, and the Control Unit kept with the presiding officer has a start button and a total count display. When the voter presses a candidate button the Ballot Unit sends a signal to the Control Unit, which records the vote in its internal flash memory and briefly lights up a green lamp to confirm the recording. The Voter Verifiable Paper Audit Trail prints a slip with the candidate name and drops it into a sealed box.

The Electronic Voting Machine is a significant improvement over the paper ballot. It is much faster to count, it removes invalid and spoiled votes, and the write once flash memory is resistant to tampering. However, it still depends on a manual photo check at the entrance of the booth, the cast votes are stored in a proprietary binary format that is not designed for public auditability, and the machines are completely offline so there is no way to verify the running total against an external source during the polling day.

### 3.2.3 Biometric Attendance Systems Repurposed for Voting

Several informal prototypes described in the academic literature have tried to repurpose existing biometric attendance hardware for voting. The typical setup uses a fingerprint sensor connected to a laptop, a spreadsheet to store the votes, and a simple Python or Java application to glue everything together. These prototypes are easy to build but they inherit all the weaknesses of an attendance system, namely no encryption at rest, no hash chain of the cast votes, no separation of duties and no audit log.

## 3.3 Drawbacks of the Existing System

Taken together, the existing systems exhibit the following drawbacks.

The first drawback is **single factor human identification**, which as discussed above is too error prone for a high stakes application such as voting.

The second drawback is the **absence of biometric re verification** at the actual moment of vote casting. Even the best electronic voting machine assumes that the voter has already been correctly identified by the polling officer, so any error made at the entrance of the booth propagates directly to the cast vote.

The third drawback is the **absence of encryption of sensitive data at rest**. Voter photographs, voter registers and officer credentials are stored in plain files and plain database tables, and a single theft of those files is enough to compromise the privacy of an entire constituency.

The fourth drawback is the **absence of a tamper evident ledger** of cast votes. Votes are stored either on paper, in a proprietary binary format, in a plain SQL table or in a spreadsheet. In all four cases an insider with write access to the storage medium can silently modify the tally without leaving any mathematical evidence of the modification.

The fifth drawback is the **absence of role separation**. In most informal prototypes the same officer registers the voters, runs the polling and counts the results, which means that a single dishonest person can manipulate every stage of the process.

The sixth and final drawback is the **absence of an audit log** that records which officer performed which action and when. Without such a log it is impossible to investigate any suspected misconduct after the fact.

## 3.4 Proposed System

The proposed system addresses all the drawbacks listed above by combining dual modality biometrics, symmetric encryption, cryptographic hashing, a hash chained blockchain ledger and strict role separation into a single offline desktop application. The following paragraphs describe the main features.

### 3.4.1 Dual Biometric Authentication

Every voter is authenticated at the booth using **two independent biometric modalities**, namely a live face captured from the laptop webcam and a live fingerprint captured from the R307 optical sensor over a USB virtual COM port. The fresh face embedding is compared against the encrypted face embedding stored at enrolment, the fresh fingerprint is compared against the encrypted fingerprint template stored at enrolment, and the voter is allowed to proceed to the ballot only if both matches succeed above the configured thresholds of zero point eight zero for the face and zero point nine zero for the fingerprint. A single failed match rejects the voter and sends him or her back to the voter identifier entry step.

### 3.4.2 Role Separated Officer Workflow

The application enforces a strict **separation of duties** between two officer roles. A Registration Officer is allowed to enrol new voters, to pre register booths, to manage candidates and to access the full voter list. A Counting Officer is allowed only to view sealed election results. The two roles are represented by two separate database records in the `officers` table, and every screen of the application checks the role of the currently logged in officer before allowing any sensitive action to proceed. A dedicated Booth Login screen adds a third layer of protection at polling time, forcing the officer to re authenticate and to explicitly select a pre registered booth before any ballot can be cast.

### 3.4.3 Encryption of Biometric Templates at Rest

Every biometric template stored in the database is **encrypted with the Advanced Encryption Standard** through the Fernet recipe of the Python `cryptography` library. The master key is generated on the first run of the application, stored in a protected file on the local disk and loaded on every subsequent run. Decryption happens only on the host computer and only for the brief moment during which the template is compared against a fresh capture. The decrypted bytes are never written back to disk.

### 3.4.4 Blockchain Ledger of Cast Votes

Every successfully cast vote is committed to a **local blockchain ledger** implemented as an SQLite table named `blockchain_blocks`. Each block contains its index, the current timestamp, the SHA two hundred and fifty six hash of the vote record, the hash of the previous block, a proof of work nonce and the booth identifier. The `votes` table carries a `block_index` column that links each vote to the block into which it was sealed. Any subsequent modification of a cast vote, whether by an insider or by an external attacker, would change the hash of the vote, invalidate the corresponding block and break every subsequent block in the chain. An auditor who replays the hash chain after the polling can therefore detect tampering with mathematical certainty.

### 3.4.5 Hash Chained Audit Log

The same hash chaining technique is applied to the **audit log**. Every officer login, every voter registration, every failed authentication attempt and every cast vote is recorded in the `audit_logs` table together with a `log_hash` of its own contents and a `prev_log_hash` reference to the previous entry. The audit log is therefore also a small blockchain style ledger, and any attempt to silently delete or modify an entry is detectable by replaying the chain.

### 3.4.6 Duplicate Biometric Detection at Enrolment

When a new voter is being enrolled, the system compares the fresh face embedding and the fresh fingerprint template against every existing record in the database. If a similar face or the same fingerprint template slot is already present, the enrolment is rejected with a clear error message that identifies the duplicate voter by identifier. This prevents a single person from registering under multiple names and therefore preserves the one person one vote invariant of a democratic election.

### 3.4.7 Offline First Operation

The entire application runs **offline on a single laptop**. It does not need an internet connection, a central server, a cloud service or any external authentication provider. The only external device is the R307 fingerprint sensor which is connected over USB. The offline first mode of operation is particularly important for remote polling stations where reliable connectivity cannot be assumed, and it also simplifies the threat model by removing an entire class of network based attacks.

### 3.4.8 Advantages of the Proposed System

The proposed system brings a number of concrete advantages over the existing systems described in the previous section. It removes the manual photo check at the booth and replaces it with an automated dual biometric check, which drives the impersonation rate close to zero. It encrypts every biometric template at rest, so that a theft of the database does not compromise the underlying biometrics of the voters. It commits every cast vote to a tamper evident blockchain ledger, so that after the fact tampering with the stored votes is detectable with mathematical certainty. It enforces role separation between the officer who enrols voters and the officer who counts them, so that a single dishonest insider cannot manipulate the entire process. It maintains a hash chained audit log of every security event, so that an after the fact investigation can always be conducted. It runs entirely offline on commodity hardware, so deployment cost is very low and connectivity is not a concern. And it presents all of this through a clean, high contrast Tkinter graphical user interface that can be operated by a voter who has never used a computer before.
