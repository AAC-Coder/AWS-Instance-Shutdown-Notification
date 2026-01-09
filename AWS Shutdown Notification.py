#!/usr/bin/env python3
"""
PILOT TESTING SCRIPT - AAC - FIXED FOR MULTIPLE RECIPIENTS
"""

import smtplib
import socket
import platform
import os
import datetime
import subprocess
import time
import sys
import json
import uuid
import getpass
import traceback
import email.utils
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')

class ForceShutdownNotifier314:
    """Force shutdown notifier for Python 3.14.2 with 30-second delay."""
    
    def __init__(self):
        """Initialize with force shutdown configuration."""
        self.start_time = datetime.datetime.now()
        self.script_version = "7.1"  # Updated version
        self.script_name = "ForceShutdown"
        self.email_sent = False
        self.errors = []
        self.execution_steps = []
        
        # =================================================================
        # CONFIGURATION - EDIT THESE VALUES
        # =================================================================
        
        # ⚠️ EMAIL CONFIGURATION - 
        self.SENDER_EMAIL = "aac.innov2@gmail.com"         
        self.SENDER_PASSWORD = ""
        
        # ⚠️ RECIPIENT LIST - FIXED FOR MULTIPLE RECIPIENTS
        self.RECIPIENTS = [
            "aac@innovativecontrols.com.ph",
            "kns@innovativecontrols.com.ph",
            "maricel.pelegrino@pcsi.com.ph",
            "kristine.pelino@pcsi.com.ph"
        ]
        
        # CC Recipients (optional)
        self.CC_RECIPIENTS = []  # Add CC emails if needed
        
        # SMTP Configuration
        self.SMTP_SERVER = "smtp.gmail.com"    # Gmail
        self.SMTP_PORT = 587                    # TLS port
        self.SMTP_TIMEOUT = 30                  # Increased timeout for multiple recipients
        
        # ⚠️ SHUTDOWN CONFIGURATION - FORCE SHUTDOWN ENABLED
        self.SHUTDOWN_DELAY_SECONDS = 30        # ⚠️ SECONDS DELAY
        self.FORCE_SHUTDOWN = True              # ⚠️ FORCE SHUTDOWN ENABLED
        self.MAX_EMAIL_RETRIES = 3              # Increased retries
        self.RETRY_DELAY = 5                    # Increased delay between retries
        
        # ⚠️ SAFETY SETTINGS
        self.ALLOW_CANCELLATION = True
        self.CANCELLATION_WINDOW = 10           # ⚠️ seconds to cancel
        
        # Logging
        self.log_file = "force_shutdown.log"
        
        # =================================================================
        # END CONFIGURATION
        # =================================================================
        
        # System info
        self.system_info = {}
        self.is_windows = platform.system() == "Windows"
        self.internet_available = False
        
        # Display configuration
        print("\n" + "!"*70)
        print("⚠️  FORCE SHUTDOWN NOTIFIER - CONFIGURATION LOADED")
        print("!"*70)
        print(f"Delay: {self.SHUTDOWN_DELAY_SECONDS} seconds")
        print(f"Force Shutdown: {'ENABLED ⚠️' if self.FORCE_SHUTDOWN else 'Disabled'}")
        print(f"Cancellation: {self.CANCELLATION_WINDOW} seconds")
        print(f"Recipients: {len(self.RECIPIENTS)}")
        for i, recipient in enumerate(self.RECIPIENTS, 1):
            print(f"  {i}. {recipient}")
        print("!"*70 + "\n")
    
    def log(self, message: str, level: str = "INFO", show_time: bool = True):
        """Fast logging function."""
        if show_time:
            timestamp = datetime.datetime.now().strftime('%H:%M:%S')
            prefix = f"[{timestamp}] "
        else:
            prefix = ""
        
        # Icons for different levels
        if level == "ERROR":
            icon = "❌"
            color = "\033[91m" if sys.stdout.isatty() else ""
        elif level == "WARNING":
            icon = "⚠️"
            color = "\033[93m" if sys.stdout.isatty() else ""
        elif level == "SUCCESS":
            icon = "✅"
            color = "\033[92m" if sys.stdout.isatty() else ""
        elif level == "COUNTDOWN":
            icon = "⏰"
            color = "\033[96m" if sys.stdout.isatty() else ""
        elif level == "EMAIL":
            icon = "📧"
            color = "\033[95m" if sys.stdout.isatty() else ""
        else:
            icon = "ℹ️"
            color = "\033[94m" if sys.stdout.isatty() else ""
        
        reset = "\033[0m" if sys.stdout.isatty() else ""
        
        # Print to console
        print(f"{color}{icon} {prefix}{message}{reset}")
        
        # Log to file
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [{level}] {message}\n")
        except:
            pass
    
    def get_quick_system_info(self):
        """Get essential system information quickly."""
        try:
            info = {
                'hostname': socket.gethostname(),
                'username': getpass.getuser(),
                'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'date': datetime.datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.datetime.now().strftime('%H:%M:%S'),
                'platform': platform.platform(),
                'python_version': platform.python_version()
            }
            
            # Get IP address - multiple methods
            ip_address = None
            
            # Method 1: Direct connection
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip_address = s.getsockname()[0]
                s.close()
            except:
                pass
            
            # Method 2: Hostname
            if not ip_address:
                try:
                    ip_address = socket.gethostbyname(info['hostname'])
                except:
                    ip_address = "127.0.0.1"
            
            info['ip_address'] = ip_address
            
            # Get additional IPs if possible
            try:
                # Try to get all IPs
                import netifaces
                ip_list = []
                for iface in netifaces.interfaces():
                    try:
                        if netifaces.AF_INET in netifaces.ifaddresses(iface):
                            for addr in netifaces.ifaddresses(iface)[netifaces.AF_INET]:
                                ip = addr['addr']
                                if ip != '127.0.0.1':
                                    ip_list.append(ip)
                    except:
                        continue
                info['all_ips'] = ', '.join(ip_list) if ip_list else ip_address
            except ImportError:
                info['all_ips'] = ip_address
            
            self.system_info = info
            self.log(f"System: {info['hostname']} @ {info['ip_address']}")
            return info
            
        except Exception as e:
            self.log(f"Error getting system info: {str(e)}", "WARNING")
            # Return minimal info
            return {
                'hostname': 'Unknown',
                'username': 'Unknown',
                'ip_address': 'Unknown',
                'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'date': datetime.datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.datetime.now().strftime('%H:%M:%S')
            }
    
    def check_internet_fast(self):
        """Quick internet connectivity check."""
        try:
            # Try DNS lookup first (fastest)
            socket.gethostbyname("google.com")
            self.internet_available = True
            self.log("Internet: Available")
            return True
        except:
            try:
                # Try HTTP connection
                import urllib.request
                urllib.request.urlopen("http://www.google.com", timeout=3)
                self.internet_available = True
                self.log("Internet: Available")
                return True
            except:
                self.internet_available = False
                self.log("Internet: Not available", "WARNING")
                return False
    
    def test_smtp_connection(self):
        """Test SMTP connection before sending emails."""
        self.log("Testing SMTP connection...", "EMAIL")
        try:
            with smtplib.SMTP(self.SMTP_SERVER, self.SMTP_PORT, timeout=self.SMTP_TIMEOUT) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(self.SENDER_EMAIL, self.SENDER_PASSWORD)
                server.noop()  # Test connection
            self.log("SMTP connection test successful", "SUCCESS")
            return True
        except smtplib.SMTPAuthenticationError as e:
            self.log(f"SMTP Authentication failed: {str(e)}", "ERROR")
            self.log("Please verify your email and password", "INFO")
            return False
        except Exception as e:
            self.log(f"SMTP connection test failed: {str(e)}", "ERROR")
            return False
    
    def send_force_shutdown_email(self):
        """Send force shutdown notification email to multiple recipients."""
        if not self.internet_available:
            self.log("Cannot send email - no internet", "ERROR")
            return False
        
        # Validate configuration
        if not self.SENDER_EMAIL or "@" not in self.SENDER_EMAIL:
            self.log("Invalid sender email", "ERROR")
            return False
        
        if not self.SENDER_PASSWORD:
            self.log("No email password", "ERROR")
            return False
        
        if not self.RECIPIENTS:
            self.log("No recipients specified", "ERROR")
            return False
        
        # Test SMTP connection first
        if not self.test_smtp_connection():
            self.log("SMTP connection test failed", "ERROR")
            return False
        
        # Create email content
        subject = f"⚠️ FORCE SHUTDOWN: {self.system_info['hostname']} in {self.SHUTDOWN_DELAY_SECONDS}s"
        
        body = f"""
        ⚠️⚠️⚠️ FORCE SHUTDOWN NOTIFICATION ⚠️⚠️⚠️
        
        CRITICAL: Server force shutdown initiated
        
        SERVER INFORMATION:
        • Hostname:      {self.system_info['hostname']}
        • IP Address:    {self.system_info['ip_address']}
        • Username:      {self.system_info['username']}
        • Platform:      {self.system_info['platform']}
        
        SHUTDOWN DETAILS:
        • Time:          {self.system_info['timestamp']}
        • Date:          {self.system_info['date']}
        • Shutdown Type: FORCE SHUTDOWN
        • Delay:         {self.SHUTDOWN_DELAY_SECONDS} seconds
        • Force Flag:    ENABLED
        
        ⚠️⚠️⚠️ CRITICAL WARNINGS ⚠️⚠️⚠️
        1. ALL applications will be FORCE CLOSED
        2. NO save dialogs will be shown
        3. Unsaved work WILL BE LOST
        4. Immediate termination of all processes
        
        NOTIFICATION DETAILS:
        • Script:        {self.script_name} v{self.script_version}
        • Python:        {self.system_info['python_version']}
        • Recipients:    {len(self.RECIPIENTS)}
        
        EMERGENCY ACTION:
        • To cancel:     Stop Python process immediately
        • Time left:     {self.CANCELLATION_WINDOW} seconds from notification
        
        {'='*60}
        THIS IS A FORCE SHUTDOWN - NO RECOVERY POSSIBLE AFTER EXECUTION
        {'='*60}
        
        🚨 AUTOMATED FORCE SHUTDOWN NOTIFICATION 🚨
        """
        
        all_recipients = self.RECIPIENTS + self.CC_RECIPIENTS
        
        for attempt in range(1, self.MAX_EMAIL_RETRIES + 1):
            self.log(f"Email attempt {attempt}/{self.MAX_EMAIL_RETRIES}", "EMAIL")
            
            try:
                # Create message
                msg = MIMEMultipart()
                msg['From'] = self.SENDER_EMAIL
                msg['To'] = ", ".join(self.RECIPIENTS)
                if self.CC_RECIPIENTS:
                    msg['Cc'] = ", ".join(self.CC_RECIPIENTS)
                msg['Subject'] = subject
                msg['Date'] = email.utils.formatdate(localtime=True)
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
                msg['Importance'] = 'high'
                
                # Custom headers
                msg['X-Force-Shutdown'] = 'true'
                msg['X-Shutdown-Delay'] = str(self.SHUTDOWN_DELAY_SECONDS)
                msg['X-Server-Hostname'] = self.system_info['hostname']
                msg['X-Recipient-Count'] = str(len(all_recipients))
                
                msg.attach(MIMEText(body, 'plain', 'utf-8'))
                
                # Send email - FIXED FOR MULTIPLE RECIPIENTS
                with smtplib.SMTP(self.SMTP_SERVER, self.SMTP_PORT, timeout=self.SMTP_TIMEOUT) as server:
                    server.starttls()
                    server.login(self.SENDER_EMAIL, self.SENDER_PASSWORD)
                    
                    # Use sendmail instead of send_message for better control
                    failed_recipients = server.sendmail(
                        self.SENDER_EMAIL,
                        all_recipients,
                        msg.as_string()
                    )
                
                if not failed_recipients:
                    self.log(f"✅ Email successfully sent to {len(all_recipients)} recipients:", "SUCCESS")
                    for i, recipient in enumerate(all_recipients, 1):
                        self.log(f"  {i}. {recipient}", "SUCCESS")
                    self.email_sent = True
                    
                    # Save confirmation
                    self.save_email_confirmation()
                    return True
                else:
                    failed_list = list(failed_recipients.keys())
                    self.log(f"⚠️ Failed to send to {len(failed_list)} recipients: {', '.join(failed_list)}", "WARNING")
                    
                    # If all failed, retry
                    if len(failed_list) == len(all_recipients):
                        raise Exception(f"All recipients failed: {', '.join(failed_list)}")
                    else:
                        # Some succeeded, consider it a partial success
                        self.log(f"✅ Partial success: Sent to {len(all_recipients) - len(failed_list)} recipients", "SUCCESS")
                        self.email_sent = True
                        self.save_email_confirmation()
                        return True
                    
            except smtplib.SMTPAuthenticationError as e:
                self.log(f"Email auth failed: {str(e)}", "ERROR")
                self.log("For Gmail: Use App Password, not regular password", "INFO")
                if attempt == self.MAX_EMAIL_RETRIES:
                    return False
                    
            except smtplib.SMTPRecipientsRefused as e:
                self.log(f"Recipients refused: {str(e)}", "ERROR")
                self.log("Check recipient email addresses", "INFO")
                if attempt == self.MAX_EMAIL_RETRIES:
                    return False
                    
            except Exception as e:
                error_msg = str(e)
                self.log(f"Email attempt {attempt} failed: {error_msg[:100]}", 
                        "ERROR" if attempt == self.MAX_EMAIL_RETRIES else "WARNING")
                
                if attempt < self.MAX_EMAIL_RETRIES:
                    self.log(f"Waiting {self.RETRY_DELAY} seconds before retry...", "EMAIL")
                    time.sleep(self.RETRY_DELAY)
                else:
                    self.log("Maximum retry attempts reached", "ERROR")
                    return False
        
        return False
    
    def save_email_confirmation(self):
        """Save email confirmation."""
        try:
            all_recipients = self.RECIPIENTS + self.CC_RECIPIENTS
            confirmation = {
                'timestamp': datetime.datetime.now().isoformat(),
                'email_sent': self.email_sent,
                'server': self.system_info['hostname'],
                'ip': self.system_info['ip_address'],
                'shutdown_delay': self.SHUTDOWN_DELAY_SECONDS,
                'force_shutdown': self.FORCE_SHUTDOWN,
                'recipients': all_recipients,
                'recipients_count': len(all_recipients)
            }
            
            with open('shutdown_confirmation.json', 'w', encoding='utf-8') as f:
                json.dump(confirmation, f, indent=2)
                
            self.log(f"Email confirmation saved with {len(all_recipients)} recipients", "SUCCESS")
                
        except Exception as e:
            self.log(f"Could not save confirmation: {str(e)}", "WARNING")
    
    def display_force_countdown(self):
        """Display force shutdown countdown."""
        delay = self.SHUTDOWN_DELAY_SECONDS
        cancel_window = self.CANCELLATION_WINDOW
        
        self.log(f"⚠️ FORCE SHUTDOWN COUNTDOWN: {delay} SECONDS", "COUNTDOWN")
        
        print("\n" + "="*70)
        print("⚠️  FORCE SHUTDOWN COUNTDOWN")
        print("="*70)
        print(f"Server:    {self.system_info['hostname']}")
        print(f"IP:        {self.system_info['ip_address']}")
        print(f"User:      {self.system_info['username']}")
        print(f"Time:      {self.system_info['time']}")
        print("="*70)
        print("🚨 CRITICAL: FORCE SHUTDOWN ENABLED")
        print(f"⏰ Delay:   {delay} seconds")
        print(f"💥 Force:   YES - No save dialogs!")
        print(f"🛑 Cancel:  First {cancel_window} seconds (Ctrl+C)")
        print("="*70)
        print("⚠️  WARNING: All applications will be FORCE CLOSED")
        print("⚠️  WARNING: Unsaved work WILL BE LOST")
        print("="*70 + "\n")
        
        try:
            start_time = time.time()
            
            for i in range(delay, 0, -1):
                elapsed = time.time() - start_time
                remaining = delay - elapsed
                
                # Calculate progress
                progress = int((delay - i) / delay * 50)
                bar = "█" * progress + "░" * (50 - progress)
                percent = int((delay - i) / delay * 100)
                
                # Status indicators
                mins = int(remaining // 60)
                secs = int(remaining % 60)
                
                # Color and emoji based on time
                if remaining <= 10:
                    status = "🚨"
                    color = "\033[91m" if sys.stdout.isatty() else ""
                elif remaining <= cancel_window:
                    status = "⚠️ CANCEL"
                    color = "\033[93m" if sys.stdout.isatty() else ""
                else:
                    status = "⏰"
                    color = "\033[96m" if sys.stdout.isatty() else ""
                
                reset = "\033[0m" if sys.stdout.isatty() else ""
                
                # Display countdown
                if sys.stdout.isatty():
                    print(f"\r{color}{status} {mins:02d}:{secs:02d} [{bar}] {percent:3d}%{reset}", 
                          end="", flush=True)
                else:
                    print(f"\r{status} {mins:02d}:{secs:02d} [{bar}] {percent:3d}%", 
                          end="", flush=True)
                
                time.sleep(1)
            
            print("\n\n✅ Countdown complete. Executing FORCE SHUTDOWN...")
            
        except KeyboardInterrupt:
            elapsed = time.time() - start_time if 'start_time' in locals() else 0
            
            if self.ALLOW_CANCELLATION and elapsed < cancel_window:
                print("\n\n🛑 FORCE SHUTDOWN CANCELLED BY USER")
                self.log("Force shutdown cancelled by user", "WARNING")
                raise KeyboardInterrupt
            else:
                print(f"\n\n⛔ Cancellation window expired ({elapsed:.0f}s > {cancel_window}s)")
                print("Continuing with force shutdown...")
                remaining = delay - elapsed
                if remaining > 0:
                    time.sleep(remaining)
    
    def execute_windows_force_shutdown(self):
        """Execute Windows force shutdown command."""
        if not self.is_windows:
            self.log("❌ Force shutdown only works on Windows", "ERROR")
            return False
        
        try:
            # ⚠️ WINDOWS FORCE SHUTDOWN COMMAND
            # /s = shutdown
            # /f = force (close applications without warning)
            # /t 2 = 2-second final delay
            # /c = comment
            comment = f"Force shutdown via Python {platform.python_version()} - Server: {self.system_info['hostname']} - Notified: {len(self.RECIPIENTS)} recipients"
            cmd = f'shutdown /s /f /t 2 /c "{comment}"'
            
            self.log(f"Executing: {cmd}")
            
            # Final warning display
            print("\n" + "!"*70)
            print("🚨 EXECUTING FORCE SHUTDOWN")
            print("!"*70)
            print(f"Server:      {self.system_info['hostname']}")
            print(f"IP:          {self.system_info['ip_address']}")
            print(f"Time:        {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Python:      {platform.python_version()}")
            print("!"*70)
            print("💥 FORCE FLAG: ENABLED")
            print("💥 Applications: WILL BE FORCE CLOSED")
            print("💥 Save dialogs: WILL NOT APPEAR")
            print("!"*70)
            print("Final countdown...")
            print("!"*70 + "\n")
            
            # Final 3-second countdown
            for i in range(3, 0, -1):
                print(f"🚀 Force shutdown in {i}...")
                time.sleep(1)
            
            # Execute force shutdown
            self.log("Sending force shutdown command...", "COUNTDOWN")
            
            # Method 1: subprocess.run
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    self.log("✅ Force shutdown command executed successfully", "SUCCESS")
                    return True
                else:
                    self.log(f"Command returned error: {result.stderr}", "WARNING")
            except subprocess.TimeoutExpired:
                self.log("Command timed out (may still execute)", "WARNING")
                return True
            
            # Method 2: os.system fallback
            try:
                os.system(cmd)
                self.log("Force shutdown command sent via os.system", "SUCCESS")
                return True
            except Exception as e:
                self.log(f"os.system failed: {str(e)}", "ERROR")
                
            # Method 3: Direct command execution
            try:
                subprocess.Popen(cmd, shell=True)
                self.log("Force shutdown command sent via Popen", "SUCCESS")
                return True
            except Exception as e:
                self.log(f"Popen failed: {str(e)}", "ERROR")
            
            return False
            
        except Exception as e:
            self.log(f"Force shutdown execution failed: {str(e)}", "ERROR")
            self.log("Trying last resort shutdown...", "WARNING")
            
            # Last resort: try multiple shutdown methods
            methods = [
                "shutdown /s /f /t 0",
                "shutdown /s /f",
                "shutdown /s /t 0"
            ]
            
            for method in methods:
                try:
                    os.system(method)
                    time.sleep(1)
                except:
                    continue
            
            return True  # Assume at least one worked
    
    def execute_other_shutdown(self):
        """Execute shutdown for non-Windows systems."""
        system = platform.system().lower()
        
        if system == "linux":
            cmd = "sudo shutdown -h now -f"  # -f for force
            self.log(f"Linux force shutdown: {cmd}", "WARNING")
            # Note: Actual execution requires proper permissions
            # os.system(cmd)
            
        elif system == "darwin":  # macOS
            cmd = "sudo shutdown -h now"
            self.log(f"macOS shutdown: {cmd}", "WARNING")
            # Note: Actual execution requires proper permissions
            # os.system(cmd)
            
        else:
            self.log(f"Unsupported system: {system}", "ERROR")
            return False
        
        return True
    
    def save_execution_summary(self):
        """Save execution summary."""
        try:
            summary = {
                'script': {
                    'name': self.script_name,
                    'version': self.script_version,
                    'start_time': self.start_time.isoformat(),
                    'end_time': datetime.datetime.now().isoformat(),
                    'duration': (datetime.datetime.now() - self.start_time).total_seconds()
                },
                'system': self.system_info,
                'shutdown': {
                    'delay_seconds': self.SHUTDOWN_DELAY_SECONDS,
                    'force_shutdown': self.FORCE_SHUTDOWN,
                    'cancellation_window': self.CANCELLATION_WINDOW,
                    'email_sent': self.email_sent
                },
                'email': {
                    'sender': self.SENDER_EMAIL,
                    'recipients': self.RECIPIENTS + self.CC_RECIPIENTS,
                    'recipient_count': len(self.RECIPIENTS + self.CC_RECIPIENTS)
                },
                'errors': self.errors
            }
            
            filename = f"force_shutdown_summary_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, default=str)
            
            self.log(f"Summary saved: {filename}")
            
        except Exception as e:
            self.log(f"Could not save summary: {str(e)}", "WARNING")
    
    def display_final_summary(self):
        """Display final execution summary."""
        all_recipients = self.RECIPIENTS + self.CC_RECIPIENTS
        
        print("\n" + "="*70)
        print("🏁 FORCE SHUTDOWN EXECUTION SUMMARY")
        print("="*70)
        print(f"Script:     {self.script_name} v{self.script_version}")
        print(f"Python:     {platform.python_version()}")
        print(f"Start Time: {self.start_time.strftime('%H:%M:%S')}")
        print(f"End Time:   {datetime.datetime.now().strftime('%H:%M:%S')}")
        print(f"Duration:   {(datetime.datetime.now() - self.start_time).total_seconds():.1f}s")
        print("="*70)
        print(f"Server:     {self.system_info['hostname']}")
        print(f"IP:         {self.system_info['ip_address']}")
        print(f"User:       {self.system_info['username']}")
        print("="*70)
        print(f"Email:      {'✅ SENT' if self.email_sent else '❌ FAILED'}")
        print(f"Recipients: {len(all_recipients)}")
        for i, recipient in enumerate(all_recipients, 1):
            print(f"  {i}. {recipient}")
        print(f"Delay:      {self.SHUTDOWN_DELAY_SECONDS} seconds")
        print(f"Force:      {'✅ ENABLED' if self.FORCE_SHUTDOWN else '❌ DISABLED'}")
        print(f"Errors:     {len(self.errors)}")
        print("="*70)
        
        if not self.email_sent:
            print("\n⚠️  WARNING: Email notification failed!")
            print("   Force shutdown still executed")
        
        print("\n" + "="*70)
        print("👋 Force shutdown initiated. Goodbye!")
        print("="*70)
    
    def run_force_shutdown(self):
        """Main execution method for force shutdown."""
        print("\n" + "="*70)
        print("🚀 FORCE SHUTDOWN NOTIFIER - 30 SECOND DELAY")
        print("="*70)
        print("⚠️  WARNING: FORCE SHUTDOWN ENABLED")
        print(f"⏰ Delay: {self.SHUTDOWN_DELAY_SECONDS} seconds")
        print(f"💥 Force: YES - No save dialogs")
        print("="*70)
        print("Starting in 3 seconds...")
        print("="*70 + "\n")
        time.sleep(3)
        
        try:
            # STEP 1: Get system information
            self.log("STEP 1: Gathering system information...")
            self.get_quick_system_info()
            
            # STEP 2: Check internet
            self.log("STEP 2: Checking internet connectivity...")
            self.check_internet_fast()
            
            # STEP 3: Send force shutdown email
            self.log("STEP 3: Sending force shutdown notification...")
            self.log(f"Attempting to send to {len(self.RECIPIENTS)} recipients", "EMAIL")
            email_sent = self.send_force_shutdown_email()
            
            if not email_sent:
                self.log("❌ Email notification failed", "ERROR")
                self.log("Continue with force shutdown anyway? (y/n): ", "WARNING", False)
                response = input().strip().lower()
                if response != 'y' and response != 'yes':
                    self.log("Force shutdown cancelled by user", "WARNING")
                    self.save_execution_summary()
                    return
            
            # STEP 4: Countdown
            self.log(f"STEP 4: {self.SHUTDOWN_DELAY_SECONDS}-second countdown...")
            try:
                self.display_force_countdown()
            except KeyboardInterrupt:
                self.log("Force shutdown cancelled by user", "WARNING")
                self.save_execution_summary()
                return
            
            # STEP 5: Execute force shutdown
            self.log("STEP 5: Executing force shutdown...")
            if self.is_windows:
                shutdown_success = self.execute_windows_force_shutdown()
            else:
                shutdown_success = self.execute_other_shutdown()
            
            # STEP 6: Final summary
            self.save_execution_summary()
            self.display_final_summary()
            
            # Brief pause before shutdown (if still running)
            time.sleep(2)
            
        except KeyboardInterrupt:
            self.log("\n⚠️  Force shutdown cancelled by user", "WARNING")
            self.save_execution_summary()
        except Exception as e:
            self.log(f"\n❌ Unexpected error: {str(e)}", "ERROR")
            self.log(traceback.format_exc()[-500:], "ERROR")
            self.save_execution_summary()


def main():
    """Main entry point."""
    print("\n" + "!"*80)
    print("⚠️  FORCE SHUTDOWN NOTIFICATION SYSTEM")
    print("!"*80)
    print("CONFIGURATION:")
    print(f"• Force Shutdown: ENABLED")
    print(f"• Delay: 30 seconds")
    print(f"• Cancellation: 10 seconds")
    print(f"• Email: Required before shutdown")
    print(f"• Recipients: 4")
    print("!"*80)
    print("⚠️  CRITICAL WARNING:")
    print("• ALL applications will be FORCE CLOSED")
    print("• NO save dialogs will appear")
    print("• Unsaved work WILL BE LOST")
    print("!"*80)
    print("Starting in 5 seconds...")
    print("Press Ctrl+C NOW to abort completely")
    print("!"*80)
    
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        print("\n\n🛑 COMPLETE ABORT - No actions taken")
        sys.exit(0)
    
    # Create and run notifier
    notifier = ForceShutdownNotifier314()
    notifier.run_force_shutdown()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nScript terminated before execution")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        print("Please check your configuration")
        sys.exit(1)
