import pdfplumber
import re
from datetime import datetime
from pathlib import Path
from typing import Union

NIP_REGEX = r"\b\d{10}\b"
DATE_REGEX = r"\b\d{2}[./-]\d{2}[./-]\d{4}\b"
NET_REGEX = r"RAZEM\s+([\d\s.,]+)\s*zł"
VAT_REGEX = r"RAZEM.*?(\d+%)\s+([\d\s.,]+)\s*zł"
GROSS_REGEX = r"RAZEM.*?\d+[\s.,]+\d{2}\s*zł.*?\d+%\s*[\d\s.,]+\s*zł\s*([\d\s.,]+)\s*zł"
INVOICE_NO_REGEX = r"FAKTURA\s+VAT\s+NR\s+([A-Z0-9/.-]+)"
VAT_RATE_REGEX = r"\b(23|8|5|0)%\b"


def normalize_amount(value: str):
    if not value:
        return None

    value = value.strip()

    if not value:
        return None

    value = value.replace(" ", "")
    value = value.replace("zł", "").replace("PLN", "")
    value = value.replace(",", ".")

    if not re.match(r"^\d+(\.\d+)?$", value):
        return None

    return float(value)

def extract_text_from_pdf(path: Union[str, Path]) -> str:
   # if not path.exists():
    #    raise FileNotFoundError(f"PDF not found: {path}")
    
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def find_first(regex: str, text: str):
    match = re.search(regex, text)
    return match.group(0) if match else None

def parse_invoice(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)

    invoice_number_match = re.search(INVOICE_NO_REGEX,text)
    invoice_number = invoice_number_match.group(1) if invoice_number_match else None

    date_matches = re.findall(DATE_REGEX,text)
    invoice_date = date_matches[0] if date_matches else None

    nips = re.findall(NIP_REGEX,text)
    seller_nip = nips[0] if len(nips) >= 1 else None
    buyer_nip = nips[1] if len(nips) >= 2 else None

    net_match = re.search(NET_REGEX, text, re.DOTALL)
    net = normalize_amount(net_match.group(1)) if net_match else None

    vat_match = re.search(VAT_REGEX, text, re.DOTALL)
    vat_rate = int(vat_match.group(1).replace("%", "")) if vat_match else None
    vat = normalize_amount(vat_match.group(2)) if vat_match else None

    gross_match = re.search(
    r"RAZEM.*?\d+[\s.,]+\d{2}\s*zł.*?\d+%\s*[\d\s.,]+\s*zł\s*([\d\s.,]+)\s*zł",
    text,
    re.DOTALL
    )
    gross = normalize_amount(gross_match.group(1)) if gross_match else None

    if invoice_date:
        invoice_date = datetime.strptime(
            invoice_date.replace("/", ".").replace("-", "."),
            "%d.%m.%Y"
        ).date()

    return {
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "seller_nip": seller_nip,
        "buyer_nip": buyer_nip,
        "net": net,
        "vat": vat,
        "gross": gross,
        "vat_rate": vat_rate,
        "source_file": pdf_path
    }
