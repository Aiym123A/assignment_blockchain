import unittest
from myhash import sha256,bit_difference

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

if __name__=="__main__":
    unittest.main()
    