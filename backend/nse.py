
import requests
from pathlib import Path
from datetime import datetime, timedelta
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://www.nseindia.com"

COMPANIES = [
    "TCS",
    "HDFCBANK",
    "M&M",
    "SUNPHARMA",
    "RELIANCE"
]


def create_session():
    session = requests.Session()

    session.headers.update({
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json,text/html,*/*",
        "Referer": BASE_URL
    })

    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504]
    )

    session.mount("https://", HTTPAdapter(max_retries=retry))

    return session


def fetch_announcements(symbol):
    with create_session() as session:
        session.get(BASE_URL, timeout=30)

        params = {
            "index": "equities",
            "symbol": symbol,
            "from_date": (
                datetime.now() - timedelta(days=90)
            ).strftime("%d-%m-%Y"),
            "to_date": datetime.now().strftime("%d-%m-%Y")
        }

        response = session.get(
            f"{BASE_URL}/api/corporate-announcements",
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()


def filter_transcripts(items):
    results = []

    for item in items:
        text = " ".join(
            str(item.get(key) or "")
            for key in ["desc", "attchmntText", "attchmntFile"]
        ).lower()

        if "transcript" in text and item.get("attchmntFile"):
            results.append(item)

    return results


def download_transcript(item):
    folder = Path("data/transcripts")
    folder.mkdir(parents=True, exist_ok=True)

    symbol = item["symbol"]
    seq_id = item["seq_id"]

    path = folder / f"{symbol}_{seq_id}.pdf"

    if path.exists():
        return path

    with create_session() as session:
        response = session.get(
            item["attchmntFile"],
            timeout=60
        )

        response.raise_for_status()

        if not response.content.startswith(b"%PDF"):
            raise ValueError("Invalid PDF")

        path.write_bytes(response.content)

    print("Downloaded:", path.name)

    return path


if __name__ == "__main__":
    for symbol in COMPANIES:
        try:
            items = fetch_announcements(symbol)
            transcripts = filter_transcripts(items)

            print(symbol, "Transcripts:", len(transcripts))

            for item in transcripts:
                try:
                    download_transcript(item)
                except Exception as e:
                    print("Download failed:", e)

        except Exception as e:
            print(symbol, "Error:", e)
