
import time
import hashlib
import json
from pathlib import Path
from backend import nse, bse
from backend.extractor import extract_text
from backend.summarizer import summarize, save_summary
from backend.database import (
    init_db,
    is_processed,
    save_to_db,
    get_summaries
)

INTERVAL = 300

COMPANY_NAMES = {
    "TCS": "Tata Consultancy Services",
    "HDFCBANK": "HDFC Bank",
    "M&M": "Mahindra & Mahindra",
    "SUNPHARMA": "Sun Pharmaceutical Industries",
    "RELIANCE": "Reliance Industries"
}


def get_fingerprint(text):
    normalized = " ".join(text.lower().split())
    return hashlib.sha256(normalized.encode()).hexdigest()


def is_duplicate(fingerprint):
    for item in get_summaries():
        if item["summary"].get("fingerprint") == fingerprint:
            return True

    return False


def process_transcript(path, symbol, source, source_url):
    path = Path(path)

    if is_processed(path.stem):
        print("Already processed:", path.name)
        return

    text = extract_text(path)

    if not text.strip():
        print("Empty transcript:", path.name)
        return

    fingerprint = get_fingerprint(text)

    if is_duplicate(fingerprint):
        print("Duplicate skipped:", path.name)
        return

    path.with_suffix(".txt").write_text(
        text,
        encoding="utf-8"
    )

    output = Path("data/summaries") / f"{path.stem}.json"

    if output.exists():
        summary = json.loads(
            output.read_text(encoding="utf-8")
        )
    else:
        summary = summarize(text)

    summary["company"] = COMPANY_NAMES.get(symbol, symbol)
    summary["nse_symbol"] = symbol
    summary["scrip_code"] = bse.COMPANIES.get(symbol)
    summary["source"] = source
    summary["source_url"] = source_url
    summary["fingerprint"] = fingerprint

    save_summary(summary, path.stem)
    save_to_db(path.stem, summary)

    print("Completed:", symbol)


def check_nse():
    print("\nChecking NSE announcements")

    for symbol in nse.COMPANIES:
        try:
            items = nse.fetch_announcements(symbol)
            transcripts = nse.filter_transcripts(items)

            print(symbol, "Transcripts:", len(transcripts))

            for item in transcripts:
                try:
                    path = nse.download_transcript(item)

                    process_transcript(
                        path,
                        symbol,
                        "NSE",
                        item["attchmntFile"]
                    )

                except Exception as e:
                    print("NSE transcript error:", e)

        except Exception as e:
            print("NSE error:", symbol, e)

        time.sleep(2)


def check_bse():
    print("\nChecking BSE announcements")

    for symbol, code in bse.COMPANIES.items():
        try:
            items = bse.fetch_announcements(code)
            transcripts = bse.filter_transcripts(items)

            print(symbol, "Transcripts:", len(transcripts))

            for item in transcripts:
                try:
                    path = bse.download_transcript(item, symbol)

                    url = (
                        "https://www.bseindia.com/xml-data/"
                        "corpfiling/AttachLive/"
                        + item["ATTACHMENTNAME"]
                    )

                    url_file = Path(path).with_suffix(".url")

                    if url_file.exists():
                        url = url_file.read_text(
                            encoding="utf-8"
                        ).strip()

                    process_transcript(
                        path,
                        symbol,
                        "BSE",
                        url
                    )

                except Exception as e:
                    print("BSE transcript error:", e)

        except Exception as e:
            print("BSE error:", symbol, e)

        time.sleep(2)


def run_once():
    init_db()

    check_nse()
    check_bse()

    print("\nScan completed")
    print("Total summaries:", len(get_summaries()))


def watch():
    print("Concall Intelligence Watcher Started")

    while True:
        try:
            run_once()

        except Exception as e:
            print("Watcher error:", e)

        print("Next scan in 5 minutes")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        watch()
    except KeyboardInterrupt:
        print("\nWatcher stopped")
