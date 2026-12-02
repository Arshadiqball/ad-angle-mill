# ad-angle-mill

One product page becomes ten ads. Each ad has a hook, a proof sentence copied from the page, an objection, and primary text already cut at the visible character limit.

The script is the gate. A claim that is not a sentence on the page fails.

## Hard rule

Every claim is a sentence from the page. Primary text is at most 125 characters unless a different limit is set. A number, a "best", or a guarantee that the page does not say is rejected.

## Install

```bash
npx skills add Arshadiqball/ad-angle-mill
```

Manual:

```bash
cp -r skills/ad-angle-mill ~/.claude/skills/ad-angle-mill
```

## Command

```bash
python skills/ad-angle-mill/scripts/angles.py check skills/ad-angle-mill/examples/angles.json
```

Exactly ten angles. Hooks are unique. `proof` and every entry in `claims` must match a sentence on the page, ignoring case and the final period.

## Test

```bash
python -m unittest discover -s tests -v
```

Python 3.11 or newer. The standard library is enough.

## What it does not do

It does not log into Meta, TikTok, or an ad account, and it does not publish the ads.
