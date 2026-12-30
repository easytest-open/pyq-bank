# Contributing to EasyTest Open PYQ Bank

Thank you for helping keep competitive exam preparation free and accurate for students!

## Ground Rules

1. **Originality & Copyright Safety (Strictly Enforced)**
   - Only submit verified official exam papers (e.g., NTA, AIPMT, KEA, COMEDK).
   - Explanations, hints, flashcards, and inline SVG diagrams **must be original**.
   - **Never** upload coaching institute PDFs, commercial book explanations, watermarks, or cropped raster images.
2. **Inline SVGs Only**
   - Keep diagrams clean, lightweight, and vector-only (`<svg viewBox="...">`).
   - Use `currentColor` for strokes/labels so diagrams automatically adapt to Light and Dark modes.
   - Forbidden inside SVGs: `<script>`, event handlers (`onclick`, `onload`), `<foreignObject>`, and external `<image href="http...">`.
3. **One Chapter Per File**
   - Every question must reference a valid `chapterId` from `data/chapters.json`.
   - Every question `id` must be globally unique across the entire repository.
   - Supported `questionType`: `SINGLE_MCQ`, `NUMERICAL`, `MATCH_FOLLOWING`.
   - Supported `difficulty`: `EASY`, `MODERATE`, `TOUGH`.
   - Supported `year`: `1988` to `2035`.

## Submitting a PR

1. Edit or add a chapter JSON file under `data/<exam_id>/<subject>/`.
2. Regenerate the manifest:
   ```bash
   python scripts/build_manifest.py
   ```
3. Verify CI passes locally:
   ```bash
   python scripts/build_manifest.py --check
   ```
4. Open a Pull Request describing the source exam/year and any solutions or SVGs added.
