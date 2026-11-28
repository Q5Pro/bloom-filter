# Made in discord.gg/codeshare · astra-dev.com.tr
import os
import tempfile
import unittest
from bloom import BloomFilter


class TestBloom(unittest.TestCase):
    def test_no_false_negatives(self):
        bf = BloomFilter(1000, 0.01)
        for i in range(1000):
            bf.add(str(i))
        self.assertTrue(all(str(i) in bf for i in range(1000)))

    def test_fp_rate_reasonable(self):
        bf = BloomFilter(2000, 0.01)
        for i in range(2000):
            bf.add(f"a{i}")
        fp = sum(f"b{i}" in bf for i in range(10000)) / 10000
        self.assertLess(fp, 0.03)

    def test_save_load(self):
        bf = BloomFilter(10)
        bf.add("hello")
        path = os.path.join(tempfile.mkdtemp(), "f.bloom")
        bf.save(path)
        bf2 = BloomFilter.load(path)
        self.assertIn("hello", bf2)
        self.assertEqual((bf2.m, bf2.k, bf2.count), (bf.m, bf.k, 1))


if __name__ == "__main__":
    unittest.main()
