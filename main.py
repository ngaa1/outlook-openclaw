#!/usr/bin/env python3
import sys
from datetime import datetime, timedelta
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, Confirm
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter

from src.config import Config
from src.auth import OutlookAuth
from src.email_client import EmailClient
from src.ai_processor import AIProcessor
from src.email_processor import EmailProcessor


class OutlookManagerApp:
    def __init__(self):
        self.console = Console()
        self.config = Config()
        self.auth = None
        self.email_client = None
        self.ai_processor = None
        self.email_processor = None
        self.current_emails = []
        self.session = PromptSession()
    
    def initialize(self):
        self.console.print("[bold blue]Initializing Outlook Email Manager...[/bold blue]\n")
        
        try:
            self.auth = OutlookAuth(self.config)
            self.console.print("[yellow]Authenticating with Microsoft Graph...[/yellow]")
            client = self.auth.authenticate()
            self.console.print("[green]✓ Authentication successful![/green]\n")
            
            self.email_client = EmailClient(client, self.config)
            self.ai_processor = AIProcessor(self.config)
            self.email_processor = EmailProcessor(self.email_client, self.ai_processor)
            
            return True
        except Exception as e:
            self.console.print(f"[red]✗ Initialization failed: {str(e)}[/red]")
            return False
    
    def display_email_list(self, emails, title="Emails"):
        if not emails:
            self.console.print("[yellow]No emails found.[/yellow]")
            return
        
        table = Table(title=title)
        table.add_column("#", style="cyan", no_wrap=True)
        table.add_column("Importance", style="magenta", no_wrap=True)
        table.add_column("Subject", style="green")
        table.add_column("Sender", style="yellow")
        table.add_column("Date", style="blue")
        table.add_column("Reply", style="red")
        
        for idx, email in enumerate(emails, 1):
            importance_color = {
                "high": "[red]HIGH[/red]",
                "medium": "[yellow]MED[/yellow]",
                "low": "[green]LOW[/green]"
            }.get(email.get("ai_importance", "low"), "[green]LOW[/green]")
            
            needs_reply = "[red]✓[/red]" if email.get("needs_reply") else ""
            
            try:
                date_obj = datetime.fromisoformat(email["received_date"].replace("Z", "+00:00"))
                date_str = date_obj.strftime("%Y-%m-%d %H:%M")
            except:
                date_str = email["received_date"]
            
            table.add_row(
                str(idx),
                importance_color,
                email["subject"][:50] + "..." if len(email["subject"]) > 50 else email["subject"],
                email["sender_name"] or email["sender"],
                date_str,
                needs_reply
            )
        
        self.console.print(table)
    
    def display_email_detail(self, email):
        self.console.print("\n")
        
        importance_color = {
            "high": "red",
            "medium": "yellow",
            "low": "green"
        }.get(email.get("ai_importance", "low"), "green")
        
        header = Table(show_header=False, box=None)
        header.add_row("[bold]Subject:[/bold]", email["subject"])
        header.add_row("[bold]From:[/bold]", f"{email['sender_name']} <{email['sender']}>")
        header.add_row("[bold]Date:[/bold]", email["received_date"])
        header.add_row("[bold]Importance:[/bold]", f"[{importance_color}]{email.get('ai_importance', 'low').upper()}[/{importance_color}]")
        header.add_row("[bold]Needs Reply:[/bold]", "[red]Yes[/red]" if email.get("needs_reply") else "[green]No[/green]")
        
        self.console.print(Panel(header, title="Email Details", border_style="blue"))
        
        if email.get("summary"):
            self.console.print("\n[bold cyan]AI Summary:[/bold cyan]")
            self.console.print(Panel(email["summary"], border_style="cyan"))
        
        if email.get("key_points"):
            self.console.print("\n[bold magenta]Key Points:[/bold magenta]")
            for point in email["key_points"]:
                self.console.print(f"  • {point}")
        
        self.console.print("\n[bold]Preview:[/bold]")
        self.console.print(email["body_preview"])
    
    def fetch_and_process_emails(self, max_count=None):
        self.console.print(f"\n[yellow]Fetching emails...[/yellow]")
        try:
            emails = self.email_client.get_emails(max_count=max_count)
            self.console.print(f"[green]✓ Fetched {len(emails)} emails[/green]")
            
            self.console.print("[yellow]Processing emails with AI...[/yellow]")
            self.current_emails = self.email_processor.process_emails(emails)
            self.console.print("[green]✓ Processing complete![/green]")
            
            return self.current_emails
        except Exception as e:
            self.console.print(f"[red]✗ Error: {str(e)}[/red]")
            return []
    
    def filter_emails_menu(self):
        if not self.current_emails:
            self.console.print("[yellow]No emails loaded. Please fetch emails first.[/yellow]")
            return
        
        while True:
            self.console.print("\n[bold]Filter Options:[/bold]")
            self.console.print("1. Filter by Importance")
            self.console.print("2. Filter by Sender")
            self.console.print("3. Filter by Date Range")
            self.console.print("4. Show Urgent Emails Only")
            self.console.print("5. Back to Main Menu")
            
            choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4", "5"], default="5")
            
            if choice == "1":
                importance = Prompt.ask("Select importance", choices=["high", "medium", "low"], default="high")
                filtered = self.email_processor.filter_by_importance(self.current_emails, importance)
                self.display_email_list(filtered, f"Emails - {importance.upper()} Importance")
                
            elif choice == "2":
                sender = Prompt.ask("Enter sender email or name")
                filtered = self.email_processor.filter_by_sender(self.current_emails, sender)
                self.display_email_list(filtered, f"Emails from '{sender}'")
                
            elif choice == "3":
                days = Prompt.ask("Show emails from last N days", default="7")
                try:
                    days = int(days)
                    end_date = datetime.now()
                    start_date = end_date - timedelta(days=days)
                    filtered = self.email_processor.filter_by_date_range(self.current_emails, start_date, end_date)
                    self.display_email_list(filtered, f"Emails from last {days} days")
                except ValueError:
                    self.console.print("[red]Invalid number[/red]")
                
            elif choice == "4":
                urgent = self.email_processor.get_urgent_emails(self.current_emails)
                self.display_email_list(urgent, "Urgent Emails")
                
            elif choice == "5":
                break
    
    def main_menu(self):
        while True:
            self.console.print("\n" + "="*50)
            self.console.print("[bold blue]Outlook Email Manager[/bold blue]")
            self.console.print("="*50)
            self.console.print("1. Fetch & Process New Emails")
            self.console.print("2. View All Emails")
            self.console.print("3. Filter Emails")
            self.console.print("4. View Email Details")
            self.console.print("5. Exit")
            
            choice = Prompt.ask("\nChoose an option", choices=["1", "2", "3", "4", "5"], default="1")
            
            if choice == "1":
                max_count = Prompt.ask("Number of emails to fetch", default=str(self.config.max_emails))
                try:
                    max_count = int(max_count)
                except ValueError:
                    max_count = self.config.max_emails
                self.fetch_and_process_emails(max_count)
                
            elif choice == "2":
                if self.current_emails:
                    self.display_email_list(self.current_emails, "All Emails")
                else:
                    self.console.print("[yellow]No emails loaded. Please fetch emails first.[/yellow]")
                    
            elif choice == "3":
                self.filter_emails_menu()
                
            elif choice == "4":
                if not self.current_emails:
                    self.console.print("[yellow]No emails loaded. Please fetch emails first.[/yellow]")
                    continue
                self.display_email_list(self.current_emails, "Select Email")
                idx_str = Prompt.ask("Enter email number")
                try:
                    idx = int(idx_str) - 1
                    if 0 <= idx < len(self.current_emails):
                        self.display_email_detail(self.current_emails[idx])
                    else:
                        self.console.print("[red]Invalid number[/red]")
                except ValueError:
                    self.console.print("[red]Invalid number[/red]")
                    
            elif choice == "5":
                self.console.print("[bold blue]Goodbye![/bold blue]")
                break


def main():
    app = OutlookManagerApp()
    
    if not app.initialize():
        sys.exit(1)
    
    app.main_menu()


if __name__ == "__main__":
    main()
