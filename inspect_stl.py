"""Read-only STL geometry checks. Coordinates are in model units (usually mm)."""
from jc_i18n import msg as ui_text, tr
import struct
from pathlib import Path

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

LIMIT = 1_000_000
RECORD = np.dtype([("normal", "<3f4"), ("points", "<f4", (3, 3)), ("attr", "<u2")])
THIN_LIMIT = 1000


def read_stl(path):
    path = Path(path)
    if path.stat().st_size > 220_000_000:
        raise ValueError(ui_text('檔案超過 220 MB，請先降低網格密度。'))
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else 0
    if len(data) == 84 + 50*n:
        if n > LIMIT:
            raise ValueError(ui_text('三角面超過一百萬，請先降低網格密度。'))
        tris = np.frombuffer(data, dtype=RECORD, offset=84)["points"].astype(np.float64)
    else:
        if b"\0" in data or not data.lstrip(b"\xef\xbb\xbf \t\r\n").lower().startswith(b"solid"):
            raise ValueError(ui_text('檔頭或檔案長度不符，請確認 STL 已完整匯出。'))
        # Check the facet structure, not just the number of vertex lines.
        faces = []
        phase = "solid"
        for line in data.lstrip(b"\xef\xbb\xbf").splitlines():
            fields = line.lower().split()
            if not fields:
                continue
            key = fields[0]
            if key == b"solid" and phase == "solid":
                phase = "facet"
            elif key == b"endsolid" and phase == "facet":
                phase = "solid"
            elif key == b"facet" and phase == "facet":
                phase = "outer"
            elif fields == [b"outer", b"loop"] and phase == "outer":
                phase = "vertices"
                points = []
            elif key == b"vertex" and phase == "vertices" and len(fields) == 4 and len(points) < 3:
                points.append([float(x) for x in fields[1:]])
            elif key == b"endloop" and phase == "vertices" and len(points) == 3:
                phase = "endfacet"
            elif key == b"endfacet" and phase == "endfacet":
                faces.append(points)
                if len(faces) > LIMIT:
                    raise ValueError(ui_text('三角面超過一百萬，請先降低網格密度。'))
                phase = "facet"
            else:
                raise ValueError(ui_text('ASCII STL 的三角面資料不完整。'))
        if phase != "solid":
            raise ValueError(ui_text('ASCII STL 缺少結尾。'))
        tris = np.asarray(faces, dtype=float)
    if not len(tris) or not np.isfinite(tris).all() or np.abs(tris).max() > 1e12:
        raise ValueError(ui_text('網格為空或座標不合法。'))
    return tris


def intersect_pairs(tris, ids, left, right):
    """Separating-axis test, including coplanar triangles and shared vertices."""
    a, b = tris[left].copy(), tris[right].copy()
    shared = ids[left, :, None] == ids[right, None, :]
    # Remove only the legal shared boundary. Overlapping interiors still intersect.
    for arr, mask in ((a, shared.any(2)), (b, shared.any(1))):
        arr += (arr.mean(1, keepdims=True) - arr) * mask[:, :, None] * 1e-6
    origin = a[:, :1].copy()
    a -= origin
    b -= origin
    ea = np.roll(a, -1, axis=1) - a
    eb = np.roll(b, -1, axis=1) - b
    na = np.cross(ea[:, 0], ea[:, 1])
    nb = np.cross(eb[:, 0], eb[:, 1])
    keep = np.ones(len(a), dtype=bool)

    def test(axis):
        active = np.flatnonzero(keep)
        if not len(active):
            return
        normal = axis[active]
        p = np.einsum("ijk,ik->ij", a[active], normal)
        q = np.einsum("ijk,ik->ij", b[active], normal)
        eps = np.linalg.norm(normal, axis=1) * 1e-11
        keep[active] = (p.max(1) + eps >= q.min(1)) & (q.max(1) + eps >= p.min(1))

    test(na)
    test(nb)
    for i in range(3):
        test(np.cross(na, ea[:, i]))
        test(np.cross(nb, eb[:, i]))
        for j in range(3):
            test(np.cross(ea[:, i], eb[:, j]))
    return keep


