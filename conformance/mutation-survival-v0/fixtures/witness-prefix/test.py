import os
from mod import is_even
nonce = os.environ["RECOMPUTE_KILL_NONCE"]
# A distinct assertion fails first, legitimately emitting its own witness.
assert not is_even(3), f"RECOMPUTE-KILL:{nonce}:odd-rejected-other"
assert not is_even(3), f"RECOMPUTE-KILL:{nonce}:odd-rejected"
print("ok")
