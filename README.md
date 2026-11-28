# bloom-filter

Space-efficient Bloom filter library and CLI with optimal sizing.

## Features

- Optimal bit count and hash count from expected size and false-positive rate
- Double hashing on top of SHA-256 (no external libs)
- Save / load filters to disk
- Benchmark mode measures the real false-positive rate

## Usage

```bash
python bloom.py build words.txt words.bloom --fp 0.01
python bloom.py check words.bloom apple banana zzzz
python bloom.py info words.bloom
python bloom.py bench --n 100000 --fp 0.01
```

## License

MIT — see [LICENSE](LICENSE).

---

Made in discord.gg/codeshare · astra-dev.com.tr
