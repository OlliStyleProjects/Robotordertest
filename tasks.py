from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.Archive import Archive
import os
import glob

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
        slowmo=100,
    )
    open_robot_order_website()
    orders = get_orders()
    #testing with few files
    # screenshots=['output/robot1.png', 'output/robot2.png', 'output/robot3.png']
    # pdf_files=['output/receipt1.pdf', 'output/receipt2.pdf', 'output/receipt3.pdf']

    screenshots=[]
    pdf_files=[]
    for row in orders:
        fill_the_form(row["Order number"], row["Head"], row["Body"], row["Legs"], row["Address"])
        # collect_results(row["Order number"])
        """Make list of screenshot and pdfs"""
        ordernumber=row["Order number"]
        screenshots.append(f"output/robot{ordernumber}.png")
        pdf_files.append(f"output/receipt{ordernumber}.pdf")
    
    allfiles=zip(screenshots, pdf_files)
    for screenshot, pdf_file in allfiles:
        """combine pdf and screenshot to new pdf"""
        embed_screenshot_to_receipt(screenshot, pdf_file)
    """Finally zip new pdf files"""
    archive_receipts()




def open_robot_order_website():
    
    """Navigates to the given URL"""
    browser.goto("https://robotsparebinindustries.com//#/robot-order/")
    page = browser.page()
    page.click("button:text('OK')")
    
    

def get_orders():
    """download order list"""
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com//orders.csv", overwrite=True)
    lista = Tables()
    orders = lista.read_table_from_csv(
    "orders.csv", columns=["Order number","Head","Body","Legs","Address"])
    return orders
    
def fill_the_form(ordernumber, head, body, legs, address):
    """Fills in the sales data and click the 'Submit' button"""
    # print(ordernumber, head, body, legs, address)

    page = browser.page()
    
    page.select_option("#head", head)
    page.fill("#address", address)
    idbody="id-body-"+str(body)
    print (body)
    print (idbody)
    page.click(f"input[id='{idbody}']")
    page.fill("input[placeholder='Enter the part number for the legs']", legs)
    page.click("text=Preview")
    screenshot_robot(ordernumber)
    page.click("button:text('Order')")
    
    while True:
        """Try to store receipt as pdf and click order new robot. Repeat until there are no errors."""
        try:
            store_receipt_as_pdf(ordernumber)
            page.click("button:text('Order another robot')")
        except:
            try:
                page.click("button:text('Order')")
                store_receipt_as_pdf(ordernumber)
                page.click("button:text('Order another robot')")
            except:
                pass
            else:
                break
        else: 
            break
    """Close the popup that appears when ordering new robot"""
    close_annoying_modal() 
          
    

def screenshot_robot(ordernumber):
    """Take a screenshot of the page"""
    page = browser.page()
    page.screenshot(path=f"output/robot{ordernumber}.png")

def close_annoying_modal():
    """Clicks OK when the popup appears"""
    page = browser.page()
    page.click("text=OK")

def store_receipt_as_pdf(ordernumber):
    """This takes the receipt info and prints a pdf"""
    page = browser.page()
    receipt_html = page.locator("#receipt").inner_html()
    pdf = PDF()
    pdf.html_to_pdf(receipt_html, f"output/receipt{ordernumber}.pdf")


def embed_screenshot_to_receipt(screenshot, pdf_file):
    """This combiness the receipt info and robot picture and prints a pdf"""
    pdf = PDF()
   # list_of_files = ['output/receipt1.pdf', 'output/receipt1.pdf']
    list_of_files =[pdf_file, screenshot]
    print (list_of_files)
    nameend=screenshot.split('/')
    nameend=nameend[1].split('.')
    pdf.add_files_to_pdf(files=list_of_files, target_document=f"output/receipt_and{nameend[0]}.pdf")
    os.remove(pdf_file)
    os.remove(screenshot)

def archive_receipts():
    """makes zip of the pdf report files and delete originals"""
    lib = Archive()
    lib.archive_folder_with_zip('./output', 'output/robotordertest.zip', include='receipt_androbot*.pdf')
    pattern = "output/receipt_androbot*.pdf"
    for item in glob.glob(pattern):
        os.remove(item)
