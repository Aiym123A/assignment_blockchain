# Assignment 1 — Blockchain
Aiym Zhumagazina,SE-2523

Task 1 - SHA-256: The SHA-256 function converts input data into a 256-bit hash.Padding is added to divide the data into 64-byte blocks.Each block is processed through 64 rounds of bitwise operations.The Avalanche Effect experiment showed that changing one character affected 122–138 out of 256 bits.

Task 2 - Merkle Tree: Each record is hashed to create the leaves of the Merkle tree.The next_level function combines and hashes pairs until only one hash remains, called the Merkle Root. If the number of hashes is odd, the last hash is duplicated. The verify_proof function checks whether a record belongs to a block using neighbouring hashes without recalculating the entire tree.

Task 3 - Block Structure and Storage: The block hash is calculated from its header, which includes the Merkle Root representing the records. The Genesis Block has number 0 and a previous hash consisting of 64 zeros. Each subsequent block stores the hash of the previous block, connecting the blockchain. All blocks and pending records are stored in a shared JSON file.

Task 4 - Mining: The mine_block function creates a new block containing pending records and a mining reward of 50 units. The nonce increases by one until the block hash starts with 00. This process is called Proof of Work and requires computational effort. Once the block is mined, it is added to the blockchain, and the pending list is cleared.

Task 5 - Verification: The find_error function checks block numbers, previous hashes, Merkle Roots, block hashes and Proof of Work, except for the Genesis Block's mining difficulty. Changing a record causes a mismatch in the Merkle Root.The program identifies the first invalid block and returns the reason for the error.If all checks pass, it displays "Blockchain is valid".

Task 6 - Console Client: The console client allows users to add records, mine blocks, verify the blockchain and view block details. Two clients use the same JSON file and reload it before each command.To check a record, the user selects a block number and a record number.The check_proof function generates a Merkle Proof, displays neighbouring hashes and verifies whether the record belongs to the selected block.
