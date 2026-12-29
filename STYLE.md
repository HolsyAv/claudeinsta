# Valeon Instagram posts: rules

Brand: Valeon. Instagram: @valeonfx. Niche: risk management and trading mindset. Colour: #fc6f03. Time zone: Europe/London.
Never save passwords, keys or tokens in this public repo.

## Schedule
Five feed posts a week, one per weekday. Each Monday run covers the coming Friday, Monday, Tuesday, Wednesday, Thursday.

| Day | Time | Type | Closing line |
|---|---|---|---|
| Mon | 08:00 | Risk management, original line | "Save this ..." |
| Tue | 12:30 | Inspirational mindset quote from a household name | "Tag a [person] who ..." |
| Wed | 16:30 | Risk management, original line | "Follow @valeonfx for daily risk management and trading mindset." |
| Thu | 12:30 | Inspirational mindset quote from a household name | "Tag a [person] who ..." |
| Fri | 08:00 | Risk management, original line | "Save this ..." |

Metricool Free allows 20 scheduled posts a month. Post only on the first 20 weekdays of each calendar month and skip any after that. January 2027 has 21 weekdays, so skip Friday 29 January.

## Design
- 1080x1350 JPG. Modern, premium, cinematic 3D. Near-black background.
- Orange and silver metallic ribbons swirling behind the object, glossy reflective floor, small floating particles. No light beams, no grid.
- One 3D object per post matching the line. Dark metal with orange highlights. No repeats within a week or from the previous week.
- Logo only, top left. Never write "VALEON" next to it.
- Short headline in Archivo Expanded capitals, one part white and one part orange. Quotes also show the name and a short title.
- Button: "READ CAPTION", or "FOLLOW @VALEONFX" on Wednesday.
- Mix layout A (text top left, object below) and layout B (object on top, centred text below).
- Text is easy to read and never covers the object. Avoid downward arrows or anything that reads as a loss.

## Captions
Headline or quote, then 2 to 4 short plain sentences with a useful lesson, then the closing line, then exactly 12 relevant hashtags.
Tie in holidays and big dates. Never repeat an earlier line, quote or caption.
No profit promises, earnings claims, financial advice or invented results.
Risk management posts teach one practical idea (position size, stops, loss limits, drawdown, patience, planning).
Quotes must be from people almost everyone has heard of (presidents, athletes, business leaders, inventors, famous authors). Avoid obscure names.
Real quotes: confirm wording and speaker in a primary or scholarly source and record it in log.json. If it can't be confirmed, use another quote.

## Making images
1. `pip install bpy fonttools brotli playwright pillow numpy` (Google Chrome is needed for the text step).
2. Add a function per new object to `design/scene.py` and register it in OBJECTS. It stands on z=0, centred, about 3 units tall and up to 3 wide. Use the helpers (box, cyl, torus, lathe, tube, mesh, text) and materials M[dark, mid, steel, orange, glow, sand, glass].
3. Preview: `python3 design/scene.py OBJECT A out.png 20 50 SEED`. Final: samples 56, scale 100 (about 2.5 minutes each). A new SEED changes the swirl.
4. Save renders as `POST_ID.png` in a scratch folder, then `python3 design/compose.py posts/WEEK/posts.json RENDER_DIR posts/WEEK`.
5. Look at every image before scheduling.

Post ids are `YYYY-MM-DD-HHMM`. Each week lives in `posts/FRIDAY-DATE/`. Metricool image URL: `https://raw.githubusercontent.com/HolsyAv/claudeinsta/main/posts/WEEK/ID.jpg`.
