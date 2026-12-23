"""Score photo reading against live Gemini. Sends your photos to Google and may cost money, so it needs --live and your own key.

Folder layout (keep it out of the repository, because textbook pages are copyrighted):
  photos/truth.csv     columns: file,question   (one row per question; type the question exactly as printed)
  photos/page1.jpg ...

  .venv\\Scripts\\python scripts\\photobench.py photos --live
"""
import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svaraganit.diagrams import ImageError  # noqa: E402
from svaraganit.genai_gateway import GenAIError, GenAIGateway  # noqa: E402
from svaraganit.photo import _tokens, compare, read_photo  # noqa: E402

MEANING = {
    "right": "read correctly, both readings agreed",
    "asked": "readings differed and the right text was one of the choices",
    "refused": "marked not clear enough to use",
    "missed": "question not found on the page",
    "asked_wrong": "readings differed but the right text was NOT offered",
    "silent_error": "both readings agreed on WRONG text: the dangerous case",
}


def keys(text):
    return [t.key for t in _tokens(text)]


def outcome(truth, questions):
    """What a learner would have met for one printed question."""
    def first(q):
        return "".join(s.text or f" {s.options[0]} " for s in q.segments)

    best = max(questions, key=lambda q: SequenceMatcher(None, keys(truth), keys(first(q)), autojunk=False).ratio(), default=None)
    if best is None or SequenceMatcher(None, keys(truth), keys(first(best)), autojunk=False).ratio() < 0.5:
        return "missed"
    if best.status == "unclear":
        return "refused"
    versions = [""]
    for s in best.segments:
        versions = [v + c for v in versions for c in ([s.text] if not s.options else [f" {o} " for o in s.options])]
    ok = any(not any(x.options for x in compare(truth, v)) for v in versions)
    return ("right" if ok else "silent_error") if best.status == "agreed" else ("asked" if ok else "asked_wrong")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--live", action="store_true", help="agree to send these photos to Google with your key")
    args = ap.parse_args()
    truth = defaultdict(list)
    with open(args.folder / "truth.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            truth[row["file"].strip()].append(row["question"])
    print(f"{len(truth)} photos, {sum(map(len, truth.values()))} questions, at least {2 * len(truth)} requests to Google.")
    genai = GenAIGateway()
    if not args.live or not genai.live_api_available:
        sys.exit("Nothing was sent. Set GEMINI_API_KEY and add --live to run it.")
    tally, failed = Counter(), []
    for i, (name, questions) in enumerate(truth.items()):
        if i:
            time.sleep(6.5)  # two requests a photo, and the server allows 20 a minute
        try:
            result = read_photo((args.folder / name).read_bytes(), "en", genai)
        except (GenAIError, ImageError, OSError) as e:
            failed.append(name)
            print(f"{name}: not scored ({getattr(e, 'code', type(e).__name__)})")
            continue
        for q in questions:
            o = outcome(q, result.questions)
            tally[o] += 1
            print(f"{name}: {o}: {q[:60]}")
    n = sum(tally.values())
    print()
    for k, why in MEANING.items():
        print(f"{tally[k]:4} of {n}  {k:13} {why}")
    if failed:
        print(f"{len(failed)} photo(s) could not be scored and are not in these counts.")
    out = Path(__file__).resolve().parents[1] / "benchmarks" / "photo_results.json"
    out.write_text(json.dumps({"date": time.strftime("%Y-%m-%d"), "model": genai.model_name, "second_model": genai.second_model, "photos_scored": len(truth) - len(failed), "photos_failed": len(failed), "questions": n, "outcomes": {k: tally[k] for k in MEANING}}, indent=2) + "\n", encoding="utf-8")
    print(f"Counts saved to {out.name}.")


if __name__ == "__main__":
    main()
