#!/usr/bin/env python3
"""Test Google Sheets connection"""

from config import GOOGLE_SERVICE_ACCOUNT_JSON, GOOGLE_SHEET_ID
from output.sheets import get_sheet

print("Testing Google Sheets connection...")
print(f"Service Account JSON: {GOOGLE_SERVICE_ACCOUNT_JSON}")
print(f"Sheet ID: {GOOGLE_SHEET_ID}")

try:
    import gspread
    from google.oauth2.service_account import Credentials
    
    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    
    creds = Credentials.from_service_account_file(GOOGLE_SERVICE_ACCOUNT_JSON, scopes=SCOPES)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
    
    print(f"\n✅ Successfully connected to Google Sheet")
    print(f"   Spreadsheet: {spreadsheet.title}")
    
    all_tabs = [ws.title for ws in spreadsheet.worksheets()]
    print(f"   All available tabs: {all_tabs}")
    
    if "ContentScrapActive" in all_tabs:
        print(f"   ✅ 'ContentScrapActive' tab found!")
    else:
        print(f"   ⚠️  'ContentScrapActive' tab NOT found.")
        
except Exception as e:
    print(f"\n❌ Connection failed: {e}")
    import traceback
    traceback.print_exc()
