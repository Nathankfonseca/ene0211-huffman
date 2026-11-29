"""Testes unitários e de integração para o compactador Huffman (huffman.py)."""

import tempfile
import time
import unittest
from pathlib import Path

from huffman import (
    MODE_EMPTY,
    MODE_HUFFMAN,
    MODE_SINGLE,
    HuffmanError,
    compress_bytes,
    compress_file,
    decompress_bytes,
    decompress_file,
    main,
)


class TestHuffmanCodec(unittest.TestCase):
    def assert_roundtrip(self, data: bytes) -> dict:
        comp, metrics = compress_bytes(data)
        dec = decompress_bytes(comp)
        self.assertEqual(dec, data)
        if len(data) > 0:
            h_hat = metrics["h_hat"]
            avg_l = metrics["L"]
            self.assertGreaterEqual(avg_l + 1e-12, h_hat)
            self.assertLess(avg_l, h_hat + 1.0)
        return metrics

    def test_edge_empty_file(self):
        metrics = self.assert_roundtrip(b"")
        self.assertEqual(metrics["mode"], MODE_EMPTY)
        self.assertEqual(metrics["orig_bytes"], 0)
        self.assertEqual(metrics["comp_bytes"], 13)
        self.assertEqual(metrics["h_hat"], 0.0)
        self.assertEqual(metrics["L"], 0.0)

    def test_edge_single_byte(self):
        metrics = self.assert_roundtrip(b"A")
        self.assertEqual(metrics["mode"], MODE_SINGLE)
        self.assertEqual(metrics["orig_bytes"], 1)
        self.assertEqual(metrics["comp_bytes"], 14)
        self.assertEqual(metrics["L"], 0.0)

    def test_edge_million_repeated_symbol(self):
        data = b"\x7f" * 1_000_000
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_SINGLE)
        self.assertEqual(metrics["orig_bytes"], 1_000_000)
        self.assertEqual(metrics["comp_bytes"], 14)
        self.assertEqual(metrics["L"], 0.0)
        self.assertGreater(metrics["ratio"], 70_000.0)

    def test_edge_near_uniform_256_bytes(self):
        # Todos os 256 valores com frequências muito próximas (4000 ocorrências cada = 1.024.000 bytes)
        block = bytes(range(256))
        data = block * 4000
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_HUFFMAN)
        self.assertEqual(metrics["num_unique_symbols"], 256)
        self.assertAlmostEqual(metrics["h_hat"], 8.0, places=6)
        self.assertAlmostEqual(metrics["L"], 8.0, places=6)

    def test_two_symbols_asymmetric(self):
        data = b"A" * 900 + b"B" * 100
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_HUFFMAN)
        self.assertEqual(metrics["L"], 1.0)

    def test_corrupted_header_and_payload(self):
        comp, _ = compress_bytes(b"ABCD" * 50)
        with self.assertRaises(HuffmanError):
            decompress_bytes(b"BAD1" + comp[4:])
        with self.assertRaises(HuffmanError):
            decompress_bytes(comp[:10])
        # Truncar 1 byte do payload deve falhar
        with self.assertRaises(HuffmanError):
            decompress_bytes(comp[:-1])

    def test_cli_roundtrip_and_error_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "amostra.bin"
            huff = tmp_dir / "amostra.bin.huff"
            dec = tmp_dir / "amostra.dec"
            payload = (b"Teoria da Informacao ENE0211! " * 200) + bytes(range(32))
            src.write_bytes(payload)

            self.assertEqual(main(["-c", str(src)]), 0)
            self.assertTrue(huff.is_file())
            self.assertEqual(main(["-d", str(huff), "-o", str(dec)]), 0)
            self.assertEqual(dec.read_bytes(), payload)
            self.assertEqual(main(["-c", str(tmp_dir / "nao_existe.bin")]), 1)

    def test_performance_5mb(self):
        # 5 MB com padrão não trivial
        pattern = bytes([0] * 50 + [1] * 25 + [2] * 12 + [3] * 6 + list(range(4, 11)))
        data = (pattern * (5_000_000 // len(pattern) + 1))[:5_000_000]

        t0 = time.perf_counter()
        comp, _ = compress_bytes(data)
        t_comp = time.perf_counter() - t0

        t1 = time.perf_counter()
        dec = decompress_bytes(comp)
        t_dec = time.perf_counter() - t1

        self.assertEqual(dec, data)
        self.assertLess(t_comp, 10.0, f"Compressao 5MB levou {t_comp:.2f}s (> 10s)")
        self.assertLess(t_dec, 15.0, f"Descompressao 5MB levou {t_dec:.2f}s (> 15s)")


if __name__ == "__main__":
    unittest.main()

