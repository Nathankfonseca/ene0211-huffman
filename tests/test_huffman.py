"""Testes unitários e de integração para o compactador Huffman e gerador sintético."""

import struct
import tempfile
import time
import unittest
from pathlib import Path

from gerador_sintetico import compute_asymptotic_stats, compute_parameters, resolve_m
from huffman import (
    MAGIC,
    MODE_EMPTY,
    MODE_HUFFMAN,
    MODE_SINGLE,
    HuffmanError,
    build_huffman_code_lengths,
    compress_bytes,
    count_byte_frequencies,
    decompress_bytes,
    default_output_path,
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
        self.assertIsNone(metrics["l_over_h"])

    def test_edge_single_byte(self):
        metrics = self.assert_roundtrip(b"A")
        self.assertEqual(metrics["mode"], MODE_SINGLE)
        self.assertEqual(metrics["orig_bytes"], 1)
        self.assertEqual(metrics["comp_bytes"], 14)
        self.assertEqual(metrics["L"], 0.0)
        self.assertIsNone(metrics["l_over_h"])

    def test_edge_million_repeated_symbol(self):
        data = b"\x7f" * 1_000_000
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_SINGLE)
        self.assertEqual(metrics["orig_bytes"], 1_000_000)
        self.assertEqual(metrics["comp_bytes"], 14)
        self.assertEqual(metrics["L"], 0.0)
        self.assertIsNone(metrics["l_over_h"])
        self.assertGreater(metrics["ratio"], 70_000.0)

    def test_edge_near_uniform_256_bytes_slightly_distinct(self):
        # 256 valores com frequências muito próximas mas ligeiramente distintas (3998..4002)
        chunks = [bytes([b]) * (4000 + ((b % 5) - 2)) for b in range(256)]
        data = b"".join(chunks)
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_HUFFMAN)
        self.assertEqual(metrics["num_unique_symbols"], 256)
        self.assertAlmostEqual(metrics["h_hat"], 8.0, places=5)
        self.assertAlmostEqual(metrics["L"], 8.0, places=5)

    def test_two_symbols_asymmetric(self):
        data = b"A" * 900 + b"B" * 100
        metrics = self.assert_roundtrip(data)
        self.assertEqual(metrics["mode"], MODE_HUFFMAN)
        self.assertEqual(metrics["L"], 1.0)
        self.assertIsNotNone(metrics["l_over_h"])

    def test_long_codes_fallback_over_lut_bits(self):
        # Frequências de Fibonacci sobre 16 símbolos forçam comprimentos de código de até 15 bits (> LUT_BITS=10)
        fib = [1, 1]
        while len(fib) < 16:
            fib.append(fib[-1] + fib[-2])
        data = b"".join(bytes([sym]) * freq for sym, freq in enumerate(fib))
        lengths = build_huffman_code_lengths(count_byte_frequencies(data))
        self.assertGreater(max(lengths.values()), 10)
        self.assert_roundtrip(data)

    def test_corrupted_header_and_payload(self):
        comp, _ = compress_bytes(b"ABCD" * 50 + b"E")
        with self.assertRaises(HuffmanError):
            decompress_bytes(b"BAD1" + comp[4:])
        with self.assertRaises(HuffmanError):
            decompress_bytes(comp[:10])
        with self.assertRaises(HuffmanError):
            decompress_bytes(comp[:-1])

        # Bits de zero-padding corrompidos (último bit alterado para 1 quando padding_bits > 0)
        self.assertGreater(comp[13], 0)
        bad_pad = bytearray(comp)
        bad_pad[-1] |= 1
        with self.assertRaises(HuffmanError):
            decompress_bytes(bytes(bad_pad))

        # MODE_HUFFMAN com orig_size == 0 deve ser rejeitado
        bad_zero = struct.pack(">4sBQBB", MAGIC, MODE_HUFFMAN, 0, 0, 1) + bytes([0, 1, 1, 1])
        with self.assertRaises(HuffmanError):
            decompress_bytes(bad_zero)

        # Violação da desigualdade de Kraft
        bad_kraft = struct.pack(">4sBQBB", MAGIC, MODE_HUFFMAN, 10, 0, 1) + bytes([0, 2, 1, 2, 0x00])
        with self.assertRaises(HuffmanError):
            decompress_bytes(bad_kraft)

    def test_default_output_path_dot_huff_edge(self):
        p1 = default_output_path(Path(".huff"), decompress=True)
        self.assertEqual(p1.name, ".huff.decoded")
        p2 = default_output_path(Path("pasta/.huff"), decompress=True)
        self.assertEqual(p2, Path("pasta/.huff.decoded"))
        p3 = default_output_path(Path("pasta/livro.txt.huff"), decompress=True)
        self.assertEqual(p3, Path("pasta/livro.txt"))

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
            # Impedir sobrescrita do próprio arquivo de entrada
            self.assertEqual(main(["-c", str(src), "-o", str(src)]), 1)
            self.assertEqual(main(["-c", str(tmp_dir / "nao_existe.bin")]), 1)

    def test_performance_5mb(self):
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


class TestGeradorSintetico(unittest.TestCase):
    def test_resolve_m_and_parameters(self):
        self.assertEqual(resolve_m(None, 211027302, 211038502), 4)
        self.assertEqual(resolve_m(4, None, None), 4)
        with self.assertRaises(ValueError):
            resolve_m(None, 211027302, None)

        k, r, probs, h_theor = compute_parameters(4)
        self.assertEqual(k, 8)
        self.assertAlmostEqual(r, 0.55, places=6)
        self.assertAlmostEqual(sum(probs), 1.0, places=12)
        self.assertAlmostEqual(h_theor, 2.135770, places=5)

        asym = compute_asymptotic_stats(probs, h_theor)
        self.assertAlmostEqual(asym["sigma_i"], 1.270848, places=5)


if __name__ == "__main__":
    unittest.main()
