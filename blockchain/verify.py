from .block import difficulty_prefix,genesis_prev_hash,block_hash
from .merkle import merkle_root
def find_error(blocks):
    if not blocks:
        return "Block 0: chain is empty"
    for i,b in enumerate(blocks):
        prev=genesis_prev_hash if i==0 else blocks[i-1]["hash"]
        if b["number"]!=i:
            return f"Block {i}: wrong block number"
        if b["prev_hash"]!=prev:
            return f"Block {i}: wrong previous block hash"
        if not b["records"] or merkle_root(b["records"])!=b["merkle_root"]:
            return f"Block {i}: wrong Merkle root"
        if block_hash(b)!=b["hash"]:
            return f"Block {i}: wrong block hash"
        if i>0 and not b["hash"].startswith(difficulty_prefix):
            return f"Block {i}: hash does not start with {difficulty_prefix}"
    return None
def verify_message(blocks):
    return (find_error(blocks) or "Blockchain is valid")