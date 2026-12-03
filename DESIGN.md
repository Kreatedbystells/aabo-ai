# DESIGN.md — Aabo AI

The durable visual system for the Aabo AI interface (`app/index.html`, served by `app.py`).
Written after the rebuild, from the built world. It is development material: none of it is
copied into the delivered HTML.

## Surface mode

**Operate.** The visitor comes to get one job done — paste an address, read the verdict, see the
evidence. The world lends four things and only these: type, palette, density, and one signature
move. Layout, navigation and controls are the standard ones a visitor already knows.

## The world

A **measurement record**: the printed report a laboratory or an examining body issues about a
specimen. It is a document of measurement and determination — not an instrument, not a console,
not a terminal. Chosen because the page's real content *is* a panel of measurements with a
determination on top, and because it belongs to the audience's everyday world (everyone in Lagos
has read a test result or an answer sheet) rather than to the category's costume (dark navy,
shield, radar, terminal green).

The page this category always ships — near-black ground, one neon accent, a glowing shield, a
giant green/red verdict — and its predictable opposite — warm cream, an italic display serif, a
terracotta accent, editorial restraint — are both the rut. Neither is used.

## Tokens

Ground `--ground:#f4f5f6` (cool machine white), surface `--paper:#ffffff`, ink `--ink:#12131a`,
secondary `--ink-2:#3d4150`, labels `--ink-3:#666c7d`, rules `--rule:#dce0e4` / `--rule-2:#b9bfc6`.
Committed colour `--violet:#452f7d` (flat duplicator ink; no gradient anywhere), hover `--violet-2:#5b41a0`.
State colours carry meaning only: `--red:#a81d16`, `--green:#14624a`, `--amber:#7d5200`, each with a
tint and a rule tone. Radii 2px. Depth is rules and hairlines; the only shadows are 1px.

## Type

Display and all prose: `"Avenir Next", Avenir, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif`.
Data, identifiers, addresses and every figure: `ui-monospace, "SF Mono", Menlo, Consolas, monospace`
with `font-variant-numeric: tabular-nums`. Rule: prose in the sans, measurements in the mono.
Scale 9.5 / 10.5 / 11.5 / 12.5 / 13.5 / 15 / 17 / 21 / 28 / 40 px. Spacing 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64.

## Signature move

**The reading is drawn on the string.** The address is set as one specimen line of monospaced
tokens; every measurement that registered is marked at the exact place in the string it was taken
from, with a superscript carrying that measurement's number in the panel below. Sums that cover
the whole address (the two length measures) carry no mark, and the legend says why. Hovering a
panel row highlights the token it was read from. The marks are driven by the values the model
actually saw — never by a guess about what an address looks like.

## Regions

Shell: a solid violet top bar (brand, live model line). Ask: a ruled address field with a violet
button, then a ruled list of three labelled specimen addresses, then a three-line standing key.
Result: a determination band in the state's colour (verdict word, p(phishing), confidence, read
time, model, and the domain-only reading where it exists), the address with its registrable domain
emphasised, a printed scale with the 0.50 boundary named, one line on the confidence/probability
identity, then the reputation notice. Then the specimen block (annotated address + the three-column
measurement panel), the weighted evidence table, and the ruled scan log. Footer: a short ruled key
of four terms, the four trust figures with their qualifiers, and the model footnote.

## Honesty strings

These must survive any future redesign: *no third parties* · *Scoring happens on this site's own
server* · *not a durable record* · *(best case)* · *112,433 domains reported as hostile* ·
*a phishing URL from a feed* · *scans in this log* · *No page behind the link is ever fetched*.
These must stay absent: *nothing leaves this machine* · *no network request of any kind* · *offline* ·
*nothing tracked* · *stored locally* · *on a blocklist*.
