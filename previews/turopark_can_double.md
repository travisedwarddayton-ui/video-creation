# PREVIEW — "How Turó Park CAN double their onboarding"

> Dry-run artifact. Nothing sent to Descript yet. Approve → the same payloads below get
> POSTed (import → agent → publish). Format: 4:5 (1080×1350), ~75s, beach-sandwich.
> Media keys are placeholders to be filled from Taildrop B-roll + screen captures.

---

## 1. Narration / script  *(what's spoken + burned-in captions)*

**[0:00–0:06 · COLD OPEN — beach, to camera]**
> "A clinic in Barcelona gets praised for its doctors — and loses patients at the front
> desk. Here's how it could onboard *twice* as many. On paper."

**[0:06–0:20 · TURN — beach b-roll + VO, real quotes on screen]**
> "I read 78 of Turó Park's reviews. The doctors? Loved. But look at the front door:
> *'they booked the same time with 3 people.'* *'they'd see my WhatsApp and never reply.'*
> *'12 emails, no refund.'* These aren't medical problems. They're intake problems —
> and every one is a patient who wanted to pay, and walked."

**[0:20–0:58 · PROOF — screen: the Front Desk graph solving each pain]**
> "So here's the fix — one AI front desk, five jobs:
> ① Booking with *real* slots — no more phantom appointments.
> ② Every message answered in seconds, in English, French, or Spanish.
> ③ Confirmations and reminders, automatically — no more silent 30-minute waits.
> ④ Refund status answered instantly — no black hole.
> ⑤ Every price up front — no surprise charges.
> And anything clinical? It goes straight to the team. The AI knows its limits."

**[0:58–1:12 · PAYOFF + CTA — beach, to camera]**
> "That's the onboarding leak, closed. Built once, runs in any clinic. If you run a
> practice and your front desk sounds like those reviews — the link's below. Let's double
> your onboarding too."

---

## 2. Underlord prompt  *(POST /jobs/agent — one-shot)*

```
You are editing a 4:5 vertical LinkedIn video (~75 seconds) for an AI consultant's brand.
Apply these edits in one pass:

1. Remove all filler words and long pauses; tighten the whole cut to 70–78 seconds.
2. Apply Studio Sound to every spoken clip (beach audio is noisy).
3. Burn in captions, karaoke style, high-contrast, positioned in the lower third —
   the video must read fully muted.
4. Keep the on-screen review quotes (0:06–0:20) as large pull-quote text overlays,
   one at a time, each held ~3 seconds.
5. During the PROOF section (0:20–0:58), keep the screen-capture of the graph as the
   main frame; overlay the five numbered labels ①–⑤ in sync with the narration beats.
6. Hold the phrase "double their onboarding" on screen for 3 seconds in the payoff.
7. Color: warm Mediterranean grade (sand/sea-blue/sunset). Keep cuts punchy.
Do not add stock music over the talking-head segments; light ambient bed under b-roll only.
```

---

## 3. Composition payload  *(POST /jobs/import/project_media)*

```json
{
  "project_name": "turopark-can-double-onboarding-LI",
  "add_media": {
    "cold_open.mp4":   { "content_type": "video/mp4", "file_size": 0 },
    "broll_beach.mp4": { "content_type": "video/mp4", "file_size": 0 },
    "reviews_stills":  { "content_type": "video/mp4", "file_size": 0 },
    "graph_demo.mp4":  { "url": "https://<firebase>/turopark-frontdesk-demo.mp4" },
    "outro_cta.mp4":   { "content_type": "video/mp4", "file_size": 0 }
  },
  "add_compositions": [
    {
      "name": "turopark-CAN-4x5",
      "width": 1080,
      "height": 1350,
      "frame_rate": 30,
      "clips": [
        { "media": "cold_open.mp4" },
        { "media": "reviews_stills" },
        { "media": "graph_demo.mp4" },
        { "media": "outro_cta.mp4" }
      ]
    }
  ]
}
```
*(`broll_beach.mp4` is overlaid via the agent prompt during the TURN section; the
`file_size: 0` placeholders get real values when the Taildrop clips land — the import then
returns signed `upload_url`s to PUT the bytes to.)*

---

## 4. Publish call  *(POST /jobs/publish — after agent edit completes)*

```json
{ "project_id": "<from import>", "media_type": "Video", "resolution": "1080p", "access_level": "unlisted" }
```

## Cost gate
- Import: media-seconds only · Agent edit: ~30–40 `ai_credits` (per the API) · Publish: render time.
- **This preview spent none of it.** Approval here is the only thing that authorizes the spend.
