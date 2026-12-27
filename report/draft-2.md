# Assignment 2 — Blockchain
Aiym Zhumagazina, SE-2523

Task 1 - Asymmetric Encryption: The RSA algorithm generates public and private keys using two prime numbers selected through the Miller–Rabin test. The key size is 512 bits. Encryption converts text into numerical parts and applies modular exponentiation using the public key. Decryption restores the original message using the private key. An incorrect key does not recover the original message.

Task 2 - Digital Signature: The signature module imports SHA-256 from Assignment 1 and RSA operations from Task 1. The sign function hashes the message and creates a signature using the private key. The verify function uses the public key to check the signature. Changing the message or using an incorrect public key causes verification to fail.

Task 3 - Accounts and Wallets: Each account is created by generating an RSA key pair. The public key represents the account address, while the private key is stored in a separate wallet file. Each new account receives 100 coins through a faucet transaction after confirmation. The balance is calculated from unspent transaction outputs.

Task 4 - Transactions and UTXO: Each transaction contains inputs, outputs, type, note, timestamp and transaction ID. When Alice sends 30 coins from an output of 100 coins, two new outputs are created: 30 for Bob and 70 as change for Alice. Transactions are signed using the sender's private key. The program rejects invalid amounts, incorrect signatures and double spending.

Task 5 - Proof of Stake: Proof of Stake replaces mining with validator selection based on locked coins. The Genesis Block gives Victor 50 locked coins. Stake and unstake transactions lock and release coins. The validator is selected using the previous block hash, block number and stake distribution. The selected validator signs the block and receives 10 coins. In the 100-block experiment, Victor created 47 blocks, Alice 34 and Bob 19.

Task 6 - Full Verification: The find_error function checks block numbers, previous hashes, Merkle roots, block hashes, transaction signatures and validator selection. It reconstructs the UTXO set and checks the total coin supply. The program detects four attacks: changed amount, double spending, forged signature and incorrect validator. If an error is detected, the program displays the invalid block number and the reason.

Task 7 - Console Client and Explorer: The console client allows users to create accounts, view balances, send coins, stake, unstake, create blocks and verify the blockchain. The explorer displays block details, transactions and account history. Merkle Proof verifies whether a transaction belongs to a block. Two clients use the same JSON file and reload the blockchain state before each command.