# Offline Revision Cards

An AI-generated portfolio demo. List due study questions, reveal an answer, and rate your recall. Uses sample networking flashcards, no network or account.

## Windows quick start

Run from this folder with Python 3.9+ in PowerShell:

```powershell
py cards.py sample.json --today 2026-12-17 due
py cards.py sample.json show tcp
py cards.py sample.json --today 2026-12-17 rate tcp remembered updated.json
py -m unittest -v
```

The first command lists only the TCP question. The second reveals “An ordered, reliable byte stream.” The third prints `tcp: next review 2026-12-20`. For subsequent reviews, use the saved deck as input and a **new** output filename. Without `--today`, reviews use your computer’s local date.

Remembered cards progress through 1, 3, 7, 14 and 30 day intervals. An “again” rating resets the card to the first stage and makes it due tomorrow. Each output is a separate snapshot: no overwrite, sync, import wizard, or scientifically validated adaptation. Use only sample or non-sensitive study material.
