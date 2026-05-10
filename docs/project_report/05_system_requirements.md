# CHAPTER 5

# 5. SYSTEM REQUIREMENTS AND SPECIFICATION

A software project cannot be successfully implemented without a clear description of the hardware and software environment in which it will be built, tested and finally deployed. This chapter lists and explains every hardware component and every software library that the proposed biometric voting system depends on, and discusses the role that each of them plays inside the finished application.

## 5.1 Hardware Requirements

The hardware requirements of the proposed system are deliberately modest, so that the system can be deployed on the laptops that are already available at most polling stations without any further investment.

The **processor** should be an Intel Core i5 of the eleventh generation or an equivalent AMD Ryzen five processor. Such a processor contains four physical cores and eight hardware threads, and it is capable of encoding a live one hundred and twenty eight dimensional face embedding in under one hundred milliseconds. An older Intel Core i3 of the seventh generation will also work, but the face encoding step will take two to three times longer, which is still perfectly acceptable for a polling queue.

The **random access memory** should be at least eight gigabytes. Four gigabytes are technically enough to run the application, but the combination of OpenCV, dlib and Tkinter is comfortable with eight gigabytes and leaves enough room for the operating system and for a few background processes such as the antivirus.

The **storage** should be at least five hundred gigabytes of free space on a traditional hard disk or, preferably, on a solid state drive. The application itself only needs a few hundred megabytes, but every voter record carries an encrypted face photograph and an encrypted biometric template, and the cumulative size grows linearly with the number of enrolled voters.

The **webcam** can be any built in laptop webcam with a minimum resolution of six hundred and forty by four hundred and eighty pixels. The Haar cascade face detector used during face capture works well even at this modest resolution. A higher resolution camera improves the quality of the stored face photograph but does not affect the accuracy of the face matcher, because the captured frame is always resized before encoding.

The **fingerprint sensor** is the R307 optical module from ZhianTec. The module exposes a three volt Universal Asynchronous Receiver Transmitter interface which is converted to a standard USB virtual COM port by an adapter chip such as the CP2102, the CH340 or the FTDI FT232. The sensor has an on board flash memory for up to a thousand fingerprint templates and performs all the image processing, minutiae extraction and template matching internally.

The **input devices** are a standard keyboard and a standard two button mouse. A touch screen can also be used if available, because Tkinter responds correctly to touch events on Windows ten and Windows eleven.

The **output device** is a standard monitor with a minimum resolution of one thousand two hundred and eighty by seven hundred and twenty pixels. The application window is one thousand two hundred by eight hundred pixels by default and scales gracefully on larger displays.

An **uninterruptible power supply** is strongly recommended for a real polling station so that a sudden power failure does not interrupt an ongoing voting session. A small one kilovolt ampere uninterruptible power supply is enough to keep a single laptop and its fingerprint sensor running for at least thirty minutes, which is sufficient time to either restore the mains power or gracefully close the application.

## 5.2 Software Requirements

The **operating system** can be Windows eleven, Windows ten, Ubuntu Linux twenty two point zero four or later, or macOS twelve point zero or later. The current reference deployment runs on Windows eleven because that is the operating system installed on most government laptops in India.

The **programming language** is Python three point twelve. The application also works correctly on Python three point ten and three point eleven. Python was chosen for its clean syntax, for its extremely rich ecosystem of computer vision and cryptographic libraries and for the short learning curve that it offers to student developers.

The **graphical user interface library** is Tkinter, which ships as part of the standard Python distribution. Tkinter was chosen over more sophisticated frameworks such as PyQt or Kivy because it is already installed on every Python installation, because it is easy to customise through the `tkinter.ttk` themed widgets, and because its imperative programming model is a good match for the linear step by step nature of a polling workflow.

The **database engine** is SQLite version three point forty or later. SQLite is part of the Python standard library through the `sqlite3` module and requires no separate server process. The database file is opened in Write Ahead Logging mode through a `PRAGMA journal_mode=WAL` statement at startup, which improves concurrent read performance and allows the application to survive a sudden power failure without corrupting the file. Foreign key enforcement is explicitly enabled through a `PRAGMA foreign_keys=ON` statement.

