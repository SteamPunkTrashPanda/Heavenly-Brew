# Heavenly Brew
Daily devotional videos and content for Heavenly Brew.

## Daily rotation
The Android app selects the date's devotional using the published `daily-content.json` schedule. The generator keeps its existing schema, so no APK rebuild is needed. The initial rotation covers January 1 through March 31, 2027; December 25–31, 2026 remain the original fixed devotionals.

- `rotation-catalog.json` contains reusable, reviewed scripture/video pairings plus fixed date-specific devotionals.
- `generate-rotation.py` compiles the dated schedule from the catalog. It chooses the least-recently used eligible clip, avoids repeating one in seven days where possible, and spaces similar scripture and categories. It preserves every existing entry before the start date and all fixed devotionals.
- The existing legacy files `peace-be.mp4` and `be-still-alt.mp4` have identical bytes. They are retained in the video folder, but excluded from the recurring pool until the correct content/title is checked. The original dated entry is unchanged.

## Add the next batch
1. Upload approved MP4s to `videos/` on the main branch (ideally H.264/AAC). Use `HB-Category-Theme-01.mp4` wherever practical.
2. Review each clip and add an entry to `rotation-catalog.json` under `clips`. Include category, title, KJV scripture reference and verse, reflection, prayer, question, and the exact case-sensitive relative video path. Add specifically dated or seasonal devotionals to `fixedDevotionals` instead; they will not automatically recur on unrelated dates.
3. From the repository root, run Python 3.9+:
   ```sh
   python3 generate-rotation.py --through 2027-06-30
   ```
   By default the generator refreshes starting two calendar days from today (Central Time), preserving previously published historical content, today, tomorrow, and all fixed dates. For an explicit planning boundary, pass `--start YYYY-MM-DD`. Set `--through` to at least the last existing scheduled date so the schedule is not shortened.
4. Review the generated schedule and commit the catalog, videos, and `daily-content.json` to main. GitHub Pages publishes the new content and the app picks it up online. Uploading an unregistered video alone does not put it in rotation; it needs a reviewed scripture pairing first.
5. Extend the schedule before its final date. If no entry is available, the app uses its built-in devotional.

The example JSON is not published in the live schedule. All files in this repository are public. Do not upload private user journals or personal data. Keep original video files backed up.
