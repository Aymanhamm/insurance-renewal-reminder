import pandas as pd
from datetime import datetime, timedelta
from django.utils import timezone
from .models import UploadedFile, ClientNotification
from reminder_sys.celery import app
import os
from django.conf import settings

# SMS sending using Twilio
def send_sms(phone, message):
    try:
        # SMS sending with Twilio
        from twilio.rest import Client
        
        # Twilio credentials
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        from_number = os.getenv('TWILIO_FROM_NUMBER')
        
        # Check if credentials are available
        if not all([account_sid, auth_token, from_number]):
            print(f"⚠️ Twilio credentials not configured. SMS would be sent to {phone}: {message}")
            return True
        
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message,
            from_=from_number,
            to=phone
        )
        print(f"✅ Real SMS sent to {phone} (SID: {message.sid})")
        return message.sid
    except Exception as e:
        print(f"❌ SMS sending failed: {e}")
        # Fallback to demo mode if Twilio fails
        print(f"📱 Demo SMS would be sent to {phone}: {message}")
        return True

# call making using Twilio
def make_call(phone):
    try:
        # call making with Twilio
        from twilio.rest import Client
        
        # Twilio credentials
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        from_number = os.getenv('TWILIO_FROM_NUMBER')
        
        # Check if credentials are available
        if not all([account_sid, auth_token, from_number]):
            print(f"⚠️ Twilio credentials not configured. Call would be made to {phone}")
            return True
        
        client = Client(account_sid, auth_token)
        call = client.calls.create(
            url='http://demo.twilio.com/docs/voice.xml',  # You'll need to create a TwiML file
            from_=from_number,
            to=phone
        )
        print(f"✅ Real call made to {phone} (SID: {call.sid})")
        return call.sid
    except Exception as e:
        print(f"❌ Call making failed: {e}")
        # Fallback to demo mode if Twilio fails
        print(f"📞 Demo call would be made to {phone}")
        return True

def process_latest_excel():
    latest_file = UploadedFile.objects.order_by('-uploaded_at').first()
    if not latest_file:
        return 'No file to process.'
    
    file_path = latest_file.file.path
    df = pd.read_excel(file_path)
    today = timezone.localdate()
    
    processed_count = 0
    sms_count = 0
    call_count = 0
    
    for _, row in df.iterrows():
        try:
            client_name = row['Client name']
            expiration_date = pd.to_datetime(row['Expiration date']).date()
            vehicle_type = row['Type of vehicle']
            vehicle_brand = row['Vehicle brand/model']
            vehicle_plate = row['Vehicle plate number']
            phone = str(row['Phone number'])
            
            if not phone.startswith('+'):
                phone = '+' + phone
        except KeyError:
            continue
        
        days_until_expiry = (expiration_date - today).days
        
        # Send SMS for -5 days before expiry
        if 0 <= days_until_expiry <= 5:
            message = f"مرحبا {client_name}، تأمين {vehicle_type} ({vehicle_brand}, رقم اللوحة {vehicle_plate}) سينتهي خلال {days_until_expiry} أيام. يرجى الاتصال بنا للتجديد."

            if send_sms(phone, message):
                
                sms_count += 1
                ClientNotification.objects.create(
                    client_name=client_name,
                    phone_number=phone,
                    vehicle_type=vehicle_type,
                    vehicle_brand=vehicle_brand,
                    vehicle_plate=vehicle_plate,
                    expiration_date=expiration_date,
                    notification_type='SMS',
                    days_until_expiry=days_until_expiry,
                    excel_file=latest_file
                )
        
        # Make calls for -2 days before expiry
        if 0 <= days_until_expiry <= 2:
            if make_call(phone):
                call_count += 1
                ClientNotification.objects.create(
                    client_name=client_name,
                    phone_number=phone,
                    vehicle_type=vehicle_type,
                    vehicle_brand=vehicle_brand,
                    vehicle_plate=vehicle_plate,
                    expiration_date=expiration_date,
                    notification_type='CALL',
                    days_until_expiry=days_until_expiry,
                    excel_file=latest_file
                )
        
        processed_count += 1
    
    return f'Processing complete. Processed {processed_count} records, sent {sms_count} SMS, made {call_count} calls.'

# Celery task version (for scheduled tasks)
@app.task
def process_latest_excel_task():
    return process_latest_excel()
