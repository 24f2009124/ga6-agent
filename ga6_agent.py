import os
from dotenv import load_dotenv

load_dotenv()
import logging
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

URL = "https://exam.sanand.workers.dev/tds-2026-09-ga6"
PROFILE = Path("browser-profile").resolve()
OUTPUT = Path("detections")
OUTPUT.mkdir(exist_ok=True)

CHECK_INTERVAL = 30
NO_CHART_MARKER = "No chart currently available"
ACCOUNT = os.getenv("GA6_ACCOUNT_EMAIL", "")

logging.basicConfig(
    filename="ga6_agent.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

def inspect_page(page):
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(2000)

    text = page.locator("body").inner_text()

    if ACCOUNT not in text:
        logging.warning("Account email not visible. Login may have expired.")
        return False

    if NO_CHART_MARKER in text:
        logging.info("No chart available yet. Next check in 30 seconds.")
        return False

    # The chart's static heading alone is NOT enough.
    # The availability marker must disappear first.
    if "The chart without a CSV" in text:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        logging.info("POSSIBLE CHART OPENING DETECTED.")

        (OUTPUT / f"{timestamp}.txt").write_text(text)
        (OUTPUT / f"{timestamp}.html").write_text(
            page.content(), encoding="utf-8"
        )

        page.screenshot(
            path=str(OUTPUT / f"{timestamp}.png"),
            full_page=True,
        )

        logging.info("Saved page text, HTML and screenshot.")
        return True

    logging.warning("Unexpected page state: %s", text[:300])
    return False


def main():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE),
            headless=True,
            viewport={"width": 1440, "height": 1000},
        )

        page = context.pages[0] if context.pages else context.new_page()
        page.goto(URL, wait_until="domcontentloaded")

        logging.info("GA6 monitor started.")

        try:
            while True:
                try:
                    if inspect_page(page):
                        logging.info(
                            "Chart detected. Saved evidence; "
                            "waiting for solver integration."
                        )
                        break

                except Exception:
                    logging.exception("Page inspection failed.")

                time.sleep(CHECK_INTERVAL)

        finally:
            context.close()


if __name__ == "__main__":
    main()

