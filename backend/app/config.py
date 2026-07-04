import os

from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DYNAMODB_CONVERSATION_TABLE = os.getenv("DYNAMODB_CONVERSATION_TABLE", "ChatConversations")
DYNAMODB_OPERATIONAL_TABLE = os.getenv("DYNAMODB_OPERATIONAL_TABLE", "Contracts")
DYNAMODB_ENDPOINT_URL = os.getenv("DYNAMODB_ENDPOINT_URL") or None
