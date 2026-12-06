from django.core.management.base import BaseCommand
from twilio.rest import Client
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Command(BaseCommand):
    help = 'Send a test SMS using Twilio'

    def handle(self, *args, **options):
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        from_number = os.getenv('TWILIO_FROM_NUMBER')
        
        if not all([account_sid, auth_token, from_number]):
            self.stderr.write('❌ Twilio credentials not properly configured in environment variables')
            return

        to_number = input("Enter phone number to send test SMS (with country code, e.g., +1234567890): ")
        
        try:
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body="Test message from Insurance Reminder System",
                from_=from_number,
                to=to_number
            )
            self.stdout.write(self.style.SUCCESS(f'✅ Test SMS sent! Message SID: {message.sid}'))
        except Exception as e:
            self.stderr.write(f'❌ Failed to send SMS: {str(e)}')
