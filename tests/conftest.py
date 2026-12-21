import os
from pathlib import Path

import pytest
from selenium import webdriver


@pytest.fixture
def browser():
    driver = webdriver.Remote(os.environ["SELENIUM_URL"], options=webdriver.ChromeOptions())
    driver.implicitly_wait(5)
    driver.get(os.environ["APP_URL"])
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot whenever a test fails."""
    report = (yield).get_result()
    if report.when == "call" and report.failed and "browser" in item.funcargs:
        folder = Path("reports/screenshots")
        folder.mkdir(parents=True, exist_ok=True)
        item.funcargs["browser"].save_screenshot(str(folder / f"{item.name}.png"))
