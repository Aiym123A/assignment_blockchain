import random
rnd = random.SystemRandom()
def mod_pow(base, exp, mod):
    result = 1
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp = exp // 2
    return result
def mod_inverse(a, m):
    old_r, r = a, m
    old_x, x = 1, 0
    while r != 0:
        quotient = old_r // r
        next_r = old_r - quotient * r
        next_x = old_x - quotient * x
        old_r, r = r, next_r
        old_x, x = x, next_x
    if old_r != 1:
        return None
    return old_x % m
def is_prime(n):
    if n in (2, 3):
        return True
    if n < 2 or n % 2 == 0:
        return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d = d // 2
        s += 1
    for _ in range(40):
        base = rnd.randrange(2, n - 1)
        x = mod_pow(base, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        if x != n - 1:
            return False
    return True
def random_prime(bits):
    high_bits = 3 << (bits - 2)
    while True:
        candidate = rnd.getrandbits(bits) | high_bits | 1
        if is_prime(candidate):
            return candidate
def generate_keys(bits=512):
    e = 65537
    while True:
        p = random_prime(bits // 2)
        q = random_prime(bits // 2)
        if p == q:
            continue
        n = p * q
        phi = (p - 1) * (q - 1)
        d = mod_inverse(e, phi)

        if d is not None:
            return (e, n), (d, n)
def encrypt(text, public_key):
    e, n = public_key
    data = text.encode()
    size = (n.bit_length() - 1) // 8 - 1
    encrypted = []
    for i in range(0, len(data), size):
        part = b"\x01" + data[i:i + size]
        number = int.from_bytes(part, "big")
        cipher = mod_pow(number, e, n)
        encrypted.append(cipher)
    return encrypted
def decrypt(parts, private_key):
    d, n = private_key
    data = b""
    for cipher in parts:
        number = mod_pow(cipher, d, n)
        size = (number.bit_length() + 7) // 8
        part = number.to_bytes(size, "big")
        if part[:1] != b"\x01":
            return None
        data += part[1:]
    return data.decode(errors="replace")