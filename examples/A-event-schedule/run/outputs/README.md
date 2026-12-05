# Lantern Lane Arts Weekend: schedule page

## Put it online
Upload these to any static web host (Netlify, GitHub Pages, your site's file manager), keeping the folder layout:

- `index.html`
- `events.json`
- `assets/` (styles, script, fonts, icons, share image)

`dev/` and `tests/` are only for checking and rebuilding. They don't need to be uploaded.

**One edit once you know the address:** in `index.html`, change `og:image` and `twitter:image` to the full URL of
`assets/og-image.png` (for example `https://example.org/schedule/assets/og-image.png`). Some apps, such as Facebook and
WhatsApp, only show the preview picture when the full address is given.

## Change the programme
Edit `events.json` and upload it again. The page builds the filters (days, types, venues) and the counts from that file,
so new venues or types appear on their own. Each event needs `day`, `start` and `title`; `end`, `type`, `venue`
and `description` are optional. Times are 24-hour `HH:MM`.

If the dates change, also update the dates in the `<title>`/`description`/`og:` tags at the top of `index.html`
(link previews can't run the page's script), then run `python dev/make_images.py` to redraw the share image.

## Preview on your own computer
Opening `index.html` by double-clicking won't load the events, because browsers block that. Instead, in this folder run:

    python -m http.server

and open http://localhost:8000.

## How filters are remembered
The chosen filters are saved in the address, e.g. `?day=saturday&type=music,family&venue=courtyard`. Refreshing keeps
them, and sharing that link opens the same view. "Clear" returns to the full programme.

## Checks
`python dev/check_page.py` opens the page in a headless browser and checks every filter combination against
`events.json`. It also covers reload, keyboard use, phone widths, the empty and error screens, and colour contrast.
Screenshots go to `dev/screens/`.
