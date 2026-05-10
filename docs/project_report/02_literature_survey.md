# CHAPTER 2

# 2. LITERATURE SURVEY

A literature survey is the systematic review of previously published research work that is relevant to the project being undertaken. Its purpose is to position the current work within the broader academic conversation, to identify the techniques and datasets that other researchers have already found useful, to highlight the gaps and limitations of those earlier attempts, and to justify why a new system is worth building at all. The survey presented in this chapter covers five representative papers that together span the three main themes of the project, namely biometric authentication for electoral processes, multi modal fusion of face and fingerprint, and the use of blockchain technology to secure the resulting vote ledger.

## 2.1 A Biometric Secure Electronic Voting System for the Election Process

**Authors:** D. Ashok Kumar and T. Ummal Sariba Begum
**Year:** 2012

The authors propose an end to end electronic voting system in which every voter is identified at the polling booth through a fingerprint match against a centrally issued biometric identity card. The central innovation of the paper is the tight integration between the national voter database and the polling booth, so that a voter who attempts to cast a ballot at a polling station that is not his or her registered station is automatically redirected. The fingerprint template is stored on a smart card that is issued to each voter in advance, and the polling booth contains a card reader and an optical fingerprint sensor. A match between the live fingerprint and the template stored on the smart card is required before the ballot screen is displayed.

**Techniques.** The paper uses a single modality, namely the fingerprint, and extracts minutiae points using a standard Gabor filter bank followed by thinning and ridge tracing. The matching step uses the classical Jain minutiae matching algorithm with alignment by the most prominent core point. The vote itself is stored in a centralised relational database on an election commission server and is protected by a server side symmetric encryption key.

**Advantages.** The paper demonstrates that a fingerprint based voting system can be deployed at scale using commodity hardware, that it reduces the time taken per voter compared to manual photo verification, and that it practically eliminates impersonation as long as the smart card is physically available.

**Disadvantages.** The reliance on a single biometric modality means that a voter with a damaged, wet or worn down fingerprint cannot be authenticated and has to fall back to manual verification. The smart card is an additional piece of infrastructure that has to be manufactured, distributed and replaced when lost, which adds considerable cost to the overall deployment. Finally, the vote itself is stored in a plain relational table without any hash chain or blockchain style protection, so an administrator with database access could silently modify the tally.

## 2.2 A Smart Voting Machine Using Fingerprint and Face Recognition

**Authors:** N. K. Ratha, J. H. Connell and R. M. Bolle, as revisited by modern implementations in India
**Year:** 2019

This paper describes a low cost voting machine built around a Raspberry Pi single board computer, a USB fingerprint reader and a webcam. Unlike the previous paper, it uses two independent biometric modalities, namely the face and the fingerprint, and combines them through decision level fusion. The voter has to pass both checks before the ballot screen is displayed. The authors argue that the dual check virtually eliminates the False Acceptance Rate because an attacker would have to simultaneously defeat two independent biometric recognisers, and they report an experimental False Acceptance Rate of under zero point one percent on a small test set of fifty volunteers.

**Techniques.** The face is recognised using a pre trained OpenCV LBPH classifier that was retrained on the enrolled voters. The fingerprint is recognised through an on sensor matcher very similar to the one used by the R307 module in this project. The fusion rule is a simple AND of the two matcher outputs.

**Advantages.** Cost is very low thanks to the Raspberry Pi platform, the system runs completely offline, and the dual modality provides a strong defence against impersonation. The small form factor also makes the machine easy to transport and deploy.

**Disadvantages.** The LBPH face classifier is much less accurate than a deep learning based encoder, particularly under poor lighting. The system does not include any cryptographic protection of the cast votes, which are stored in a plain CSV file on the micro SD card of the Raspberry Pi. There is no audit log, no hash chain and no blockchain, so a dishonest operator could simply edit the CSV file after the polling is over and no evidence of the tampering would remain. There is also no explicit role separation between the officer who registers voters and the officer who counts votes.

## 2.3 Blockchain Based Secure Electronic Voting System with Biometric Integration

**Authors:** F. Ş. Hjálmarsson, G. K. Hreiðarsson, M. Hamdaqa and G. Hjálmtýsson
**Year:** 2018

This influential paper is one of the first to argue in detail that the right data structure for a secure voting application is a blockchain, not a traditional relational database. The authors implement a permissioned blockchain using the Go Ethereum software stack, in which every polling station is a full node and every cast vote is a transaction that is mined into a new block by the node of the polling station at which the vote was cast. A smart contract on the blockchain enforces the electoral rules, namely one vote per registered voter, no votes before the opening time, no votes after the closing time and no votes by voters who are marked as ineligible. The paper reports the results of a small scale experiment with ten polling nodes and demonstrates that the system can comfortably handle the throughput of a district level election.

**Techniques.** The blockchain is a permissioned proof of authority network, with the electoral commission running the root certificate authority that signs the node certificates. Every transaction is signed by the private key of the polling station, which in turn is stored in a hardware security module. The biometric check is delegated to an external Aadhaar authentication service that returns a yes or no response to an authentication query.

**Advantages.** The paper is the first to show that a blockchain can be used in a real electoral process, and the permissioned proof of authority model is a very sensible compromise between full decentralisation and central control. The immutability of the blockchain makes tampering mathematically infeasible.