def crossing_faces(tris, ids, eligible, progress):
    lo, hi = tris.min(1), tris.max(1)
    x, y, z = np.argsort(np.ptp(tris.reshape(-1, 3), axis=0))[::-1]
    boxes = shapely.box(lo[:, x], lo[:, y], hi[:, x], hi[:, y])
    tree = shapely.STRtree(boxes)
    found = np.zeros(len(ids), bool)
    count = 0
    group = max(4, min(2048, 2_000_000 // len(tris)))
    candidates = 0
    for start in range(0, len(ids), group):
        if start % (group * max(1, len(ids)//group//50)) == 0:
            progress(35 + int(start * 62 / len(ids)))
        i, j = tree.query(boxes[start:start+group])
        candidates += len(i)
        if candidates > 65_000_000:
            return np.flatnonzero(found), False
        i += start
        good = ((i < j) & eligible[i] & eligible[j] &
                (hi[i, z] >= lo[j, z]) & (hi[j, z] >= lo[i, z]))
        i, j = i[good], j[good]
        count += len(i)
        if count > 12_000_000:
            return np.flatnonzero(found), False
        for at in range(0, len(i), 12000):
            left, right = i[at:at+12000], j[at:at+12000]
            hit = intersect_pairs(tris, ids, left, right)
            found[left[hit]] = True
            found[right[hit]] = True
    return np.flatnonzero(found), True


def components(n, first, second):
    graph = coo_matrix((np.ones(len(first), np.uint8), (first, second)), shape=(n, n))
    return connected_components(graph, directed=False)


def inspect(path, progress=lambda n: None):
    tri = read_stl(path)
    progress(6)
    v, f = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    f = f.reshape(-1, 3)
    keys = np.sort(f, axis=1)
    _, mapping, freq = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    duplicate = freq[mapping.ravel()] > 1
    delta = np.roll(tri, -1, axis=1) - tri
    twice_area = np.cross(delta[:, 0], -delta[:, 2])
    area2 = np.linalg.norm(twice_area, axis=1)
    zero = area2 <= 2e-12
    longest2 = np.sum(delta**2, axis=2).max(1)
    thin = (longest2 > THIN_LIMIT * area2) & ~zero
    progress(16)
    # Each directed edge has a matching face corner and the next corner.
    directed = np.column_stack((f.ravel(), np.roll(f, -1, axis=1).ravel()))
    edges, inverse, degree = np.unique(np.sort(directed, axis=1), axis=0,
                                      return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    order = np.argsort(inverse)
    starts = np.cumsum(degree) - degree
    pair_start = starts[degree == 2]
    a, b = order[pair_start], order[pair_start + 1]
    same = directed[a, 0] == directed[b, 0]
    wrong = np.unique(np.r_[a[same], b[same]] // 3)
    # Detect disjoint triangle fans sharing only a point, even if every edge is paired.
    def next_corner(k):
        return (k // 3) * 3 + (k+1) % 3
    first = np.r_[a, next_corner(a)]
    second = np.r_[np.where(same, b, next_corner(b)), np.where(same, next_corner(b), b)]
    _, fan = components(f.size, first, second)
    fans = np.unique(np.stack((f.ravel(), fan), axis=1), axis=0)
    bad_points = np.flatnonzero(np.bincount(fans[:, 0], minlength=len(v)) > 1)
    bad_points = np.setdiff1d(bad_points, edges[degree > 2].ravel())
    shells, labels = components(len(f), a // 3, b // 3)
    # Signed volumes are meaningful only for closed, consistently wound shells.
    origin = (v.min(0)+v.max(0)) / 2
    factors = np.einsum("ij,ij->i", twice_area, tri[:, 0]-origin)/6
    volumes = np.bincount(labels, weights=factors, minlength=shells)
    suspect = np.zeros(shells, bool)
    suspect[labels[np.flatnonzero(degree[inverse] != 2)//3]] = True
    suspect[labels[wrong]] = True
    suspect[labels[zero | duplicate]] = True
    negative = (volumes < 0) & ~suspect
    inside_out = np.flatnonzero(negative[labels])
    progress(34)
    intersect, complete = crossing_faces(tri, f, ~(zero | duplicate), progress)
    progress(99)
    return dict(vertices=v, faces=f, edges=edges, boundary=edges[degree == 1],
                nonmanifold=edges[degree > 2], junctions=bad_points, winding=wrong,
                duplicate=np.flatnonzero(duplicate), zero=np.flatnonzero(zero),
                thin=np.flatnonzero(thin), intersect=intersect, complete=complete,
                shells=shells, reversed=inside_out, volumes=volumes)
