from selenium.webdriver.common.by import By


def text(browser, selector):
    return browser.find_element(By.CSS_SELECTOR, selector).text


def order(browser, product_id, quantity):
    row = browser.find_element(By.ID, f"product-{product_id}")
    field = row.find_element(By.NAME, "quantity")
    field.clear()
    field.send_keys(str(quantity))
    row.find_element(By.TAG_NAME, "button").click()
    return text(browser, "#message")


def test_catalogue_is_shown(browser):
    assert browser.title == "DevOps Shop"
    names = [n.text for n in browser.find_elements(By.CSS_SELECTOR, "#products .name")]
    assert names == ["Laptop", "Phone", "Headphones"]


def test_order_reduces_stock_and_is_listed(browser):
    before = int(text(browser, "#product-1 .stock"))
    assert order(browser, 1, 2) == "Order placed"
    assert int(text(browser, "#product-1 .stock")) == before - 2
    assert "Laptop 2 $2000" in text(browser, "#orders .order")


def test_order_above_stock_is_rejected(browser):
    before = text(browser, "#product-2 .stock")
    assert order(browser, 2, 99999999) == "Not enough stock"
    assert text(browser, "#product-2 .stock") == before
