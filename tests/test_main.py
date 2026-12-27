import itertools, random, subprocess, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import solve_one

def brute(U, masks):
    full = (1 << U) - 1
    for r in range(len(masks) + 1):
        for combo in itertools.combinations(masks, r):
            u = 0
            for m in combo: u |= m
            if u == full: return r
    return -1

def test_sample():
    inp = "2\n5 4\n3 0 1 2\n2 2 3\n2 3 4\n3 0 2 4\n4 3\n2 0 1\n2 1 2\n1 0\n"
    # note: second case elements {0,1,2} only, element 3 uncovered -> -1
    r = subprocess.run([sys.executable, "main.py"], input=inp,
                       capture_output=True, text=True,
                       cwd=os.path.join(os.path.dirname(__file__), ".."))
    assert r.stdout.split() == ["2", "-1"], r.stdout

def test_random_vs_brute():
    rng = random.Random(42)
    for _ in range(400):
        U = rng.randint(1, 12); M = rng.randint(1, 14)
        masks = []
        for _ in range(M):
            m = 0
            for e in range(U):
                if rng.random() < 0.35: m |= 1 << e
            masks.append(m)
        assert solve_one(U, masks) == brute(U, masks), (U, masks)

def test_edges():
    assert solve_one(1, [1]) == 1
    assert solve_one(3, [0b011, 0b110]) == 2
    assert solve_one(3, [0b011]) == -1
    assert solve_one(40, [(1 << 40) - 1]) == 1
    # disjoint pairs: need all 20
    assert solve_one(40, [0b11 << (2 * i) for i in range(20)]) == 20
    # essential sets: element 0 only in set0, then element 2 only in set1
    assert solve_one(4, [0b0011, 0b1100, 0b1010]) == 2
    assert solve_one(5, [0b00001, 0b00110, 0b11000, 0b10101]) == 3

if __name__ == "__main__":
    test_sample(); test_random_vs_brute(); test_edges()
    print("all tests passed")
