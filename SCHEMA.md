# Edition schema

```json
{
  "date": "2026-12-07",
  "generated_at": "2026-12-07T11:30:00Z",
  "sections": [
    { "id": "packaging", "title": "Advanced packaging",
      "stories": [ { "headline": "", "summary": "", "why": "", "source": "", "url": "https://..." } ] },
    { "id": "chips", "title": "Semiconductor industry", "stories": [ { "headline": "", "summary": "", "source": "", "url": "" } ] },
    { "id": "visa", "title": "Immigration & visa", "stories": [] },
    { "id": "world", "title": "US & world", "stories": [] },
    { "id": "india", "title": "India: politics & policy", "right": [], "left": [] },
    { "id": "mumbai", "title": "Mumbai", "stories": [] }
  ],
  "panchang": { "tithi": "", "nakshatra": "", "paksha": "", "masa": "", "coming_up": [ { "date": "2026-12-10", "name": "" } ] },
  "deep_dive": null
}
```

`deep_dive` (Mondays only, otherwise `null`):

```json
{ "title": "", "intro": "",
  "papers": [ { "title": "", "venue": "", "url": "", "explainer": "", "takeaway": "" } ],
  "concept": { "name": "", "explainer": "" },
  "question": "" }
```

`why` is only used in the packaging section. All text is plain text (no HTML, no markdown). URLs must start with https://.
