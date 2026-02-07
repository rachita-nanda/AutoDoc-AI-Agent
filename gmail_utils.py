import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

#scope will be needed for sending email
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

#creating  gmail service using token.json
def create_service(token_json="token.json"):
    creds = Credentials.from_authorized_user_file(token_json, SCOPES)
    service = build('gmail', 'v1', credentials=creds)
    return service

#sending email with attachments
def send_email(service, sender, to, subject, body_text, attachments=[]):
    msg = MIMEMultipart()
    msg['To'] = to
    msg['From'] = sender
    msg['Subject'] = subject

    #attaching plain text body
    msg.attach(MIMEText(body_text, 'plain'))

    #attaching each file
    for file_path in attachments:
        with open(file_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(file_path))
        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        msg.attach(part)

    #we are encoding and sending mssg
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    message = {'raw': raw}
    service.users().messages().send(userId="me", body=message).execute()
    print(f" email sent to {to}")
