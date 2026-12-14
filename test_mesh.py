"""Small analytic STL fixtures with known topology, independent of the UI."""
from pathlib import Path
import tempfile
import unittest
import numpy as np
from inspect_stl import inspect, RECORD

TETRA = np.array([[0,0,0],[4,0,0],[0,4,0],[0,0,4]],float)[
    [[0,2,1],[0,1,3],[1,2,3],[2,0,3]]]


def save(path, tri):
    records = np.zeros(len(tri),dtype=RECORD)
    records['points'] = tri
    path.write_bytes(b"solid binary".ljust(80,b" ") + len(tri).to_bytes(4,'little') + records.tobytes())


class MeshTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"試驗 樣片.STL"

    def check(self, tri):
        save(self.path,tri)
        before = self.path.read_bytes()
        result = inspect(self.path)
        self.assertEqual(before,self.path.read_bytes())
        return result

    def test_closed(self):
        d = self.check(TETRA)
        for k in ('boundary','nonmanifold','junctions','winding','reversed','duplicate','zero','intersect','thin'):
            self.assertEqual(len(d[k]),0,k)
        self.assertEqual(d['shells'],1)
        self.assertTrue(d['complete'])

    def test_open(self):
        self.assertEqual(len(self.check(TETRA[:-1])['boundary']),3)

    def test_duplicate(self):
        d = self.check(np.concatenate((TETRA,TETRA[:1])))
        self.assertEqual(len(d['duplicate']),2)
        self.assertEqual(len(d['nonmanifold']),3)

    def test_winding(self):
        a = TETRA.copy()
        a[0] = a[0,::-1]
        self.assertGreater(len(self.check(a)['winding']),0)
        self.assertEqual(len(self.check(TETRA[:,::-1])['reversed']),4)

    def test_intersect(self):
        a = np.array([[[0,0,0],[4,0,0],[0,4,0]],[[1,1,-1],[1,1,2],[2,1,0]]])
        self.assertEqual(len(self.check(a)['intersect']),2)
        a[1] = [[1,1,0],[1,2,0],[2,1,0]]
        self.assertEqual(len(self.check(a)['intersect']),2)
        a[1] = [[0,0,0],[2,1,0],[0,4,0]]
        self.assertEqual(len(self.check(a)['intersect']),2)

    def test_point_contact(self):
        self.assertEqual(len(self.check(np.concatenate((TETRA,-TETRA)))['junctions']),1)

    def test_separate(self):
        d = self.check(np.concatenate((TETRA,TETRA+9)))
        self.assertEqual(d['shells'],2)
        self.assertFalse(len(d['intersect']))

    def test_defects(self):
        self.assertEqual(len(self.check([[[0,0,0],[0,0,0],[1,1,1]]])['zero']),1)
        self.assertEqual(len(self.check([[[0,0,0],[40,0,0],[1,.001,0]]])['thin']),1)

    def test_bad(self):
        for b in (b'bad data', b'\0'*84, b'solid a\nfacet normal 0 0 1\nendsolid'):
            self.path.write_bytes(b)
            with self.assertRaises(ValueError):
                inspect(self.path)

    def test_ascii(self):
        self.path.write_text('solid x\nfacet normal 0 0 1\nouter loop\nvertex 0 0 0\n'
                             'vertex 1 0 0\nvertex 0 1 0\nendloop\nendfacet\nendsolid x\n')
        self.assertEqual(len(inspect(self.path)['boundary']),3)


if __name__ == '__main__':
    unittest.main()