The **computer vision library** is OpenCV four point nine, installed through the `opencv-python` package from the Python Package Index. OpenCV provides the webcam capture primitives, the Haar cascade face detector, the frame drawing helpers and the fall back SFace deep neural network face recogniser that is used when the dlib based `face_recognition` library is not available on the host machine.

The **face recognition library** is `face_recognition` one point three, which in turn depends on dlib nineteen point twenty four. Together these two libraries provide a pre trained ResNet derived convolutional neural network that converts an aligned face image into a one hundred and twenty eight dimensional embedding. The embedding is the template that the system stores at enrolment and that it compares against at verification.

The **fingerprint driver** is `pyfingerprint` one point five, a pure Python implementation of the ZhianTec protocol used by the R307 sensor. The driver is wrapped inside a thin project specific class named `R307Sensor` which auto detects the correct COM port at startup, opens it with the correct baud rate and supplies a clean object oriented interface for enrolment, search and template management.

The **serial library** is `pyserial` three point five, which provides the underlying access to the USB virtual COM port on which the R307 sensor appears.

The **cryptography library** is `cryptography` forty two point zero point five, which provides the Fernet authenticated encryption recipe built on top of the Advanced Encryption Standard with a two hundred and fifty six bit key. The same library is also the indirect provider of the SHA two hundred and fifty six hash function through its `hashes` module, although the project actually uses the `hashlib` module from the standard library for simplicity.

The **image library** is Pillow ten point two, which is the de facto standard for image manipulation in Python. Pillow is used to save and load the JPEG encoded face photograph that is stored alongside the face embedding inside each voter record.

The **numerical library** is NumPy one point twenty six, which is used throughout the project for efficient vectorised computations on the face embedding. The distance between two embeddings is computed as a NumPy linear algebra norm, which is several orders of magnitude faster than a naive Python loop over the one hundred and twenty eight components.

The **standard library** is used for a large number of smaller utilities, including `hashlib` for SHA two hundred and fifty six, `json` for serialisation of fingerprint minutiae and vote payloads, `uuid` for the generation of unique vote identifiers, `datetime` for timestamps and `os` for file system operations.

## 5.3 Software Description

This section briefly describes the role that each major software component plays inside the finished application.

### 5.3.1 Python

Python is the primary programming language of the project. It was chosen because it offers a very fast development cycle, a rich ecosystem of scientific and security libraries, and a gentle learning curve for student developers. The entire application, including the graphical user interface, the database access layer, the cryptographic primitives, the computer vision pipeline, the fingerprint driver and the blockchain ledger, is written in Python. There is no C or C++ code in the project itself, although some of the libraries on which it depends, such as OpenCV and dlib, are written in C++ and exposed to Python through thin binding layers.

### 5.3.2 Tkinter

Tkinter is the graphical user interface library of the project. It is built on top of the Tcl/Tk toolkit, which has been in continuous development since the early nineteen nineties and which remains one of the most widely used cross platform graphical user interface toolkits in the world. The project uses the classic Tkinter widgets such as `Frame`, `Label`, `Entry`, `Button` and `Canvas`, together with a custom theme module named `gui/theme.py` that centralises the colour palette, the font choices and the padding constants. The end result is a clean, high contrast user interface that looks professional on Windows eleven while remaining lightweight enough to run on older hardware.

### 5.3.3 SQLite

SQLite is the database engine of the project. It is embedded directly into the application as a single C library that exposes a standard SQL interface, and it stores the entire database as a single file on the local disk. The project opens the database in Write Ahead Logging mode for improved crash resilience and enables foreign key enforcement so that the relationships between the `voters`, `votes`, `candidates`, `booths`, `officers`, `audit_logs` and `blockchain_blocks` tables are always consistent. SQLite was chosen because it is already part of the Python standard library, because it does not require a separate server process, and because it is the most widely tested database engine in the world.

### 5.3.4 OpenCV

