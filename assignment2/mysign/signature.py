from myhash import sha256
from assignment2.myrsa import mod_pow

def sign(message, private_key):
    d, n = private_key
    hash_text = sha256(message)
    hash_number = int(hash_text, 16) % n
    signature = mod_pow(hash_number, d, n)
    return signature
def verify(message, signature, public_key):
    e, n = public_key
    if type(signature) is not int:
        return False
    if signature < 0 or signature >= n:
        return False
    hash_text = sha256(message)
    expected = int(hash_text, 16) % n
    received = mod_pow(signature, e, n)
    return received == expected
