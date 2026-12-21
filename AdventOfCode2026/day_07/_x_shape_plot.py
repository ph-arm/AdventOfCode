"""Exploration for day 7 part 2 (not executed by CI).

Looks for an X shape among the solved points: two crossing segments carrying the
most points, then plots everything to points.png. This did not give the answer;
the answer is the point named X (see part_two.py).
"""
import matplotlib.pyplot as plt
import numpy as np

from part_two import solve_positions

points = solve_positions("input.txt")

TOL = 1        # max distance from a point to a segment to count as "on" it
MIN_ON = 4     # ignore segments carrying fewer points than this

def intersect(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return x1 + t * (x2 - x1), y1 + t * (y2 - y1)

def side(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

def crosses(a, b, c, d):
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0

P = np.array(sorted(set(points.values())), dtype=float)

# every pair of points is a candidate segment; record which points lie on it
segments = []  # (i, j, set of point indexes on segment, summed distance)
for i in range(len(P)):
    d = P[i + 1:] - P[i]
    length = np.hypot(d[:, 0], d[:, 1])
    v = P - P[i]
    dist = np.abs(np.outer(d[:, 0], v[:, 1]) - np.outer(d[:, 1], v[:, 0])) / length[:, None]
    t = (np.outer(d[:, 0], v[:, 0]) + np.outer(d[:, 1], v[:, 1])) / (length ** 2)[:, None]
    on = (dist <= TOL) & (t >= 0) & (t <= 1)
    for k in np.nonzero(on.sum(1) >= MIN_ON)[0]:
        idx = np.nonzero(on[k])[0]
        segments.append((i, i + 1 + k, frozenset(idx), dist[k, idx].sum()))

# drop segments contained in a longer one on the same line
segments = [s for s in segments if not any(s[2] < o[2] for o in segments)]
print(len(segments), "segments with at least", MIN_ON, "points")

best = None
for n, s in enumerate(segments):
    for o in segments[n + 1:]:
        if not crosses(P[s[0]], P[s[1]], P[o[0]], P[o[1]]):
            continue
        score = (len(s[2] | o[2]), -(s[3] + o[3]))
        if best is None or score > best[0]:
            best = (score, s, o)

(count, _), s1, s2 = best
x_corners = [tuple(map(int, P[k])) for k in (s1[0], s1[1], s2[0], s2[1])]
x_on = sorted(tuple(map(int, P[k])) for k in s1[2] | s2[2])
x_center = intersect(*x_corners)
print("X corners:", x_corners)
print("points on X:", count)
print("X center:", x_center)

#%%
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 9))
ax.scatter(*zip(*points.values()), s=8)
ax.scatter(*zip(*x_on), s=30, c='red')
ax.plot(*zip(x_corners[0], x_corners[1]), 'r-', lw=0.8)
ax.plot(*zip(x_corners[2], x_corners[3]), 'r-', lw=0.8)
ax.scatter(*x_center, s=150, c='green', marker='x')
ax.set_aspect('equal')
plt.savefig('points.png', dpi=100)
plt.show()
