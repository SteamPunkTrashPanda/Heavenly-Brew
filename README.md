# Heavenly-Brew
Daily devotional videos and content for Heavenly Brew.

## Add a daily video
1. Open the `videos` folder and upload the approved MP4 file (ideally H.264/AAC).
2. Edit [`daily-content.json`](daily-content.json) and add a devotional entry inside the `devotionals` array. See [`devotional-example.json`](devotional-example.json) for the format.
3. Set `date` to the intended local calendar day (`YYYY-MM-DD`) and `video` to the matching relative file path starting with `videos/`.
4. Commit the changes to `main`. The app reads the published schedule and selects the entry matching the visitor's local date. Only one entry per date; the app can fall back to built-in content when no online entry is available.

The example is not published in the live schedule. All files in this repository are public. Do not upload private user journals or personal data. Keep original video files backed up.
