I've built the schedule page. It's `index.html` plus an `assets/` folder, and it reads your `events.json` directly; I haven't changed that file. To update the programme, you just edit `events.json` and upload it again.

**How it works**
- **Filters:** "Day" lets people pick both days, Saturday or Sunday. For type of event and venue they can pick as many as they like. Each option shows how many events it would give, so people can see dead ends before they hit one.
- **Refresh:** the chosen filters are saved in the page address (e.g. `?day=saturday&type=music,family`). Refreshing keeps them, and a shared link opens with the same filters.
- **No matches:** the page lists the filters that clash, offers one-tap ways out such as "Any venue (1)", and has a "Clear all filters" button.
- **Phones vs laptops:** on a phone, the type and venue options sit in swipeable rows and the event count stays pinned at the top while scrolling. On a laptop, the filters sit in a sidebar.
- **During the weekend:** events are marked "On now" or "Finished" using the visitor's own phone clock.
- **Sharing:** there's a "Share the schedule" button, a preview picture for links posted in WhatsApp, Facebook and similar apps, a home-screen icon, and a clean printed version.

**The look:** lanterns at dusk. A string of glowing paper lanterns sways gently over a deep-indigo sky, above a paper-cut street outline. The schedule sits below on warm paper, with one colour per event type (always shown with a text label too). The swaying stops for people whose device is set to reduce motion. The headline font (Fraunces, free licence) is stored with the page rather than loaded from Google.

**Testing:** I ran 220 automated checks in Chromium, and all pass.
- All 102 filter combinations I tried show exactly the events I worked out separately from `events.json`.
- Filters survive a refresh, and the whole page works by keyboard alone.
- At phone widths of 360 and 390px nothing scrolls sideways and every button is a comfortable size to tap.
- The empty and error screens work, including "Try again".
- Text contrast passes the standard accessibility level everywhere (lowest is 5.25:1 against a minimum of 4.5).

I didn't test in Safari, on a real iPhone or in Firefox. I also only tested the copy-link fallback of the Share button, not the phone's own share menu.

**What you need to do**
1. **Preview address:** once the page has a web address, put the full address of the preview picture into the two `og:image`/`twitter:image` lines at the top of `index.html`. Some apps, such as Facebook and WhatsApp, may not show the picture otherwise.
2. **Local preview:** double-clicking `index.html` won't show the events, because browsers block that. To preview it on your computer, run `python -m http.server` in the folder and open http://localhost:8000. It works normally once it's on a website.
3. **iPhone check:** take a quick look on a real iPhone.

Whether it feels like your festival is your call. One quick test: ask someone new to it to find Saturday's family events. Screenshots are in `dev/screens/`, and `README.md` covers hosting, updating and re-running the checks.

You can delete the `tests/` folder and `dev/debug_retry.py`; they're leftover helper scripts I wasn't allowed to remove.