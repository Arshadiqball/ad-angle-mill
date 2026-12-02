---
name: ad-angle-mill
description: Turns one product page into ten ads whose proof and claims are sentences copied from the page, with primary text cut at the visible character limit. Use when writing Meta, Facebook, Instagram, or TikTok ads, hooks, objections, or primary text.
license: MIT
---

# Ad angle mill

The script is the gate. Every claim is a sentence from the page. The primary text is already cut at the character the feed shows. Default is 125. Do not publish the ads.

## Ask for these inputs

The product page, with the sentences punctuated. Do not add a number, a "best", a guarantee, a cure, or a "#1" that the page does not already say.

## Draft this JSON

```json
{
  "page": "The kettle boils in 90 seconds. The handle stays cool.",
  "visible_limit": 125,
  "angles": [
    {
      "hook": "Still waiting on the kettle?",
      "proof": "The kettle boils in 90 seconds.",
      "objection": "It feels like one more appliance.",
      "primary": "The kettle boils in 90 seconds.",
      "claims": ["The kettle boils in 90 seconds."]
    }
  ]
}
```

Exactly ten angles. Hooks are unique. `proof` is one sentence copied from the page. Every string in `claims` is one sentence copied from the page. `primary` is at most `visible_limit` characters. Leave the limit at 125 unless the user names a different placement.

A number in the hook, the objection, or the primary must already be on the page.

## Check

From this skill directory:

```bash
python scripts/angles.py check angles.json
```

Ship only `angles` when `pass` is true. `rejected` does not ship. If `pass` is false, fix the named angle and run the script again.

## Show this, then stop

For each kept angle: the hook, the objection, the proof sentence, and the primary text with its character count.

Ask: Ship it, or change it?

Do not upload the ads to Meta, TikTok, or an ad account.
