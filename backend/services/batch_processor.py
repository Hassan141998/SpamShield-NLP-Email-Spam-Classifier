"""
Parses uploaded .csv or .txt files into a list of {subject, body} emails
for batch scanning.

CSV format expected: columns `subject`,`body` (subject optional).
TXT format: one email per block, blocks separated by a line of `---`,
first line of each block treated as subject if it starts with "Subject:".
"""
import csv
import io


def parse_csv(file_bytes: bytes):
    text = file_bytes.decode("utf-8", errors="ignore")
    reader = csv.DictReader(io.StringIO(text))
    emails = []
    for row in reader:
        subject = row.get("subject") or row.get("Subject") or ""
        body = row.get("body") or row.get("Body") or row.get("text") or row.get("email") or ""
        if not body and not subject:
            continue
        emails.append({"subject": subject.strip(), "body": body.strip()})
    return emails


def parse_txt(file_bytes: bytes):
    text = file_bytes.decode("utf-8", errors="ignore")
    blocks = [b.strip() for b in text.split("---") if b.strip()]
    emails = []
    for block in blocks:
        lines = block.splitlines()
        subject = ""
        body_lines = lines
        if lines and lines[0].lower().startswith("subject:"):
            subject = lines[0].split(":", 1)[1].strip()
            body_lines = lines[1:]
        emails.append({"subject": subject, "body": "\n".join(body_lines).strip()})
    return emails


def parse_uploaded_file(filename: str, file_bytes: bytes):
    if filename.lower().endswith(".csv"):
        return parse_csv(file_bytes)
    if filename.lower().endswith(".txt"):
        return parse_txt(file_bytes)
    raise ValueError("Unsupported file type. Please upload a .csv or .txt file.")
