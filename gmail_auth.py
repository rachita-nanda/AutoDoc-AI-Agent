import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

#gmail scope will be needed for sending mails
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

#running this this once to create token.json
def main():
    creds = None

    #if token already exists load it
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    #if no valid credentials run oauth flow
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)

        #saving token for next time
        with open('token.json', 'w') as token_file:
            token_file.write(creds.to_json())
        print(" token.json created successfully!")

if __name__ == "__main__":
    main()
