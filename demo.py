import json
from checker import review
found = review(json.load(open("data/drawing_set.json")))
print(f"{len(found)} coordination issues before permit:\n")
for f in found:
    print(f"  {f['sheet']:9} {f['issue']}")
