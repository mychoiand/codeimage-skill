# Templates (same content as `codeimg.py templates`)

**English** · [한국어](templates.ko.md)

Every template follows the theme (mode · accent · font) and re-arranges itself for 16:9 · 9:16 · 1:1 · 4:5. Text shrinks to fit its box. The field notes below are the Korean header comments of each template file, translated.

## bars
Horizontal bar chart (value comparison). Bar length is the real value ratio — never invent values.
data: title · kicker · bars (required, [{label, value (number), display (text to show, default value), note}]) · unit (suffix)
      caption (source · conditions) · highlight (bar number to emphasise, 1-based; default the largest) · max (scale maximum, default the largest value)

## compare
Comparison cards, 2–3 columns (stacked on tall screens).
data: title · kicker · columns (required, [{title, items: [text…], tag (small label above)}]) · pick (column number to emphasise, 1-based) · caption

## flow
Flow diagram: 2–6 steps joined by arrows (left→right on wide screens, top→bottom on tall ones). Notes containing a formula (=, ×, +, −) stay on one line and shrink instead of wrapping.
data: title · kicker · steps (required, [{label, note}] — label ~12 chars, note ~24 chars) · caption · active (step to emphasise, 1-based)

## list
Numbered list / summary card (key points, checklist). More than 5 items → two columns on wide screens.
data: title · kicker · items (required, strings or {title, note}, 2–8) · caption · numbered (default true — false shows check marks)

## plate
Text-free background (video, slide or card backdrop). Use instead of AI backgrounds. Same seed → same picture.
data: style — SVG: mesh | waves | grid | rings | dots | rays | blocks (default mesh)
             GPU shader: gradient | aurora | silk | nebula | liquid | topo (aurora · nebula look best with theme mode dark)
      seed (number or text) · texture (paper | linen | concrete | noise | clouds | marble — optional surface on top)
      quiet (left | right | top | bottom | none — calm the side where text goes, default left) · intensity (0.3–1, default 0.8)
Colours come from the theme's bg · accent · accent2 · accent3 (theme.mode dark gives a dark background).

## quote
Quote / one-sentence emphasis card.
data: quote (required) · highlight (part to emphasise) · by (speaker · source) · role (title · description) · image (background picture "@shotId" · path) · shade (darkening over the image 0–0.9, default 0.62)

## stat
One big number (key figure card, shorts cover).
data: value (required, e.g. "95.26%") · label (what the number means) · kicker · context (one or two lines) · source (small, at the bottom)
      trend (up | down — small arrow) · image (background picture "@shotId" · path, darkened so text stays readable)

## thumbnail
Thumbnail · cover · hero image. Big title + art (abstract shapes, a picture, or a cut-out subject). Text auto-fits its box.
data: title (required) · highlight (part of the title in the accent colour) · kicker (small header) · subtitle · badge (pill label)
      layout (split | bold | center | poster, default split) · title_style (plain | shadow | outline | marker, default shadow)
      image (picture: "@shotId" or a path) · image_fit (cover | contain) · subject (cut-out PNG placed over the layout: "@shotId" or a path)
      chips (["text", …] or [{text, sub}] — token-style chips) · sticker (tilted sticker text) · number (big number on the shapes)
      footer (small text at the bottom) · seed (shape layout) · grain (texture opacity 0–0.2, default 0.05) · glow (soft background, default true)
      background (GPU shader behind everything: gradient | aurora | silk | nebula | liquid | topo) · texture (paper | linen | concrete | noise | clouds | marble)
