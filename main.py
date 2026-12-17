import json
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

file = Path(__file__).with_name("entries.json")


def load():
    if not file.exists():
        return []

    x = json.loads(file.read_text(encoding="utf-8"))

    if not isinstance(x, list):
        raise ValueError("Invalid data")

    for e in x:
        if not isinstance(e, dict):
            raise ValueError("Invalid entry")
        for k in ("created", "updated", "text", "mood"):
            if not isinstance(e.get(k), str):
                raise ValueError("Invalid field: " + k)

    return x


def save(x):
    with NamedTemporaryFile("w", encoding="utf-8", dir=file.parent, delete=False) as f:
        p = Path(f.name)
        try:
            json.dump(x, f, indent=2, ensure_ascii=False)
            f.write("\n")
        except Exception:
            f.close()
            p.unlink(missing_ok=True)
            raise

    try:
        p.replace(file)
    except OSError:
        p.unlink(missing_ok=True)
        raise


def show(x, q=""):
    q = q.casefold()
    c = 0

    for i, e in enumerate(x, 1):
        if q in e["created"][:10] or q in e["text"].casefold():
            print(f"\n{i}. {e['created']} | Mood: {e['mood']}")
            print(e["text"])

            if e["created"] != e["updated"]:
                print("Edited:", e["updated"])

            c += 1

    if c == 0:
        print("No matching entries." if q else "No entries yet.")


def main():
    x = load()

    while True:
        print("\n1. Add entry")
        print("2. View entries")
        print("3. Edit entry")
        print("4. Search")
        print("5. Exit")

        ch = input("Choose: ").strip()

        if ch == "1":
            t = input("Entry: ").strip()

            if not t:
                print("Entry cannot be empty.")
                continue

            m = input("Mood: ").strip() or "Unspecified"
            d = datetime.now().isoformat(" ", timespec="seconds")

            x.append({
                "created": d,
                "updated": d,
                "text": t,
                "mood": m
            })

        elif ch == "2":
            show(x)
            continue

        elif ch == "3":
            show(x)

            if not x:
                continue

            n = input("Entry number: ").strip()

            if not n.isdigit() or not 1 <= int(n) <= len(x):
                print("Invalid entry number.")
                continue

            e = x[int(n) - 1]

            print("Press Enter to keep the old value.")

            e["text"] = input("Entry: ").strip() or e["text"]
            e["mood"] = input("Mood: ").strip() or e["mood"]

            d = datetime.now()
            e["updated"] = d.isoformat(" ", timespec="seconds")

            if e["updated"] == e["created"]:
                e["updated"] = d.isoformat(" ", timespec="microseconds")

        elif ch == "4":
            q = input("Date (YYYY-MM-DD) or keyword: ").strip()
            show(x, q)
            continue

        elif ch == "5":
            break

        else:
            print("Invalid choice.")
            continue

        save(x)
        print("Entry saved.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        print("Journal error:", e)
    except (KeyboardInterrupt, EOFError):
        print()
