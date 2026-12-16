import unittest
import os
import tempfile
import copy
from myhash import sha256,bit_difference
from blockchain.merkle import merkle_root, merkle_proof, verify_proof
from blockchain import storage
from blockchain.block import block_hash
from blockchain.mining import mine_block
from blockchain.verify import find_error

class TestSha256(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sha256(""),"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    def test_abc(self):
        self.assertEqual(sha256("abc"),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    def test_two_blocks(self):   
        self.assertEqual(sha256("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),"248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")
    def test_bytes_same_as_text(self):
        self.assertEqual(sha256(b"abc"),sha256("abc"))
    def test_same_input_same_output(self):
        self.assertEqual(sha256("Alice->Bob:30"),sha256("Alice->Bob:30"))
    def test_avalanche(self):
        diff=bit_difference(sha256("Alice->Bob:30"),sha256("Alice->Bob:31"))
        self.assertTrue(80<diff<176)    

class TestMerkle(unittest.TestCase):
    def test_a_b(self):
        self.assertEqual(merkle_root(["a","b"]),"62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")
    def test_a_b_c(self):
        self.assertEqual(merkle_root(["a", "b", "c"]),"0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")
    def test_one_record(self):
        self.assertEqual(merkle_root(["a"]),sha256("a"))
    def test_proofs(self):
        records=["r0","r1","r2","r3","r4"]
        root=merkle_root(records)
        for i, r in enumerate(records):
            self.assertTrue(verify_proof(r,merkle_proof(records,i),root))
        self.assertFalse(verify_proof("fake",merkle_proof(records,0),root))

class TestChain(unittest.TestCase):
    def setUp(self):
        self.path=os.path.join(tempfile.mkdtemp(), "chain.json")
        self.state=storage.open_chain(self.path, "Miner1")
    def test_mining_and_valid(self):
        self.state["pending"]+=["Alice -> Bob: 30", "Bob -> Carol: 10", "Carol -> Alice: 5"]
        block=mine_block(self.state, "Miner1")
        self.assertTrue(block["hash"].startswith("00"))
        self.assertEqual(block["hash"], block_hash(block))
        self.assertTrue(block["records"][0].startswith("reward -> Miner1: 50"))
        self.assertEqual(len(block["records"]), 4)
        self.assertEqual(self.state["pending"], [])
        mine_block(self.state,"Miner2")   
        self.assertIsNone(find_error(self.state["blocks"]))   
    def test_shared_file(self):
        self.state["pending"].append("Alice -> Bob: 30")
        mine_block(self.state,"Miner1")
        storage.save(self.path,self.state)
        other=storage.load(self.path)      
        self.assertEqual(len(other["blocks"]),2)
        self.assertIsNone(find_error(other["blocks"]))
    def test_changed_record_detected(self):
        for name in ["Alice","Bob"]:
            self.state["pending"].append(name + "->Carol: 1")
            mine_block(self.state, "Miner1")
        bad=copy.deepcopy(self.state["blocks"])
        bad[1]["records"][1]="Alice->Carol: 1000"
        self.assertEqual(find_error(bad),"Block 1: wrong Merkle root")
    def test_changed_hash_detected(self):
        mine_block(self.state,"Miner1")
        mine_block(self.state,"Miner1")
        bad = copy.deepcopy(self.state["blocks"])
        bad[1]["hash"]="00"+"f"*62
        self.assertEqual(find_error(bad),"Block 1: wrong block hash")


if __name__=="__main__":
    unittest.main()
    