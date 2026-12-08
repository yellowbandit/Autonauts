"""Stage 1 forestry: chop 3 trees (rock), then dig 3 soil (stick)."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")


def chop_trees(n):
    start = a.count("TreeStump")
    for i in range(n * 3):
        if a.count("TreeStump") - start >= n:
            return True
        trees = [t for t in a.near("TreePine", 80) if a.onscreen(*a.screen(t["wx"], t["wz"]), 10)]
        if not trees:
            a.walk(a.state()["wx"] + 20, a.state()["wz"])
            continue
        t = trees[0]
        sx, sy = a.screen(t["wx"], t["wz"])
        a.click_at(sx, sy)
        for _ in range(14):
            time.sleep(0.7)
            if a.state()["state"] == "None":
                break
        st = a.state()
        print(f"  chop: state={st['state']:9s} stumps={a.count('TreeStump')} hands={st['hands']}")
    return a.count("TreeStump") - start >= n


print(f"stumps at start: {a.count('TreeStump')}")
print("chop 3:", chop_trees(3))

# dig soil with a stick
st = a.state()
if st["hands"]:
    a.drop_at()
    time.sleep(1.2)
s = a.pick_near("Stick", 400.0)
print("stick:", None if s is None else f"uid={s['uid']}")
print("hands:", a.state()["hands"])
for i in range(3):
    a.click_at(960, 620)
    time.sleep(0.4)
    digs = 0
    for _ in range(12):
        time.sleep(0.7)
        if a.state()["state"] == "None":
            break
        digs += 1
    print(f"  dig {i + 1}: state={a.state()['state']} worked={digs}")
a.save("shots/95_forest.jpg")
a.close()
