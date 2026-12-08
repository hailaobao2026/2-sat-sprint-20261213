"""Fast 2-SAT solver (Python 3.13, standard library only).

Decides a batch of 2-SAT instances: implication graph + iterative
Tarjan strongly-connected components (no recursion: implication chains
can run 2000+ literals deep, past Python's default recursion limit).
The Tarjan loop hoists the top frame's adjacency list and length and
keeps the next-neighbour index in an array, so the hot loop does no
list lookups or len() calls per edge. A component that holds both a
literal and its negation ends the run early with UNSAT.

Input / output (as the grader runs it):
  reads  /input/<id>.in   (the only file in /input)
  writes /output/<id>.out (one line per instance: SAT or UNSAT)
Falls back to stdin/stdout when /input holds no case file, so the
listing's sample check (`python3 main.py < sample.txt`) works too.

Input format: first line T (1..64). Each instance: a line `N M`
(1 <= N <= 2000 variables, 1 <= M <= 12000 clauses), then M lines
`a b` meaning the clause (literal a OR literal b); a negative literal
is the negation of its variable.
"""
import os
import sys


def _is_sat(g, nn):
    """True when the implication graph g (nn nodes) has no variable
    sharing a strongly connected component with its negation."""
    index = [-1] * nn
    low = [0] * nn
    itidx = [0] * nn
    onstack = bytearray(nn)
    comp = [-1] * nn
    scc = []
    idx = 0
    ncomp = 0
    for s in range(nn):
        if index[s] != -1:
            continue
        work = [s]
        index[s] = low[s] = idx
        idx += 1
        scc.append(s)
        onstack[s] = 1
        gv = g[s]
        gl = len(gv)
        while work:
            v = work[-1]
            i = itidx[v]
            if i < gl:
                itidx[v] = i + 1
                w = gv[i]
                iw = index[w]
                if iw == -1:
                    index[w] = low[w] = idx
                    idx += 1
                    scc.append(w)
                    onstack[w] = 1
                    work.append(w)
                    gv = g[w]
                    gl = len(gv)
                elif onstack[w] and iw < low[v]:
                    low[v] = iw
            else:
                work.pop()
                if work:
                    p = work[-1]
                    if low[v] < low[p]:
                        low[p] = low[v]
                    gv = g[p]
                    gl = len(gv)
                if low[v] == index[v]:
                    while True:
                        w = scc.pop()
                        onstack[w] = 0
                        comp[w] = ncomp
                        if comp[w ^ 1] == ncomp:
                            return False
                        if w == v:
                            break
                    ncomp += 1
    return True


def _solve_batch(nums):
    """nums: flat list of ints from the input. Returns the answer lines."""
    if not nums:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        nn = 2 * n
        g = [[] for _ in range(nn)]
        for _ in range(m):
            a = nums[pos]
            b = nums[pos + 1]
            pos += 2
            if a > 0:
                an = (a - 1) * 2 + 1
            else:
                an = (-a - 1) * 2
            if b > 0:
                bn = (b - 1) * 2 + 1
            else:
                bn = (-b - 1) * 2
            g[an ^ 1].append(bn)
            g[bn ^ 1].append(an)
        out.append("SAT" if _is_sat(g, nn) else "UNSAT")
    return out


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    files = [nm for nm in names if nm.endswith(".in")] or names
    if files:
        fname = files[0]
        cid = fname.rsplit(".", 1)[0]
        with open("/input/" + fname, "rb") as f:
            data = f.read()
        out = _solve_batch(list(map(int, data.split())))
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        with open("/output/" + cid + ".out", "w") as f:
            f.write("\n".join(out) + "\n")
    else:
        data = sys.stdin.buffer.read()
        out = _solve_batch(list(map(int, data.split())))
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
