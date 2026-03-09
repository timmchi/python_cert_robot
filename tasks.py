from robocorp.tasks import task
from robocorp import browser

from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(
        slowmo=1000,
    )
    open_robot_order_website()
    close_annoying_modal()
    orders = get_orders()

    for order in orders:
        fill_the_form(order)
        preview_the_robot()
        submit_the_order()

        store_receipt_as_pdf(order["Order number"])
        screenshot_robot(order["Order number"])

        embed_screenshot_to_receipt(f'output/{order["Order number"]}-robot.png', f'output/{order["Order number"]}-receipt.pdf')
        
        order_another_robot()
        close_annoying_modal()

    archive_receipts()
        

def open_robot_order_website():
    # Opens the robot ordering website
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def get_orders():
    # Downloads a CSV with orders
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)

    # Read the CSV
    library = Tables()
    orders = library.read_table_from_csv(
        "orders.csv", columns=["Order number", "Head", "Body", "Legs", "Address"]
    )

    return orders

def close_annoying_modal():
    # Opens the page and closes the modal by pressing "I guess so"
    page = browser.page()
    page.click("xpath=//button[contains(@class,'btn-danger')]")

def fill_the_form(order_row):
    # head order_row["Head"] 
    # body order_row["Body"]
    # legs order_row["Legs"]
    # address order_row["Address"]
    page = browser.page()

    # Option select for head
    page.select_option("#head", str(order_row["Head"]))

    # Radio button for Body
    page.check(f"#id-body-{str(order_row["Body"])}")

    # Filling in the number of legs
    page.fill("xpath=//input[@placeholder='Enter the part number for the legs']", str(order_row["Legs"]))

    # Filling in hte shipping address
    page.fill("#address", str(order_row["Address"]))

def preview_the_robot():
    page = browser.page()
    page.click("#preview")

def submit_the_order():
    page = browser.page()
    page.click("#order")

    # class for alert that appears when order doesn't go through
    # retrying until it dissappears
    while page.locator(".alert.alert-danger").is_visible():
        page.click("#order")

def order_another_robot():
    page = browser.page()
    page.click("#order-another")

def store_receipt_as_pdf(order_number):
    page = browser.page()

    # Capturing the receipt html
    receipt_html = page.locator("#receipt").inner_html()

    filename = f'output/{order_number}-receipt.pdf'

    # Saving the HTML receipt to PDF, filename is dynamic based on order number
    pdf = PDF()
    pdf.html_to_pdf(receipt_html, filename)
    

def screenshot_robot(order_number):
    # id robot-preview-image
    page = browser.page()
    page.locator("#robot-preview-image").screenshot(path=f'output/{order_number}-robot.png')

def embed_screenshot_to_receipt(screenshot, pdf_file):
    pdf = PDF()

    pdf.add_files_to_pdf(files=[screenshot], target_document=pdf_file, append=True)

def archive_receipts():
    lib = Archive()
    lib.archive_folder_with_zip("output", "receipts.zip", include="*.pdf")