import zipfile
import os
import time
import win32print
import win32api

EXTRACT_FOLDER = os.path.join(os.path.expanduser("~"), "Documents", "PDF_Print_Temp")
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

def list_printers():
    printers = win32print.EnumPrinters(
        win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    )
    return [printer[2] for printer in printers]


def select_printer():
    printers = list_printers()
    if not printers:
        print("No printers found.")
        return None

    print("\nAvailable printers:")
    for i, printer in enumerate(printers, 1):
        print(f"{i}. {printer}")

    while True:
        choice = input("\nSelect printer number: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(printers):
                return printers[idx]
        print("Invalid selection. Try again.")


def list_zip_files():
    downloads = os.path.join(os.path.expanduser("~"), "Downloads")
    items = [item for item in os.listdir(downloads) if item.lower().endswith(".zip")]
    return downloads, items


def select_zip():
    downloads, items = list_zip_files()
    if not items:
        print("No ZIP files found in Downloads.")
        return None

    print("\nZIP files in Downloads:")
    for i, item in enumerate(items, 1):
        print(f"{i}. {item}")

    while True:
        choice = input("\nSelect ZIP number: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(items):
                return os.path.join(downloads, items[idx])
        print("Invalid selection. Try again.")


def unzip_folder(zip_path, extract_to):
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(extract_to)


def find_pdfs(folder):
    pdfs = []
    for root, _, files in os.walk(folder):
        for file in files:
            if file.lower().endswith(".pdf"):
                pdfs.append(os.path.join(root, file))
    pdfs.sort()  
    return pdfs


def print_pdf(pdf_path, printer_name):
    if not os.path.exists(pdf_path):
        print("ERROR: PDF file not found:", pdf_path)
        return

    print(f"Printing: {os.path.basename(pdf_path)}")
    try:
        win32api.ShellExecute(
            0,
            "print",
            pdf_path,
            f'/d:"{printer_name}"',
            ".",
            0
        )
        time.sleep(3)  
    except Exception as e:
        print(f"Failed to print {pdf_path}: {e}")

def main():
    printer_name = select_printer()
    if not printer_name:
        return

    zip_path = select_zip()
    if not zip_path:
        print("No ZIP selected. Exiting.")
        return

    print(f"\nExtracting ZIP to {EXTRACT_FOLDER}...")
    unzip_folder(zip_path, EXTRACT_FOLDER)

    pdfs = find_pdfs(EXTRACT_FOLDER)
    if not pdfs:
        print("No PDFs found in ZIP.")
        return

    print(f"\nFound {len(pdfs)} PDFs. Printing all files...\n")
    for pdf in pdfs:
        print_pdf(pdf, printer_name)

    print("\nAll PDFs have been sent to the printer.")


if __name__ == "__main__":
    main()
