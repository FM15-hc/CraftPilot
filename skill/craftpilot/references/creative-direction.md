# Creative direction

Taste words are requests for specific, visible decisions. Make those decisions explicit, build them, test the behaviour, and leave matters of taste to a person.

## 1. Choose audience and direction

- **Audience:** who uses it, on which device, in what situation, and what they want in the first ten seconds.
- **Direction:** one sentence describing the concept, plus the palette, type and motion choices that carry it.
- State both briefly when handing over, so the person can redirect.

## 2. Translate taste words into choices

| Word | Choices a person can see or experience |
|---|---|
| premium | restraint; generous spacing; a limited palette with one accent; strong type hierarchy; real content, no filler; precise alignment; subtle, fast motion |
| cinematic | deliberate pacing; strong contrast and light; large imagery or type; sequenced reveals; sound or motion with intent; respects reduced-motion settings |
| intuitive | the main action is visible without instructions; labels use the visitor's words; current state is always shown; changes are reversible; no dead ends |
| playful | rounded or hand-made forms; surprising but legible colour; micro-interactions that reward input; friendly copy |
| trustworthy | plain language; visible sources and contact; consistent layout; no dark patterns; accessible contrast |
| fun (games) | a core loop that is playable in seconds; clear feedback for every input; rising challenge; a short time to retry |

Pick the few choices that matter most for this audience. Write each as something observable ("the active filter is shown as a filled chip and in the result count").

## 3. Craft baseline for interfaces

- Text contrast at least 4.5:1 and a visible focus style on every control.
- A type scale with clear steps; a comfortable line length of 45–75 characters.
- Layout that works from about 360 px wide upward.
- Designed empty and error states written in plain words, each with a way out ("Clear filters").
- Motion that respects `prefers-reduced-motion`.
- Use believable content from the person's materials; do not use lorem ipsum.

## 4. Test observable behaviour, reserve taste

- Test what can be observed: the journey works, state persists, the layout holds, contrast passes, and the keyboard works. See verification.md.
- Do not claim it *is* beautiful, fun, or clear. Name the specific judgments a person should make and how ("Show it to a first-time visitor: can they find Saturday's music within ten seconds?").
- When explaining a design choice, point to what is visible on screen and the reason for it.
