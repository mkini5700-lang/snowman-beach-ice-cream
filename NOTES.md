# Notes — snowman-beach-ice-cream

Bounty: `u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10`
(Snowman on His First Beach Job: The Melting Ice Cream Seller).
Gate: `/output/entry.png` holds a whole PNG or JPEG, at most
1 MiB (1,048,576 bytes), exactly 1024x1024. Judge (pairwise, in
order): on-subject, joke lands at a glance, charm of face/pose,
craft, family-friendly with no logos/known characters.

## Variants tried (4 images, kept outside this repo)

Losers live in `../snowman-variants/`; only the winner ships here.

1. **Gouache storybook, medium shot** — big snowman between a striped
   cart and a kid receiving a cone, tiny parasol, thumbs-up, gritted
   grin, melt puddle, huge sun. Joke complete in one glance; face
   cheerful but not yet worried enough to sell the pretense.
2. **3D clay render, wide shot** — snowman behind a pastel cart,
   sunglasses sliding down the carrot nose, queue of beachgoers,
   arm melted into a dripping ribbon. Melting very clear, but the
   bulging eyes and toothy mouth read grotesque rather than lovable;
   charm loses to both painted variants.
3. **Flat editorial close-up** — face fills the frame, coal smile
   sliding out of alignment, giant rainbow cone toward the viewer,
   blank picture-sign, alarmed crab in sunglasses. Most charming
   anxious face and boldest craft, but no customer and only a sliver
   of cart, so "first day at the job" reads weaker; he also looks
   openly worried rather than bravely pretending.
4. **Revision of variant 1 (winner)** — same composition, face
   upgraded with variant 3's charm: raised worried eyebrows, pink
   blush cheeks, one coal eye slid lower than the other, extra
   melt rivulets, plus a small blank employee badge (no text) to
   signal the first day. Keeps variant 1's complete one-glance joke
   (cart + customer + thumbs-up denial + puddle + tiny parasol +
   blazing sun) and adds the brave-pretense expression.

## Winner

`snowman.jpg` — variant 4 converted to JPEG quality 92.
1024x1024, 420,402 bytes, sha256
`71e74b740e35b1f33c00c1686ab34b3cd95047318eb09ec4ae2a86bc738717a3`.
No text, letters, logos, watermark or known characters anywhere in
the frame; family-friendly.

## Gate check

`main.py` (stdlib only) verifies before writing: non-empty, at most
1 MiB, sha256 equals the recorded digest, and dimensions parsed
from the JPEG start-of-frame segment (PNG IHDR also supported)
equal exactly 1024x1024, with JPEG EOI / PNG IEND required so a
truncated file cannot pass. The write is atomic via
`tempfile.mkstemp` in the destination directory, fsync, chmod 0o644
before `os.replace`, directory fsync, then read-back comparison of
bytes and mode. Output dir fallback: `MAKEFUN_OUTPUT_DIR`, then
`OUTPUT_DIR`, then `/output`, then cwd.

Local test: `MAKEFUN_OUTPUT_DIR=/tmp/snowman-beach-ice-cream-out
python3 main.py` writes `entry.png` (420,402 bytes, 1024x1024,
mode 0644, sha256 matching the artwork).
