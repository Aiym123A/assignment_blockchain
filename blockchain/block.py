from myhash import sha256

difficulty_prefix="00"
reward=50
genesis_prev_hash="0"*64
genesis_message="Genesis:blockchain started"

def header_text(block):
    return "{}|{}|{}|{}|{}|{}".format(block["number"],block["time"],block["prev_hash"],block["merkle_root"],block["miner"],block["nonce"],)
def block_hash(block):
    return sha256(header_text(block))
def reward_record(miner):
    return "reward -> {}: {}".format(miner,reward)