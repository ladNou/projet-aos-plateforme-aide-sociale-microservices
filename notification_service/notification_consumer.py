import pika
import json
import time
from datetime import datetime

# RabbitMQ connection parameters
RABBITMQ_HOST = 'localhost'
QUEUE_NAME = 'notifications'

def process_notification(ch, method, properties, body):
    """Process incoming notification messages"""
    try:
        data = json.loads(body)
        notification_type = data.get('type', 'unknown')
        notification_data = data.get('data', {})
        
        print(f"\n{'='*50}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] New Notification")
        print(f"Type: {notification_type}")
        print(f"Data: {json.dumps(notification_data, indent=2)}")
        
        # Handle different notification types
        if notification_type == 'donation_affected':
            print(f"🎉 Donation affected to beneficiary {notification_data.get('beneficiaire_id')}!")
            print(f"   Donation amount: {notification_data.get('montant', 0)} DA")
            print(f"   Donor: {notification_data.get('donateur_nom', 'Anonymous')}")
            
        elif notification_type == 'aide_distributed':
            print(f"📦 Aide distributed: {notification_data.get('titre')}")
            
        elif notification_type == 'beneficiary_created':
            print(f"👤 New beneficiary registered: {notification_data.get('nom')}")
        
        print(f"{'='*50}\n")
        
        # Acknowledge message
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"Error processing notification: {e}")
        # Still acknowledge to remove from queue
        ch.basic_ack(delivery_tag=method.delivery_tag)

def start_consumer():
    """Start the notification consumer"""
    try:
        # Connect to RabbitMQ
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        
        # Declare queue (create if doesn't exist)
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        
        # Set up consumer
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE_NAME, on_message_callback=process_notification)
        
        print(f"✅ Notification service started. Listening on queue: {QUEUE_NAME}")
        print(f"Waiting for notifications... Press CTRL+C to exit")
        
        # Start consuming
        channel.start_consuming()
        
    except pika.exceptions.AMQPConnectionError:
        print("❌ Cannot connect to RabbitMQ. Make sure RabbitMQ is running.")
        print("   Start RabbitMQ service first.")
    except KeyboardInterrupt:
        print("\n👋 Notification service stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    start_consumer()