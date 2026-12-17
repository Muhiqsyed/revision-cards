"""Offline review planner for a small JSON deck."""
import argparse
from datetime import date, timedelta
import json
from pathlib import Path

INTERVALS = (1, 3, 7, 14, 30)

def load(path):
    deck = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(deck, list):
        raise ValueError("deck must be a list")
    seen = set()
    for card in deck:
        if not isinstance(card, dict) or set(card) != {"id", "question", "answer", "due", "stage"}:
            raise ValueError("each card needs id, question, answer, due and stage")
        for field in ("id", "question", "answer", "due"):
            value = card[field]
            if not isinstance(value, str) or not value.strip() or not value.isprintable():
                raise ValueError(f"{field} must be printable nonempty text")
        if card["id"] in seen:
            raise ValueError("duplicate card ID")
        seen.add(card["id"])
        date.fromisoformat(card["due"])
        if type(card["stage"]) is not int or not 0 <= card["stage"] < len(INTERVALS):
            raise ValueError("invalid stage")
    return deck

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("due")
    show = sub.add_parser("show")
    show.add_argument("id")
    rate = sub.add_parser("rate")
    rate.add_argument("id")
    rate.add_argument("result", choices=("again", "remembered"))
    rate.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        deck = load(args.deck)
        if args.command == "due":
            due = sorted((c for c in deck if date.fromisoformat(c["due"]) <= args.today),
                         key=lambda c: (date.fromisoformat(c["due"]), c["id"]))
            for card in due:
                print(f'{card["id"]}: {card["question"]}')
            if not due:
                print("Nothing due.")
            return
        card = next((c for c in deck if c["id"] == args.id), None)
        if card is None:
            raise ValueError("unknown card ID")
        if args.command == "show":
            print(card["answer"])
            return
        if date.fromisoformat(card["due"]) > args.today:
            raise ValueError("card is not due yet")
        remembered = args.result == "remembered"
        days = INTERVALS[card["stage"]] if remembered else 1
        card["stage"] = min(card["stage"] + 1, len(INTERVALS) - 1) if remembered else 0
        card["due"] = (args.today + timedelta(days=days)).isoformat()
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(deck, indent=2) + "\n")
        print(f'{card["id"]}: next review {card["due"]}')
    except (ValueError, OSError, OverflowError) as exc:
        parser.exit(2, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