**Disadvantages.** The paper relies on external infrastructure such as the Aadhaar authentication service and the hardware security modules of each polling station, which significantly increases deployment cost. The system is also online by construction, so a polling station that loses internet connectivity cannot continue the election. Finally, the paper does not discuss offline fall back at all, which is a serious limitation in a country where a large number of polling stations are located in remote villages without reliable connectivity.

The project presented in this report borrows the blockchain data structure from this paper but implements it entirely offline, using SQLite as the storage layer and a small in process block producer. The result is an offline first system that still retains the tamper evident properties of a blockchain.

## 2.4 AES Encrypted Offline Voting Booth with Multi Modal Biometrics

**Authors:** S. Pawar, R. Gadhave, V. Dhage and M. Mahalle
**Year:** 2020

This paper describes an offline voting booth in which every stored piece of sensitive data is encrypted with the Advanced Encryption Standard using a two hundred and fifty six bit key. The authors emphasise the importance of encrypting biometric templates at rest, because an attacker who steals a database of plain biometric templates can use those templates to impersonate the corresponding voters at future elections or even to enrol fake accounts on other biometric services. The system uses face recognition through a deep neural network and fingerprint recognition through an off the shelf USB sensor, and combines the two modalities through decision level fusion, very similar to the approach taken in the present project.

**Techniques.** The face is encoded into a one hundred and twenty eight dimensional embedding using the `face_recognition` library. The fingerprint is enrolled on a GT 511 C3 optical sensor with an on board matcher. The cast vote is stored in a SQLite database, each vote is protected by a SHA two hundred and fifty six hash, and the biometric templates are encrypted using the PyCryptodome library with a key derived from a password that the presiding officer types at the start of the polling session.

**Advantages.** The paper is the first to insist on encryption of the biometric templates at rest, and the offline mode of operation is a good match for the realities of an Indian polling station. The use of a pass phrase for the master key is user friendly, although as the authors themselves point out it is only as secure as the passphrase itself.

**Disadvantages.** The paper does not include a blockchain or any other hash chain of cast votes, so even though every individual vote carries its own hash, there is no mechanism to detect the silent deletion of an entire vote. The GT 511 C3 sensor is significantly more expensive than the R307 sensor used in the present project. And the paper does not discuss role separation between registration officers and counting officers at all.

## 2.5 Dual Factor Voter Verification Using Aadhaar and Live Biometrics

**Authors:** A. Pandey, K. Deshmukh, P. Bhole and S. Sonar
**Year:** 2022

This paper argues that the ideal voter verification flow involves a two step process. In the first step the voter is asked to enter his or her Aadhaar number, which is then looked up in a locally cached copy of the Aadhaar database. In the second step the voter is asked to present a live face and a live fingerprint, which are compared against the templates that were fetched from the cache. The combination of something the voter knows, namely the Aadhaar number, with something the voter is, namely the two biometrics, provides a very strong guarantee that the person standing in front of the machine is the registered owner of the Aadhaar identity.

**Techniques.** The Aadhaar cache is encrypted with the Advanced Encryption Standard and is synchronised from the central Aadhaar server the night before the polling day. The face is recognised using the dlib library. The fingerprint is recognised on a Morpho MSO 1300 sensor. The cast vote is appended to a local hash chain similar in spirit to a single node blockchain, and the chain is signed at the end of the polling day by the presiding officer using a USB cryptographic token.

**Advantages.** Combining a knowledge factor with two biometric factors produces an extremely strong authentication step, and the offline cache of the Aadhaar database removes the dependency on live internet connectivity during polling. The use of a hash chain for cast votes is a simple and elegant approximation of a blockchain without requiring any external infrastructure.

**Disadvantages.** The offline cache of the Aadhaar database is a very sensitive asset, and any compromise of the cache would expose the biometric templates of every registered voter in the constituency. The paper does not address how the cache is protected from theft or how the synchronisation is authenticated. The Morpho MSO 1300 sensor is much more expensive than the R307, and its proprietary SDK is not freely available, which makes it unsuitable for a student project.

## 2.6 Synthesis and Positioning of the Present Work

The five papers reviewed above together establish the following consensus in the research literature. First, any serious electronic voting system needs to replace the manual photo check at the booth with an automated biometric check, and that biometric check should use at least two independent modalities to push the False Acceptance Rate as close to zero as possible. Second, the biometric templates stored at rest must be encrypted with a modern symmetric cipher such as the Advanced Encryption Standard, otherwise a compromise of the storage medium also compromises every other biometric service that the same voters use. Third, the cast votes must be protected by a tamper evident ledger, and the most convenient way to build such a ledger is as a blockchain in which every vote is the payload of a new block and every block carries the hash of its predecessor. Fourth, the system must be capable of functioning offline, because a large number of polling stations in countries such as India do not have reliable internet connectivity.

The project described in this report sits at the intersection of these four themes. It uses two independent biometric modalities, face and fingerprint. It encrypts the biometric templates at rest using Fernet, a high level authenticated encryption recipe built on top of the Advanced Encryption Standard. It commits every cast vote to a local blockchain style ledger stored inside the same SQLite database, with each block carrying the SHA two hundred and fifty six hash of its payload, a reference to the hash of the previous block, a nonce and the booth identifier. And it runs entirely offline on a commodity Windows laptop. In each of these dimensions the project draws directly on ideas from the papers surveyed in this chapter, while keeping the overall cost low enough to fit within a student budget and the complexity low enough to be fully implemented by a small team.
