"""
AWS CloudTrail Connector
Fetches real interactive and management events from an AWS account via boto3.
"""
import os
import json
import logging
from datetime import datetime, timezone, timedelta
import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


class CloudTrailConnector:
    def __init__(self):
        """Initializes the boto3 CloudTrail client using environment variables."""
        # boto3 automatically picks up AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
        # from the environment, assuming they are set in .env and loaded by the app.
        region = os.getenv("AWS_REGION", "us-east-1")
        try:
            self.client = boto3.client('cloudtrail', region_name=region)
            logger.info(f"Initialized CloudTrail connector for region: {region}")
        except Exception as e:
            logger.error(f"Failed to initialize boto3 CloudTrail client: {e}")
            self.client = None

    def fetch_recent_events(self, hours_back: int = 1) -> list[dict]:
        """
        Fetches events from the last `hours_back` hours using lookup_events.
        Max 90 days of management events can be queried this way.
        """
        if not self.client:
            logger.error("CloudTrail client not initialized.")
            return []

        start_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
        end_time = datetime.now(timezone.utc)
        
        events = []
        paginator = self.client.get_paginator('lookup_events')
        
        try:
            # We fetch ReadOnly=False and ReadOnly=True events
            page_iterator = paginator.paginate(
                StartTime=start_time,
                EndTime=end_time,
            )
            
            for page in page_iterator:
                for event in page.get('Events', []):
                    # CloudTrailEvent is a JSON string containing the deep details
                    raw_cloudtrail_event = event.get('CloudTrailEvent')
                    if raw_cloudtrail_event:
                        try:
                            parsed_event = json.loads(raw_cloudtrail_event)
                            processed = self.transform_event(parsed_event)
                            if processed:
                                events.append(processed)
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to parse CloudTrailEvent JSON for event ID {event.get('EventId')}")
                            
        except (BotoCoreError, ClientError) as e:
            logger.error(f"Error fetching CloudTrail events: {e}")
            
        logger.info(f"Fetched and transformed {len(events)} AWS CloudTrail events.")
        return events

    def transform_event(self, raw_event: dict) -> dict:
        """
        Transforms a raw AWS CloudTrail JSON event into the internal ML schema.
        Expected internal schema:
        {
            "event_id": str,
            "timestamp": str (ISO 8601),
            "source": "aws",
            "api_action": "sts:AssumeRole",
            "entity_id": "arn:aws:iam::123:user/test",
            "source_ip": "1.2.3.4",
            "user_agent": "aws-cli/2.0..."
        }
        """
        try:
            event_source = raw_event.get("eventSource", "unknown").split(".")[0]  # e.g., 'sts'
            event_name = raw_event.get("eventName", "unknown")
            api_action = f"{event_source}:{event_name}"
            
            # Extract ARN or username
            user_identity = raw_event.get("userIdentity", {})
            entity_id = user_identity.get("arn") or user_identity.get("userName") or user_identity.get("principalId", "unknown")
            
            # Use raw_event timestamp if available
            event_time = raw_event.get("eventTime", datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
            
            return {
                "event_id": raw_event.get("eventID", "unknown"),
                "timestamp": event_time,
                "source": "aws",
                "api_action": api_action,
                "entity_id": entity_id,
                "source_ip": raw_event.get("sourceIPAddress", "unknown"),
                "user_agent": raw_event.get("userAgent", "unknown")
            }
        except Exception as e:
            logger.error(f"Error transforming event: {e}")
            return {}
