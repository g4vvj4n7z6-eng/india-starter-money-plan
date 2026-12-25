# Film scripts

The films are also made in Hindi. `hi/videos/` holds the Hindi script of each film, which mirrors the script here scene by scene.
When you change a script here, change the same scene there, and run `python tools/check_hindi_films.py`.

One short film per chapter. Each file here is the script of one film: `NN-same-name-as-the-chapter.json`.
`tools/video/` turns a script and its narration into an animated page, which is then rendered to a video.
A test checks every script against its chapter, so when a figure in the guide changes, the test names the film to make again.

## What a good film does

- 90 to 110 seconds: 9 to 11 scenes, 200 to 250 words said in total.
- It follows one person with one situation from start to finish (Asha, Kabir, Farah, Arjun, Meena or Joseph). Meena and Joseph are older. Mix ages: the guide is for anyone.
- It picks the four to six ideas that matter most in the chapter. It does not list everything. The page has the rest.
- It opens with a question or a small surprise, not "In this chapter". It ends with one thing to do today.
- It sounds like a kind friend talking. Short sentences, 6 to 16 words. Contractions are fine. No jargon without a plain meaning beside it.
- General information only: never tell the viewer to buy a named product, company, fund or scheme provider.
- It never says anything the chapter does not say. No new facts, no new figures, no rounding that changes a figure.
- The picture shows what the voice does not need to spell out. Text on screen is short and does not repeat the whole sentence.

## Writing for the voice

- One sentence is recorded at a time, so each must make sense when heard alone. At most 24 words.
- Every sentence ends in a full stop, question mark or exclamation mark, and starts with a capital letter, a digit or ₹.
- Write figures as figures: `₹12 lakh`, `₹1,92,400`, `45%`, `31 July`, `1930`. They are turned into words for the voice.
- No brackets, slashes, dashes used as pauses, semicolons, emoji, web addresses or email addresses in `say`.
- Avoid sentences of one or two words. The voice says them badly.
- Avoid Hindi terms and rare abbreviations when plain English will do. Known: PPF, EPF, NPS, SIP, EMI, GST, UPI, KYC, HRA, ITR, LIC, ULIP, TDS, PAN, SEBI, RERA, FD, RBI.

## Fields

Top level: `chapter` (number), `title`, `scenes`. Every scene has `kind`, `say` (6 to 48 words) and, when it shows or says a fact, `proof`:
a list of strings copied word for word from the chapter (leave out `**`), which must contain every ₹ and % figure the scene uses.
A made-up amount for the example person that needs no proof goes in `illustrative` (a list of the figures), used rarely.
Optional `at` (on a scene or an item) is a phrase copied exactly from `say`: the picture appears as it is said. Give every item an `at`.

| kind | what it shows | fields |
| --- | --- | --- |
| `open` | the chapter's own drawing beside a big line. First scene only | `title` (question or hook, up to 60 characters), `sub` optional |
| `talk` | a person with a speech bubble | `who`, `name` (such as "Meet Farah"), `bubble` (up to 80), `prop` optional |
| `big` | one huge figure with a drawing | `value` (up to 16), `label` (44), `prop`, `title` optional, `sub` optional. Say the figure early |
| `bars` | 2 to 5 bars to compare | `title`, items: `label` (26), `value` (16), `size` (number), `strong` on the one that matters |
| `versus` | two halves of the screen | 2 items: `prop`, `label`, optional `value`, `sub` (44), `mark` (`tick` or `cross`) |
| `steps` | a path with 2 to 4 stops | `title`, items: `prop`, `label` (26), optional `value` (16) |
| `split` | one bar cut into 2 to 4 parts | `title`, items: `prop`, `label`, `value`, `size` |
| `grow` | 2 to 4 plants of rising height | `title`, items: `label`, `value`, `size` |
| `myth` | a wrong line, a cross, then the right line | `wrong` (70), `right` (80), `prop` optional, `at` for when the right line is said |
| `date` | a calendar page | `month`, `day` (number, or a short word), `label`, `prop` and `sub` optional |
| `flow` | 2 or 3 drawings joined by arrows | `title`, items: `prop`, `label`, optional `value` |
| `guard` | 2 to 4 things on the left, one protector on the right | `prop`, `label`, `title` optional, items: `prop`, `label` |
| `list` | a sheet of paper that gets ticked | `title`, `prop` optional, items: `label` only |
| `close` | dark ending. Last scene only | `title` (one thing to do), `sub` "The full chapter is on this page", `cast` optional (3 people) |

Never use the same kind twice in a row, or more than twice in one film. At most one `list`.

Drawings: `coin`, `coins`, `coins_small`, `plant`, `sprout`, `tree`, `house`, `flats`, `paper`, `signed`, `bill`, `phone`, `phone_alert`, `phone_pay`, `shield`, `umbrella`, `card`, `car`, `bus`, `suitcase`, `calculator`, `bank`, `clock`, `cap`, `heart`, `lock`, `key`, `calendar`, `warning`, `envelope`, `jar`, `shop`, `tick`, `cross`, `pram`, `plane`, `globe`, `hospital`, `gift`, `piggy`, `laptop`, `books`, `scales`, `chart_up`, `chart_down`, `magnifier`, `bell`, `lamp`, `flowers`, `safe`, `gold`, `trap`, `beach`, `tools`, `court`, `food`, `handover`, `asha`, `kabir`, `farah`, `arjun`, `meena`, `joseph`.
