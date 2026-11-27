
import requests
from pathlib import Path
from datetime import datetime, timedelta
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://www.bseindia.com"

API_URL = (
    "https://api.bseindia.com/BseIndiaAPI/"
    "api/AnnSubCategoryGetData/w"
)

COMPANIES = {
    "TCS": "532540",
    "HDFCBANK": "500180",
    "M&M": "500520",
    "SUNPHARMA": "524715",
    "RELIANCE": "500325"
}


def create_session():
    session = requests.Session()

    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Referer": BASE_URL + "/",
        "Accept": "application/json,application/pdf,*/*",
        "Accept-Language": "en-US,en;q=0.9"
    })

    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504]
    )

    session.mount("https://", HTTPAdapter(max_retries=retry))

    return session



def fetch_announcements(scrip_code):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.bseindia.com/",
        "Accept": "application/json"
    }

    params = {
        "pageno": 1,
        "strCat": "-1",
        "strPrevDate": "20261001",
        "strScrip": scrip_code,
        "strSearch": "P",
        "strToDate": datetime.now().strftime("%Y%m%d"),
        "strType": "C",
        "subcategory": "-1"
    }

    response = requests.get(
        API_URL,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json().get("Table", [])

def filter_transcripts(items):
    results = []

    for item in items:
        text = " ".join(
            str(item.get(key) or "")
            for key in [
                "HEADLINE",
                "NEWSSUB",
                "ATTACHMENTNAME"
            ]
        ).lower()

        if "transcript" in text and item.get("ATTACHMENTNAME"):
            results.append(item)

    return results


def download_transcript(item, symbol):
    folder = Path("data/transcripts")
    folder.mkdir(parents=True, exist_ok=True)

    filename = Path(item["ATTACHMENTNAME"]).name

    path = folder / f"BSE_{symbol}_{filename}"

    if path.exists():
        return path

    with create_session() as session:
        for location in ["AttachLive", "AttachHis"]:
            url = (
                f"{BASE_URL}/xml-data/corpfiling/"
                f"{location}/{filename}"
            )

            response = session.get(url, timeout=60)

            if response.status_code == 404:
                continue

            response.raise_for_status()

            if not response.content.startswith(b"%PDF"):
                continue

            path.write_bytes(response.content)

            item["source_url"] = url

            path.with_suffix(".url").write_text(
                url,
                encoding="utf-8"
            )

            print("Downloaded:", path.name)

            return path

    raise ValueError("PDF unavailable in live and archive folders")


if __name__ == "__main__":
    for symbol, code in COMPANIES.items():
        try:
            items = fetch_announcements(code)
            transcripts = filter_transcripts(items)

            print(symbol, "Transcripts:", len(transcripts))

            for item in transcripts:
                try:
                    download_transcript(item, symbol)
                except Exception as e:
                    print("Download failed:", e)

        except Exception as e:
            print(symbol, "Error:", e)
