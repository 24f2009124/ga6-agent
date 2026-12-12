from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=str(Path("browser-profile").resolve()),
        headless=False,
        viewport={"width": 1440, "height": 1000},
    )

    page = context.pages[0] if context.pages else context.new_page()
    page.goto(
        "https://exam.sanand.workers.dev/tds-2026-09-ga6",
        wait_until="domcontentloaded"
    )

    page.wait_for_timeout(4000)

    print("URL:", page.url)
    print("PAGE TITLE:", page.title())
    print("PAGE TEXT:")
    print(page.locator("body").inner_text()[:3000])

    input("\nPress ENTER to close the browser...")
    context.close()
