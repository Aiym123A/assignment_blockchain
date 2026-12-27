import unittest
import tempfile
from pathlib import Path
from copy import deepcopy

from assignment2 import chain, transaction, wallet
from assignment2.myrsa import generate_keys, encrypt, decrypt, mod_pow, is_prime
from assignment2.mysign import sign, verify
from assignment2.verify import find_error
from blockchain.merkle import merkle_root, merkle_proof, verify_proof
from client import balance
class TestRSA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public, cls.private = generate_keys()
        cls.other_public, cls.other_private = generate_keys()
    def test_mod_pow(self):
        self.assertEqual(mod_pow(2, 5, 13), 6)
    def test_prime(self):
        self.assertTrue(is_prime(17))
        self.assertFalse(is_prime(21))
    def test_key_size(self):
        self.assertEqual(self.public[1].bit_length(), 512)
    def test_encryption(self):
        message = "Hello Bob"
        encrypted = encrypt(message, self.public)
        self.assertEqual(decrypt(encrypted, self.private), message)
    def test_long_message(self):
        message = "Hello Bob " * 20
        encrypted = encrypt(message, self.public)
        self.assertEqual(decrypt(encrypted, self.private), message)
    def test_wrong_key(self):
        encrypted = encrypt("Hello", self.public)
        self.assertNotEqual(decrypt(encrypted, self.other_private), "Hello")
    def test_signature(self):
        signature = sign("Hello", self.private)
        self.assertTrue(verify("Hello", signature, self.public))
    def test_changed_message(self):
        signature = sign("Hello", self.private)
        self.assertFalse(verify("Changed", signature, self.public))
    def test_wrong_public_key(self):
        signature = sign("Hello", self.private)
        self.assertFalse(verify("Hello", signature, self.other_public))
class TestBlockchain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.keys = Path(cls.temp.name) / "wallet.json"
        cls.path = Path(cls.temp.name) / "chain.json"
        cls.victor = wallet.get_account(cls.keys, "Victor")
        cls.alice = wallet.get_account(cls.keys, "Alice")
        cls.bob = wallet.get_account(cls.keys, "Bob")
    def setUp(self):
        self.state = chain.new_chain(
            self.path, self.victor, "Victor"
        )
        chain.register(self.state, "Alice", self.keys)
        chain.register(self.state, "Bob", self.keys)
        chain.create_block(self.state, self.keys)
    def send(self, amount=30):
        return chain.send(
            self.state, self.keys, "transfer",
            self.alice, self.bob, amount, "for lunch"
        )
    def confirm(self):
        return chain.create_block(self.state, self.keys)
    def reseal(self, block):
        rows = chain.records(block["transactions"])
        block["merkle_root"] = merkle_root(rows)
        block["hash"] = chain.block_hash(block)
        key = wallet.private_key(self.keys, block["validator"])
        block["signature"] = sign(block["hash"], key)
    def test_wallet_saved(self):
        address = wallet.get_account(self.keys, "Alice")
        self.assertEqual(address, self.alice)
    def test_unique_addresses(self):
        self.assertNotEqual(self.alice, self.bob)
    def test_private_key(self):
        key = wallet.private_key(self.keys, self.alice)
        self.assertIsNotNone(key)
    def test_genesis(self):
        block = self.state["blocks"][0]
        coin = block["transactions"][0]["outputs"][0]
        self.assertEqual(coin["amount"], 50)
        self.assertTrue(coin["locked"])
    def test_faucet(self):
        self.assertEqual(balance(self.state, self.alice)[0], 100)
        self.assertEqual(balance(self.state, self.bob)[0], 100)
    def test_reward(self):
        self.assertEqual(balance(self.state, self.victor)[0], 60)
    def test_transfer_pending(self):
        self.assertIsNone(self.send())
        self.assertEqual(len(self.state["pending"]), 1)
    def test_transfer_confirmed(self):
        self.assertIsNone(self.send())
        self.confirm()
        self.assertEqual(balance(self.state, self.alice)[0], 70)
        self.assertEqual(balance(self.state, self.bob)[0], 130)
    def test_insufficient_balance(self):
        self.assertIsNotNone(self.send(500))
    def test_invalid_amount(self):
        self.assertIsNotNone(self.send(0))
        self.assertIsNotNone(self.send(-10))
    def test_reserved_balance(self):
        self.assertIsNone(self.send())
        self.assertEqual(
            balance(self.state, self.alice),
            (100, 0, 100, 0)
        )
    def test_double_spending(self):
        self.assertIsNone(self.send())
        self.assertIsNotNone(self.send())
    def test_stake(self):
        error = chain.send(
            self.state, self.keys, "stake",
            self.alice, self.alice, 40
        )
        self.assertIsNone(error)
        self.confirm()
        self.assertEqual(balance(self.state, self.alice)[3], 40)
    def test_unstake(self):
        error = chain.send(
            self.state, self.keys, "stake",
            self.alice, self.alice, 40
        )
        self.assertIsNone(error)
        self.confirm()
        error = chain.send(
            self.state, self.keys, "unstake",
            self.alice, self.alice, 20
        )
        self.assertIsNone(error)
        self.confirm()
        self.assertEqual(balance(self.state, self.alice)[3], 20)
    def test_validator_selection(self):
        stakes = {"Alice": 50, "Bob": 30, "Victor": 20}
        first = chain.choose_validator("0" * 64, 1, stakes)
        second = chain.choose_validator("0" * 64, 1, stakes)
        self.assertIn(first, stakes)
        self.assertEqual(first, second)
    def test_valid_chain(self):
        self.assertIsNone(find_error(self.state["blocks"]))
    def test_changed_amount(self):
        self.assertIsNone(self.send())
        self.confirm()
        blocks = deepcopy(self.state["blocks"])
        block = blocks[-1]
        block["transactions"][1]["outputs"][0]["amount"] = 90
        self.reseal(block)
        self.assertIn("wrong transaction id", find_error(blocks))
    def test_forged_signature(self):
        self.assertIsNone(self.send())
        self.confirm()
        blocks = deepcopy(self.state["blocks"])
        block = blocks[-1]
        block["transactions"][1]["inputs"][0]["signature"] += 1
        self.reseal(block)
        self.assertIn("wrong signature", find_error(blocks))
    def test_wrong_validator(self):
        self.assertIsNone(self.send())
        self.confirm()
        blocks = deepcopy(self.state["blocks"])
        block = blocks[-1]
        block["validator"] = self.alice
        self.reseal(block)
        self.assertIn("wrong validator", find_error(blocks))
    def test_merkle_proof(self):
        block = self.state["blocks"][-1]
        rows = chain.records(block["transactions"])
        proof = merkle_proof(rows, 1)
        self.assertTrue(
            verify_proof(rows[1], proof, block["merkle_root"])
        )
if __name__ == "__main__":
    unittest.main()