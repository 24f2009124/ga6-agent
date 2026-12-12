from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE = Path("browser-profile")
URL = "https://exam.sanand.workers.dev/tds-2026-09-ga6"

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE),
        headless=False,
        viewport={"width": 1440, "height": 1000},
    )

    page = context.pages[0] if context.pages else context.new_page()
    page.goto(URL, wait_until="domcontentloaded")

    print("Browser opened. Log in to your IITM account manually.")
    print("After login, leave the browser open and return here.")

    input("Press ENTER here after confirming you are logged in...")

    print("Current page:", page.url)
    print("Browser profile saved.")

    context.close()
