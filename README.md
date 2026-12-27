# Assignment 2
## Project Description

This project extends Assignment 1 by implementing RSA encryption,digital signatures, wallets, UTXO transactions, Proof of Stake,blockchain verification and a console interface.SHA-256 and Merkle trees are reused from Assignment 1.

## Project Structure
```
assignment_blockchain/
├── myhash/
├── blockchain/
├── teests/
├── assignment2/
│   ├── myrsa/
│   │   ├── __init__.py
│   │   └── rsa.py
│   ├── mysign/
│   │   ├── __init__.py
│   │   └── signature.py
│   ├── teests/
│   │   ├── __init__.py
│   │   └── test_a2.py
│   ├── __init__.py
│   ├── __main__.py
│   ├── wallet.py
│   ├── transaction.py
│   ├── chain.py
│   ├── verify.py
│   ├── demo.py
│   └── .gitignore
├── avalanche.py
├── client.py
├── .gitignore
└── README.md
```

## Implemented Tasks
Task 1 - RSA encryption and decryption
Task 2 - Digital signatures
Task 3 - Wallets and account addresses
Task 4 - Transactions and UTXO
Task 5 - Block creation and Proof of Stake
Task 6 - Blockchain verification
Task 7 - Console interface and blockchain explorer

## Requirements
- Python 3.12
- No external Python packages are required.

## How to Run
Run from the project directory:
```bash
python3 -m assignment2
```

Alternatively:
```bash
python3 client.py
```
To demonstrate two clients, open two terminals and run the same command in both:

```bash
python3 client.py assignment2/data/practice.json assignment2/data/practice_wallet.json
```
Both clients use the same blockchain and wallet files.

## Console Menu
| Option | Description |
|--------|-------------|
| 1 | Create account |
| 2 | Balances |
| 3 | Send |
| 4 | Stake |
| 5 | Unstake |
| 6 | Create block |
| 7 | Verify |
| 8 | Show blocks |
| 9 | Find transaction |
| 10 | Account history |
| 11 | Merkle proof |
| 12 | Pending transactions |
| 13 | Inbox |
| 0 | Exit |

## Algorithms
### RSA
RSA uses public and private keys for encryption and decryption.The key size is 512 bits.

### Digital Signatures
Transactions are signed using the sender's private key.The signature is verified using the corresponding public key.

### UTXO
Transactions spend unspent outputs and create new outputs.The system checks balances, signatures and prevents double spending.

### Proof of Stake
Validators are selected according to their locked coins.
- Genesis stake: 50 coins
- New account balance after confirmation: 100 coins
- Validator reward: 10 coins

### Blockchain Verification
The verification process checks block hashes, previous hashes,Merkle roots, transaction signatures, validators, double spending and the total number of coins.

## Testing
Run Assignment 2 tests:
```bash
python3 -m unittest assignment2.teests.test_a2 -v
```

Run all tests:
```bash
python3 -m unittest discover -v
```

Test results:
- Assignment 1: 14 tests passed.
- Assignment 2: 29 tests passed.
- Total: 43 tests passed.

## Demonstration
```bash
python3 -m assignment2.demo
```

The demonstration includes:
- Modified transaction amount
- Double spending
- Forged signature
- Incorrect validator
- RSA encryption and digital signatures
- Proof of Stake experiment with 100 blocks

## Limitations
- Local JSON storage instead of a peer-to-peer network.
- Educational RSA implementation.
- Public transaction notes.
- No file locking for concurrent writes.
- Private keys are stored locally and must not be published.

## Authorship and Tool Usage
Student: Aiym Zhumagazina
Programming language: Python
Development environment: Visual Studio Code

## Disclaimer
This project is intended for educational purposes only.It must not be used for real money, financial transactions or sensitive data.