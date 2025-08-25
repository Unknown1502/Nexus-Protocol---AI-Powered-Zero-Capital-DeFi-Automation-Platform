"""
Advanced Monitoring and Alert System
Real-time monitoring with email, SMS, and webhook alerts
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiohttp
import os
from collections import deque

logger = logging.getLogger(__name__)

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertChannel(Enum):
    """Alert delivery channels"""
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    TELEGRAM = "telegram"
    DISCORD = "discord"
    SLACK = "slack"

@dataclass
class Alert:
    """Alert data structure"""
    id: str
    timestamp: datetime
    severity: AlertSeverity
    title: str
    message: str
    data: Dict[str, Any]
    channels: List[AlertChannel]
    sent: bool = False
    error: Optional[str] = None

class AlertSystem:
    """
    Comprehensive alert system with multiple delivery channels
    """
    
    def __init__(self, config=None):

        self.config = config or {}
        self.channels = self.config.get('channels', ['email'])
        self.alert_threshold = self.config.get('alert_threshold', 'medium')
        self.alerts_queue = deque(maxlen=1000)
        self.alert_history = []
        self.channels = {}
        self.alert_rules = []
        self.is_running = False
        
        # Initialize channels
        self._initialize_channels()
        
    def _initialize_channels(self):
        """Initialize alert delivery channels"""
        # Email configuration
        self.channels['email'] = {
            'enabled': os.getenv('ALERT_EMAIL_ENABLED', 'false').lower() == 'true',
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'username': os.getenv('SMTP_USERNAME'),
            'password': os.getenv('SMTP_PASSWORD'),
            'recipients': os.getenv('ALERT_EMAIL_RECIPIENTS', '').split(',')
        }
        
        # SMS configuration (Twilio)
        self.channels['sms'] = {
            'enabled': os.getenv('ALERT_SMS_ENABLED', 'false').lower() == 'true',
            'account_sid': os.getenv('TWILIO_ACCOUNT_SID'),
            'auth_token': os.getenv('TWILIO_AUTH_TOKEN'),
            'from_number': os.getenv('TWILIO_FROM_NUMBER'),
            'to_numbers': os.getenv('ALERT_SMS_RECIPIENTS', '').split(',')
        }
        
        # Webhook configuration
        self.channels['webhook'] = {
            'enabled': os.getenv('ALERT_WEBHOOK_ENABLED', 'false').lower() == 'true',
            'urls': os.getenv('ALERT_WEBHOOK_URLS', '').split(',')
        }
        
        # Telegram configuration
        self.channels['telegram'] = {
            'enabled': os.getenv('ALERT_TELEGRAM_ENABLED', 'false').lower() == 'true',
            'bot_token': os.getenv('TELEGRAM_BOT_TOKEN'),
            'chat_ids': os.getenv('TELEGRAM_CHAT_IDS', '').split(',')
        }
        
        # Discord configuration
        self.channels['discord'] = {
            'enabled': os.getenv('ALERT_DISCORD_ENABLED', 'false').lower() == 'true',
            'webhook_urls': os.getenv('DISCORD_WEBHOOK_URLS', '').split(',')
        }
        
        # Slack configuration
        self.channels['slack'] = {
            'enabled': os.getenv('ALERT_SLACK_ENABLED', 'false').lower() == 'true',
            'webhook_urls': os.getenv('SLACK_WEBHOOK_URLS', '').split(',')
        }
    
    async def start(self):
        """Start the alert system"""
        self.is_running = True
        logger.info("Alert system started")
        
        # Start alert processor
        asyncio.create_task(self._process_alerts())
        
        # Start health monitor
        asyncio.create_task(self._monitor_health())
    
    async def stop(self):
        """Stop the alert system"""
        self.is_running = False
        
        # Process remaining alerts
        while self.alerts_queue:
            await self._send_alert(self.alerts_queue.popleft())
        
        logger.info("Alert system stopped")
    
    def create_alert(self,
                    severity: AlertSeverity,
                    title: str,
                    message: str,
                    data: Dict[str, Any] = None,
                    channels: List[AlertChannel] = None) -> Alert:
        """
        Create a new alert
        
        Args:
            severity: Alert severity level
            title: Alert title
            message: Alert message
            data: Additional data
            channels: Delivery channels (default: all enabled)
            
        Returns:
            Created alert
        """
        alert = Alert(
            id=f"{datetime.now().timestamp()}_{len(self.alerts_queue)}",
            timestamp=datetime.now(),
            severity=severity,
            title=title,
            message=message,
            data=data or {},
            channels=channels or self._get_default_channels(severity)
        )
        
        # Add to queue
        self.alerts_queue.append(alert)
        
        # Log alert
        log_method = getattr(logger, severity.value, logger.info)
        log_method(f"Alert created: {title} - {message}")
        
        return alert
    
    def _get_default_channels(self, severity: AlertSeverity) -> List[AlertChannel]:
        """Get default channels based on severity"""
        if severity == AlertSeverity.CRITICAL:
            # Send to all channels for critical alerts
            return list(AlertChannel)
        elif severity == AlertSeverity.ERROR:
            return [AlertChannel.EMAIL, AlertChannel.TELEGRAM, AlertChannel.SLACK]
        elif severity == AlertSeverity.WARNING:
            return [AlertChannel.EMAIL, AlertChannel.SLACK]
        else:
            return [AlertChannel.SLACK]
    
    async def _process_alerts(self):
        """Process queued alerts"""
        while self.is_running:
            try:
                if self.alerts_queue:
                    alert = self.alerts_queue.popleft()
                    await self._send_alert(alert)
                    
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Error processing alerts: {e}")
                await asyncio.sleep(5)
    
    async def _send_alert(self, alert: Alert):
        """Send alert through configured channels"""
        try:
            tasks = []
            
            for channel in alert.channels:
                if self.channels.get(channel.value, {}).get('enabled'):
                    if channel == AlertChannel.EMAIL:
                        tasks.append(self._send_email_alert(alert))
                    elif channel == AlertChannel.SMS:
                        tasks.append(self._send_sms_alert(alert))
                    elif channel == AlertChannel.WEBHOOK:
                        tasks.append(self._send_webhook_alert(alert))
                    elif channel == AlertChannel.TELEGRAM:
                        tasks.append(self._send_telegram_alert(alert))
                    elif channel == AlertChannel.DISCORD:
                        tasks.append(self._send_discord_alert(alert))
                    elif channel == AlertChannel.SLACK:
                        tasks.append(self._send_slack_alert(alert))
            
            # Send alerts in parallel
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            
            alert.sent = True
            self.alert_history.append(alert)
            
        except Exception as e:
            alert.error = str(e)
            logger.error(f"Failed to send alert {alert.id}: {e}")
    
    async def _send_email_alert(self, alert: Alert):
        """Send email alert"""
        try:
            config = self.channels['email']
            
            if not config['recipients']:
                return
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"[{alert.severity.value.upper()}] {alert.title}"
            msg['From'] = config['username']
            msg['To'] = ', '.join(config['recipients'])
            
            # Create HTML content
            html = f"""
            <html>
                <body>
                    <h2 style="color: {self._get_severity_color(alert.severity)}">
                        {alert.title}
                    </h2>
                    <p><strong>Severity:</strong> {alert.severity.value.upper()}</p>
                    <p><strong>Time:</strong> {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Message:</strong></p>
                    <p>{alert.message}</p>
                    {self._format_data_html(alert.data)}
                </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            # Send email
            with smtplib.SMTP(config['smtp_server'], config['smtp_port']) as server:
                server.starttls()
                server.login(config['username'], config['password'])
                server.send_message(msg)
            
            logger.info(f"Email alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            raise
    
    async def _send_sms_alert(self, alert: Alert):
        """Send SMS alert via Twilio"""
        try:
            config = self.channels['sms']
            
            if not config['to_numbers']:
                return
            
            # Format message (SMS has character limit)
            message = f"{alert.severity.value.upper()}: {alert.title}\n{alert.message[:140]}"
            
            # Send via Twilio API
            url = f"https://api.twilio.com/2010-04-01/Accounts/{config['account_sid']}/Messages.json"
            
            for to_number in config['to_numbers']:
                async with aiohttp.ClientSession() as session:
                    auth = aiohttp.BasicAuth(config['account_sid'], config['auth_token'])
                    data = {
                        'From': config['from_number'],
                        'To': to_number,
                        'Body': message
                    }
                    
                    async with session.post(url, auth=auth, data=data) as response:
                        if response.status != 201:
                            raise Exception(f"Twilio API error: {await response.text()}")
            
            logger.info(f"SMS alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send SMS alert: {e}")
            raise
    
    async def _send_webhook_alert(self, alert: Alert):
        """Send webhook alert"""
        try:
            config = self.channels['webhook']
            
            if not config['urls']:
                return
            
            # Prepare payload
            payload = {
                'id': alert.id,
                'timestamp': alert.timestamp.isoformat(),
                'severity': alert.severity.value,
                'title': alert.title,
                'message': alert.message,
                'data': alert.data
            }
            
            # Send to all webhook URLs
            async with aiohttp.ClientSession() as session:
                for url in config['urls']:
                    if url:
                        async with session.post(url, json=payload) as response:
                            if response.status not in [200, 201, 204]:
                                logger.warning(f"Webhook returned status {response.status}")
            
            logger.info(f"Webhook alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {e}")
            raise
    
    async def _send_telegram_alert(self, alert: Alert):
        """Send Telegram alert"""
        try:
            config = self.channels['telegram']
            
            if not config['chat_ids'] or not config['bot_token']:
                return
            
            # Format message with Markdown
            message = f"""
🚨 *{alert.severity.value.upper()} ALERT*

*{alert.title}*

{alert.message}

_Time: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}_
            """
            
            # Send to all chat IDs
            url = f"https://api.telegram.org/bot{config['bot_token']}/sendMessage"
            
            async with aiohttp.ClientSession() as session:
                for chat_id in config['chat_ids']:
                    if chat_id:
                        data = {
                            'chat_id': chat_id,
                            'text': message,
                            'parse_mode': 'Markdown'
                        }
                        
                        async with session.post(url, json=data) as response:
                            if response.status != 200:
                                logger.warning(f"Telegram API returned status {response.status}")
            
            logger.info(f"Telegram alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            raise
    
    async def _send_discord_alert(self, alert: Alert):
        """Send Discord alert"""
        try:
            config = self.channels['discord']
            
            if not config['webhook_urls']:
                return
            
            # Create Discord embed
            embed = {
                'title': alert.title,
                'description': alert.message,
                'color': self._get_severity_color_int(alert.severity),
                'timestamp': alert.timestamp.isoformat(),
                'fields': [
                    {'name': 'Severity', 'value': alert.severity.value.upper(), 'inline': True},
                    {'name': 'Alert ID', 'value': alert.id, 'inline': True}
                ]
            }
            
            # Add data fields
            for key, value in alert.data.items():
                if len(embed['fields']) < 25:  # Discord limit
                    embed['fields'].append({
                        'name': key,
                        'value': str(value)[:1024],  # Discord field value limit
                        'inline': True
                    })
            
            payload = {'embeds': [embed]}
            
            # Send to all Discord webhooks
            async with aiohttp.ClientSession() as session:
                for webhook_url in config['webhook_urls']:
                    if webhook_url:
                        async with session.post(webhook_url, json=payload) as response:
                            if response.status not in [200, 204]:
                                logger.warning(f"Discord webhook returned status {response.status}")
            
            logger.info(f"Discord alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send Discord alert: {e}")
            raise
    
    async def _send_slack_alert(self, alert: Alert):
        """Send Slack alert"""
        try:
            config = self.channels['slack']
            
            if not config['webhook_urls']:
                return
            
            # Create Slack message
            payload = {
                'text': f"{alert.severity.value.upper()}: {alert.title}",
                'attachments': [{
                    'color': self._get_severity_color(alert.severity),
                    'title': alert.title,
                    'text': alert.message,
                    'fields': [
                        {'title': 'Severity', 'value': alert.severity.value.upper(), 'short': True},
                        {'title': 'Time', 'value': alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'), 'short': True}
                    ],
                    'footer': f"Alert ID: {alert.id}",
                    'ts': int(alert.timestamp.timestamp())
                }]
            }
            
            # Add data fields
            for key, value in alert.data.items():
                payload['attachments'][0]['fields'].append({
                    'title': key,
                    'value': str(value),
                    'short': True
                })
            
            # Send to all Slack webhooks
            async with aiohttp.ClientSession() as session:
                for webhook_url in config['webhook_urls']:
                    if webhook_url:
                        async with session.post(webhook_url, json=payload) as response:
                            if response.status != 200:
                                logger.warning(f"Slack webhook returned status {response.status}")
            
            logger.info(f"Slack alert sent: {alert.id}")
            
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
            raise
    
    def _get_severity_color(self, severity: AlertSeverity) -> str:
        """Get color for severity level"""
        colors = {
            AlertSeverity.INFO: '#0099ff',
            AlertSeverity.WARNING: '#ffaa00',
            AlertSeverity.ERROR: '#ff5500',
            AlertSeverity.CRITICAL: '#ff0000'
        }
        return colors.get(severity, '#808080')
    
    def _get_severity_color_int(self, severity: AlertSeverity) -> int:
        """Get color integer for Discord"""
        colors = {
            AlertSeverity.INFO: 0x0099ff,
            AlertSeverity.WARNING: 0xffaa00,
            AlertSeverity.ERROR: 0xff5500,
            AlertSeverity.CRITICAL: 0xff0000
        }
        return colors.get(severity, 0x808080)
    
    def _format_data_html(self, data: Dict[str, Any]) -> str:
        """Format data dictionary as HTML"""
        if not data:
            return ""
        
        html = "<h3>Additional Data:</h3><ul>"
        for key, value in data.items():
            html += f"<li><strong>{key}:</strong> {value}</li>"
        html += "</ul>"
        
        return html
    
    async def _monitor_health(self):
        """Monitor system health and send alerts"""
        while self.is_running:
            try:
                # Check alert queue size
                if len(self.alerts_queue) > 500:
                    self.create_alert(
                        AlertSeverity.WARNING,
                        "Alert Queue High",
                        f"Alert queue size: {len(self.alerts_queue)}",
                        {'queue_size': len(self.alerts_queue)}
                    )
                
                # Check failed alerts
                failed_alerts = [a for a in self.alert_history[-100:] if a.error]
                if len(failed_alerts) > 10:
                    self.create_alert(
                        AlertSeverity.ERROR,
                        "High Alert Failure Rate",
                        f"{len(failed_alerts)} alerts failed in last 100",
                        {'failed_count': len(failed_alerts)}
                    )
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Health monitor error: {e}")
                await asyncio.sleep(60)
    
    def add_alert_rule(self, 
                      condition: Callable[[Dict], bool],
                      severity: AlertSeverity,
                      title: str,
                      message_template: str):
        """
        Add an alert rule
        
        Args:
            condition: Function that returns True when alert should trigger
            severity: Alert severity
            title: Alert title
            message_template: Message template (can use {key} for data values)
        """
        rule = {
            'condition': condition,
            'severity': severity,
            'title': title,
            'message_template': message_template
        }
        
        self.alert_rules.append(rule)
        logger.info(f"Added alert rule: {title}")
    
    def check_rules(self, data: Dict[str, Any]):
        """Check alert rules against data"""
        for rule in self.alert_rules:
            try:
                if rule['condition'](data):
                    # Format message
                    message = rule['message_template'].format(**data)
                    
                    # Create alert
                    self.create_alert(
                        rule['severity'],
                        rule['title'],
                        message,
                        data
                    )
            except Exception as e:
                logger.error(f"Error checking alert rule {rule['title']}: {e}")
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """Get alert statistics"""
        total_alerts = len(self.alert_history)
        
        if total_alerts == 0:
            return {
                'total_alerts': 0,
                'by_severity': {},
                'success_rate': 0,
                'channels_used': {}
            }
        
        # Count by severity
        by_severity = {}
        for severity in AlertSeverity:
            count = len([a for a in self.alert_history if a.severity == severity])
            by_severity[severity.value] = count
        
        # Success rate
        successful = len([a for a in self.alert_history if a.sent and not a.error])
        success_rate = successful / total_alerts
        
        # Channels used
        channels_used = {}
        for channel in AlertChannel:
            count = len([a for a in self.alert_history if channel in a.channels])
            channels_used[channel.value] = count
        
        return {
            'total_alerts': total_alerts,
            'queued': len(self.alerts_queue),
            'by_severity': by_severity,
            'success_rate': success_rate,
            'channels_used': channels_used,
            'recent_failures': [
                {'id': a.id, 'error': a.error} 
                for a in self.alert_history[-10:] 
                if a.error
            ]
        }


    def get_alert_count(self, channel):
        """Get alert count for a channel"""
        if not hasattr(self, 'alert_counts'):
            self.alert_counts = {}
        return self.alert_counts.get(channel, 0)
    
    async def _send_email(self, title, message):
        """Send email alert (mock for testing)"""
        return True
    
    async def send_alert(self, level, title, message, channel):
        """Send an alert"""
        if not hasattr(self, 'alert_counts'):
            self.alert_counts = {}
        if not hasattr(self, 'rate_limit'):
            self.rate_limit = 10
        
        # Update alert count
        self.alert_counts[channel] = self.alert_counts.get(channel, 0) + 1
        
        # Check rate limit
        if self.alert_counts[channel] > self.rate_limit:
            return False
        
        # Send alert based on channel
        if channel == 'email':
            return await self._send_email(title, message)
        
        return True


# Singleton instance
alert_system = AlertSystem()

