import copy
import os
import tempfile
from assignment2.chain import new_chain, send, create_block, records, block_hash, register
from blockchain.merkle import merkle_root
from assignment2.verify import find_error
from assignment2.wallet import get_account, private_key, public_key, save_json, read_json
from assignment2.myrsa import encrypt, decrypt
from assignment2.mysign import sign, verify

temporary = tempfile.TemporaryDirectory()
folder = temporary.name
wallet = os.path.join(folder, "wallet.json")
victor = get_account(wallet, "Victor")
alice = get_account(wallet, "Alice")
bob = get_account(wallet, "Bob")
def start():
    state = new_chain(os.path.join(folder, "chain.json"), victor, "Victor")
    for name in ("Alice", "Bob"):
        register(state, name, wallet)
    create_block(state, wallet)
    return state
def reseal(block, validator=None):
    """Rebuild a test block using our temporary keys."""
    if validator is not None:
        block["validator"] = validator
    block["merkle_root"] = merkle_root(records(block["transactions"]))
    block["hash"] = block_hash(block)
    key = private_key(wallet, block["validator"])
    block["signature"] = sign(block["hash"], key)
def attacks():
    state = start()
    send(state, wallet, "transfer", alice, bob, 30)
    create_block(state, wallet)
    original = os.path.join(folder, "confirmed.json")
    save_json(original, state)
    results = []
    for name in ("changed amount", "double spend", "forged signature", "wrong validator"):
        bad = read_json(original, None)
        block = bad["blocks"][-1]
        tx = block["transactions"][1]  
        validator = None
        if name == "changed amount":
            tx["outputs"][0]["amount"] = 90
        elif name == "double spend":
            block["transactions"].append(copy.deepcopy(tx))
        elif name == "forged signature":
            tx["inputs"][0]["signature"] += 1
        elif name == "wrong validator":
            validator = alice
        reseal(block, validator)
        copy_path = os.path.join(folder, name.replace(" ", "_") + ".json")
        save_json(copy_path, bad)
        saved = read_json(copy_path, None)
        error = find_error(saved["blocks"])
        print(f"{name:17} -> {error}")
        results.append(error)
    return results
def crypto_demo():
    message = "Hello Bob"
    encrypted = encrypt(message, public_key(bob))
    restored = decrypt(encrypted, private_key(wallet, bob))
    print("RSA round trip:", restored, " | Text matches:", restored == message)
    other_text = decrypt(encrypted, private_key(wallet, alice))
    print("Wrong key restores text:", other_text == message)
    signature = sign(message, private_key(wallet, alice))
    print("Valid signature:", verify(message, signature, public_key(alice)))
    print("Changed message:", verify("Hello Alice", signature, public_key(alice)))
    print("Other public key:", verify(message, signature, public_key(bob)))
def experiment(total=100):
    state = start()
    send(state, wallet, "stake", alice, alice, 30)
    send(state, wallet, "stake", bob, bob, 20)
    create_block(state, wallet)
    print(f"Proof of Stake experiment: {total} blocks")
    wins = {victor: 0, alice: 0, bob: 0}
    for _ in range(total):
        block = create_block(state, wallet)
        validator = block["validator"]
        wins[validator] += 1
    validators = [("Victor", victor, 50), ("Alice", alice, 30), ("Bob", bob, 20)]
    for name, address, stake in validators:
        count = wins[address]
        percent = count * 100 / total
        print(f"{name:7} stake {stake}%   blocks {count:3}/{total} ({percent:.1f}%)")
    print(find_error(state["blocks"]) or "Blockchain is valid")
if __name__ == "__main__":
    attacks()
    crypto_demo()
    experiment()
