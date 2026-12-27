# scientist42-lab.github.io

[![Verify Site](https://github.com/scientist42-lab/scientist42-lab.github.io/actions/workflows/verify-site.yml/badge.svg)](https://github.com/scientist42-lab/scientist42-lab.github.io/actions/workflows/verify-site.yml)
[![Live Site](assets/badges/live-site.svg)](https://scientist42-lab.github.io/)
[![rooflab v0.7.0](assets/badges/rooflab.svg)](https://scientist42-lab.github.io/rooflab/)
[![Static HTML](assets/badges/pages.svg)](https://scientist42-lab.github.io/)

Static GitHub Pages hub for [Scientist42](https://scientist42-lab.github.io/) covering [`rooflab`](https://github.com/scientist42-lab/rooflab) (`v0.7.0`), [AMD Strix Halo (`gfx1151`) silicon measurements](https://github.com/scientist42-lab/strix-halo-silicon-atlas), [certified bilinear rank schemes in Lean 4](https://github.com/scientist42-lab/f2-short-product-schemes), and [100% lossless speculative decoding drafters](https://huggingface.co/Scientist42).

## Published Pages

| Route | Content |
| :--- | :--- |
| [`/`](https://scientist42-lab.github.io/) | Main hub, open projects (`rooflab`, Strix Halo Atlas, `f2-short-product-schemes`, Drafters), and links |
| [`/rooflab/`](https://scientist42-lab.github.io/rooflab/) | `rooflab` v0.7.0 CLI overview, core commands, verified silicon matrix, and release links |
| [`/articles/lossless-speculative-drafters-llamacpp/`](https://scientist42-lab.github.io/articles/lossless-speculative-drafters-llamacpp/) | Lossless MTP & multimodal DFlash drafters for Gemma-4-26B, Qwen4-35B & Chandra-OCR-2 |
| [`/articles/amd-strix-halo-gfx1151-llamacpp-performance-traps/`](https://scientist42-lab.github.io/articles/amd-strix-halo-gfx1151-llamacpp-performance-traps/) | AMD Strix Halo (`gfx1151`) traps: 32 MiB MALL, TTM pool, `-lm dio`, and FlashAttention |
| [`/articles/why-local-llm-benchmarks-lie/`](https://scientist42-lab.github.io/articles/why-local-llm-benchmarks-lie/) | P2 clamps, GDDR6X throttling, `VmSwap`, and counterbalanced AB/BA shootouts |

## Local Preview & Integrity Check

Zero build step, zero third-party runtime JavaScript, served directly via GitHub Pages (`.nojekyll`):

```bash
# Preview locally at http://127.0.0.1:8000/
python3 -m http.server 8000

# Verify HTML, JSON-LD, internal links, sitemap parity, and version sync
python3 .github/scripts/verify_site.py
```