OpenCV, short for Open Source Computer Vision Library, is used for everything that involves handling a digital image or a video frame. It provides the `VideoCapture` class that reads frames from the laptop webcam, the `CascadeClassifier` that detects faces in each frame using the classic Haar features, the `cvtColor` function that converts frames between colour spaces, the `resize` function that rescales frames to a canonical size, and the `FaceRecognizerSF` class that implements the SFace deep neural network face recogniser as a fall back for the dlib based pipeline. OpenCV is released under a permissive Apache licence and is available for Windows, Linux and macOS.

### 5.3.5 dlib and face_recognition

The `face_recognition` library is a high level Python wrapper around the dlib machine learning toolkit. It provides a one line function call to detect a face in an image, a one line function call to compute the one hundred and twenty eight dimensional embedding of an aligned face and a one line function call to compare two embeddings against each other. Internally the library uses a Histogram of Oriented Gradients detector followed by an ensemble of regression trees for landmark detection and a ResNet derived convolutional neural network for the final embedding. The network is pre trained on a very large dataset and achieves over ninety nine percent accuracy on the Labelled Faces in the Wild benchmark. The `face_recognition` library is released under an MIT licence.

### 5.3.6 pyfingerprint

The `pyfingerprint` library is a pure Python implementation of the ZhianTec protocol used by the R307 optical fingerprint sensor. It provides methods for initial handshake, for capturing a fingerprint image, for converting that image to a characteristics buffer, for creating a template from two buffers, for storing the template at a given position inside the sensor's on board flash memory and for searching the template database against a live image. All the heavy work of image processing and matching happens inside the sensor, so the host computer only sees position identifiers and confidence scores and never sees a raw fingerprint image. The project wraps the library inside a thin `R307Sensor` class that adds auto detection of the USB COM port, a Windows specific workaround for a known double open bug and a set of convenience methods for enrolment and search.

### 5.3.7 cryptography

The `cryptography` library is the de facto standard for modern cryptographic operations in Python. It provides a high level recipe called Fernet which implements authenticated encryption using the Advanced Encryption Standard with a one hundred and twenty eight bit block size and a two hundred and fifty six bit total key. Every Fernet token contains a version byte, a sixty four bit timestamp, a one hundred and twenty eight bit initialisation vector, the ciphertext itself and a final HMAC SHA two hundred and fifty six tag that guarantees both confidentiality and integrity of the encrypted data. The project uses Fernet to encrypt the biometric face embedding and the biometric fingerprint template before they are written into the `voters` table.

### 5.3.8 Blockchain Module

The blockchain ledger is not provided by any external library. It is implemented directly in application code as a small module that inserts a new row into the `blockchain_blocks` table for every successfully cast vote. Each row contains the block index, the current timestamp, the SHA two hundred and fifty six hash of the vote record, the hash of the previous block, a proof of work nonce and the booth identifier. The module uses only the `hashlib` and `json` modules from the Python standard library, so it has no external dependencies and can be audited end to end by anyone who reads the source code. This design choice was made deliberately, because depending on a heavyweight external blockchain platform such as Ethereum or Hyperledger Fabric would have contradicted the offline first and cost effective goals of the project.

### 5.3.9 NumPy and Pillow

NumPy provides the efficient multi dimensional array data structure on which all the computer vision and face recognition operations of the project are built. It is used in particular to compute the Euclidean distance between two face embeddings, which is the primary similarity metric of the face matcher. Pillow is used to load, save and resize the JPEG encoded face photograph that is stored alongside the embedding inside each voter record. Both libraries are mature, well documented and released under permissive licences.

### 5.3.10 Standard Library Utilities

A number of smaller utilities from the Python standard library are used throughout the project. The `hashlib` module provides the SHA two hundred and fifty six hash function on which the blockchain ledger, the audit log and the vote hash all rely. The `json` module is used to serialise fingerprint minutiae and vote payloads before they are hashed, so that the serialised byte stream is reproducible across operating systems. The `uuid` module generates the unique identifier of every cast vote. The `datetime` module provides the timestamp on every database insert. And the `os` module is used for portable file system operations such as the creation of the data directory and the loading of the master encryption key.
