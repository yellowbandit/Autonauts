"""Extract identifier strings from a .NET assembly's #Strings heap.

Not a full metadata parser -- just enough to learn what the game calls things.
Usage: python dumptypes.py <dll> [keyword ...]
"""

import re
import sys

PATH = sys.argv[1]
KEYS = [k.lower() for k in sys.argv[2:]]

raw = open(PATH, "rb").read()

# The #Strings heap is one long run of NUL-terminated UTF-8 identifiers.
# Pull every NUL-delimited run and keep the ones that look like identifiers.
runs = raw.split(b"\x00")
ident = re.compile(rb"^[A-Za-z_][A-Za-z0-9_<>`\[\]]{2,60}$")

found = []
seen = set()
for r in runs:
    if not ident.match(r):
        continue
    s = r.decode("ascii", "ignore")
    if s in seen:
        continue
    seen.add(s)
    found.append(s)

print(f"identifiers: {len(found)}")

if KEYS:
    hits = [s for s in found if any(k in s.lower() for k in KEYS)]
else:
    hits = found

for s in sorted(hits):
    print(s)
