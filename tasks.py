from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive
import os

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(slowmo=100)
    open_robot_order_website()
    orders = get_orders()
    for order in orders:
        close_annoying_modal()
        fill_the_form(order)
        preview_the_robot()
        submit_the_order()
        order_number = get_order_number()
        pdf = store_receipt_as_pdf(order_number)
        screenshot = screenshot_robot(order_number)
        embed_screenshot_to_receipt(screenshot, pdf)
        go_to_order_another_robot()
    archive_receipts()

def open_robot_order_website():
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def get_orders():
    http = HTTP()
    http.download("https://robotsparebinindustries.com/orders.csv", overwrite=True)
    tables = Tables()
    orders = tables.read_table_from_csv(
        "orders.csv",
        columns=["Order number", "Head", "Body", "Legs", "Address"]
    )
    return orders

def close_annoying_modal():
    page = browser.page()
    page.click("text=OK")

def fill_the_form(order):
    page = browser.page()
    page.select_option("#head", str(order["Head"]))
    page.click(f"#id-body-{order['Body']}")
    page.fill("input[placeholder='Enter the part number for the legs']", str(order["Legs"]))
    page.fill("#address", order["Address"])

def preview_the_robot():
    page = browser.page()
    page.click("#preview")

def submit_the_order():
    page = browser.page()
    page.click("#order")
    # Retry if receipt not shown
    while page.locator("#receipt").count() == 0:
        page.click("#order")
        page.wait_for_timeout(500)

def get_order_number():
    page = browser.page()
    return page.locator("#receipt .badge-success").text_content()

def store_receipt_as_pdf(order_number):
    page = browser.page()
    receipt_html = page.locator("#receipt").inner_html()
    pdf = PDF()
    pdf_path = f"output/receipts/{order_number}.pdf"
    os.makedirs("output/receipts", exist_ok=True)
    pdf.html_to_pdf(receipt_html, pdf_path)
    return pdf_path

def screenshot_robot(order_number):
    page = browser.page()
    screenshot_path = f"output/screenshots/{order_number}.png"
    os.makedirs("output/screenshots", exist_ok=True)
    page.locator("#robot-preview-image").screenshot(path=screenshot_path)
    return screenshot_path

def embed_screenshot_to_receipt(screenshot, pdf_file):
    pdf = PDF()
    pdf.add_watermark_image_to_pdf(
        image_path=screenshot,
        source_path=pdf_file,
        output_path=pdf_file
    )

def go_to_order_another_robot():
    page = browser.page()
    page.click("#order-another")

def archive_receipts():
    archive = Archive()
    archive.archive_folder_with_zip("output/receipts", "output/receipts.zip")