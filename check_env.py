import os
from dotenv import load_dotenv

print("Loading .env file...")
load_dotenv(override=True)  # Force reload of .env file

print("\nCurrent environment variables:")
print(f"TWILIO_ACCOUNT_SID: {'*' * 8 + os.getenv('TWILIO_ACCOUNT_SID', 'Not set')[-4:] if os.getenv('TWILIO_ACCOUNT_SID') else 'Not set'}")
print(f"TWILIO_AUTH_TOKEN: {'*' * 8 + os.getenv('TWILIO_AUTH_TOKEN', 'Not set')[-4:] if os.getenv('TWILIO_AUTH_TOKEN') else 'Not set'}")
print(f"TWILIO_FROM_NUMBER: {os.getenv('TWILIO_FROM_NUMBER', 'Not set')}")

# Check if .env file exists
env_path = os.path.join(os.path.dirname(__file__), '.env')
print(f"\nLooking for .env file at: {env_path}")
print(f".env file exists: {os.path.exists(env_path)}")

if os.path.exists(env_path):
    print("\nContents of .env file:")
    with open(env_path, 'r') as f:
        print(f.read())
