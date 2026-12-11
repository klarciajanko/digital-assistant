
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "https://myworkplace.oneadvanced.com/cloud-education/timelog"

profile = (
    Path(os.environ["LOCALAPPDATA"])
    / "DigitalAssistant"
    / "browser-profile"
)


def type_into(locator, text):
    locator.click()
    locator.press("Control+A")
    locator.press("Backspace")
    locator.press_sequentially(text, delay=40)
    locator.press("Tab")


with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=str(profile),
        headless=False
    )

    page = context.pages[0]
    page.goto(URL)

    input("Open the Add Hours form manually, then press Enter...")

    drawer = page.locator(".mds-drawer[role='complementary']")

    try:
        print("1. Filling date...")
        date_input = drawer.locator("#activity-date")
        type_into(date_input, "07/12/2026")
        print("Date:", date_input.input_value())

        print("2. Filling start time...")
        time_input = drawer.locator("#activity-start-time")
        type_into(time_input, "09:30")
        print("Time:", time_input.input_value())

        print("3. Filling hours...")
        hours_input = drawer.locator("#hours input")
        type_into(hours_input, "3")
        print("Hours:", hours_input.input_value())

        print("4. Filling minutes...")
        minutes_input = drawer.locator("#minutes input")
        type_into(minutes_input, "0")
        print("Minutes:", minutes_input.input_value())

        print("5. Selecting activity type...")
        drawer.locator(".mds-select .mds-select__label").click()

        page.get_by_role(
            "option",
            name="Traditional face-to-face session",
            exact=True
        ).click()

        print("6. Filling impact...")
        drawer.locator("#impact").fill(
            "TEST ONLY - DO NOT SUBMIT"
        )

        print("SUCCESS: All fields populated.")

    except Exception as error:
        print("\nAUTOFILL FAILED:")
        print(error)

    input("\nInspect the form, then press Enter to close.")
    context.close()
