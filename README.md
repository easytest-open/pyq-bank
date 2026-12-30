# EasyTest Open PYQ Bank

Free, open, community-verified **chapter-wise Previous Year Question (PYQ) bank** and **formula flashcards** powering the EasyTest app via [jsDelivr CDN](https://www.jsdelivr.com/).

- **Zero paywalls, zero ads, zero locked chapters.**
- **Zero backend egress burn** — static versioned JSON + SHA-256 delta caching via `manifest.json`.
- **Validated on every PR** by `.github/workflows/validate.yml` (schema, duplicate IDs, answer keys, and safe inline SVGs).

## CDN Endpoints

- **Manifest (jsDelivr):** `https://cdn.jsdelivr.net/gh/easytest-open/pyq-bank@main/manifest.json`
- **Fallback (GitHub Pages):** `https://easytest-open.github.io/pyq-bank/manifest.json`

## Repository Layout

```text
pyq-bank/
├── data/
│   ├── chapters.json                      # Canonical NCERT chapter index (NEET / JEE Main / KCET)
│   └── neet_ug/
│       └── physics/
│           ├── ch01_units_and_measurements.json
│           ├── ch02_motion_in_a_straight_line.json
│           ├── ch03_motion_in_a_plane.json
│           ├── ch04_laws_of_motion.json
│           └── ch05_work_energy_and_power.json
├── flashcards/
│   └── starter_decks.json                 # Original formula decks (12 decks / 48 cards)
├── schema/
│   ├── pyq_chapter.schema.json
│   └── flashcards.schema.json
├── scripts/
│   └── build_manifest.py                  # Validates all JSON/SVGs and builds manifest.json
├── .github/workflows/
│   └── validate.yml                       # PR CI validation
└── manifest.json                          # Generated index with SHA-256 digests
```

## Validate Locally

```bash
python scripts/build_manifest.py
python scripts/build_manifest.py --check
```

## Licensing & Copyright Safety

- **Validation scripts & JSON schemas:** MIT License.
- **Original EasyTest hints, solutions, flashcards, and inline SVG diagrams:** CC-BY-4.0.
- **Past-paper question metadata:** Publicly administered competitive exam archives (e.g., NTA / AIPMT / KEA).
- **Do NOT submit** copyrighted coaching book scans, commercial explanations, or cropped raster images. See [CONTRIBUTING.md](CONTRIBUTING.md).
