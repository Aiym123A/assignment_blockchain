# Assignment 1
# Project Description:
This project is a simplified blockchain implemented in Python. It demonstrates cryptographic hashing, Merkle trees,block structure,Proof of Work,blockchain verification and interaction between two clients using a shared JSON file.

# Project Structure
assignment_blockchain/
├── myhash/
│   ├── __init__.py
│   └── sha256.py
├── blockchain/
│   ├── __init__.py
│   ├── merkle.py
│   ├── block.py
│   ├── storage.py
│   ├── mining.py
│   └── verify.py
├── teests/
│   ├── __init__.py
│   └── test_all.py
├── avalanche.py
├── client.py
├── .gitignore
└── README.md

# Implemented Tasks
Task 1 - SHA-256 hash function and avalanche effect 
Task 2 - Merkle tree, Merkle root, and Merkle proof 
Task 3 - Block structure, genesis block, and JSON storage 
Task 4 - Mining using Proof of Work 
Task 5 - Blockchain verification and detection of modified data 
Task 6 - Console interface and shared blockchain file 

# Requirements
- Python 3.12
- No external Python packages are required.

# How to Run
Run the following command from the project directory:
python3 client.py Miner1 chain.json

To start a second client, open another terminal and run:
python3 client.py Miner2 chain.json

Both clients use the same JSON file. Changes saved by one client can be read by the other.

# Console Menu
Option | Description 
1 - Add a record 
2 - Show waiting records 
3 - Mine a new block 
4 - Verify the blockchain 
5 - Show blocks and block details 
6 - Check a record with a Merkle proof 
0 - Exit 

# Algorithms
# SHA-256
The hash function accepts text or bytes and returns a 256-bit hash represented as a 64-character hexadecimal string.

### Merkle Tree
Each record is hashed to create a leaf. Neighbouring hashes are concatenated and hashed until a single Merkle root is obtained. If a level contains an odd number of hashes, the last hash is duplicated.

### Proof of Work
The mining process starts with a nonce of zero and increments it until the block hash begins with `00`.
The miner receives a reward of 50 units. All waiting records are included in the new block.

### Blockchain Verification
The verification process checks:
- Block numbers
- Previous block hashes
- Merkle roots
- Block hashes
- Proof of Work, except for the genesis block
If an error is detected, the program displays the number of the damaged block and the reason.

## Testing
Run all unit tests:
python3 -m unittest teests.test_all -v

The project contains 14 unit tests covering SHA-256, Merkle trees, mining, shared storage, and blockchain verification.
All 14 tests passed.

To demonstrate the avalanche effect, run:
python3 avalanche.py

## Limitations
- The blockchain uses a local JSON file instead of a real peer-to-peer network.
- Mining difficulty is fixed.
- Records are stored as plain text.
- Digital signatures, wallets, and balance validation are not implemented.
- Concurrent file writes are not protected by file locking.

## Authorship and Tool Usage
Student: Aiym Zhumagazina
Programming language: Python
Development environment: Visual Studio Code
AI-assisted files and code contributions: None.
Merkle tree implementation authorship: Aiym Zhumagazina

## Disclaimer
This project is intended for educational purposes only.It has not been professionally audited and must not be used for real money,financial transactions, or sensitive data.