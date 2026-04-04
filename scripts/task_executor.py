#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task Executor - Allows Qwen Code to perform file operations.

This script provides a command-line interface for Qwen Code to:
- Move files between folders (e.g., from /Needs_Action/ to /Done/)
- Create approval requests in /Pending_Approval/
- Create files in any vault folder

Usage:
    # Move a file
    python scripts/task_executor.py AI_Employee_Vault move --from "Needs_Action/EMAIL_test.md" --to "Done/EMAIL_test.md"
    
    # Create approval request
    python scripts/task_executor.py AI_Employee_Vault create-approval --file "EMAIL_test.md" --action "send_email" --to "user@example.com" --subject "Reply" --body "Message body"
    
    # Create any file
    python scripts/task_executor.py AI_Employee_Vault create --path "Pending_Approval/APPROVAL_test.md" --content "# Approval Request"
"""

import sys
import json
import argparse
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class TaskExecutor:
    """Executes file operations for Qwen Code."""

    def __init__(self, vault_path: str):
        """
        Initialize the task executor.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger('TaskExecutor')

        # Ensure all directories exist
        self.folders = [
            'Inbox', 'Inbox/Drop', 'Needs_Action', 'Plans',
            'Pending_Approval', 'Approved', 'Rejected',
            'In_Progress', 'Done', 'Logs', 'Briefings', 'Accounting'
        ]

        for folder in self.folders:
            (self.vault_path / folder).mkdir(parents=True, exist_ok=True)

        self.logger.info(f'TaskExecutor initialized for vault: {self.vault_path}')

    def move_file(self, from_path: str, to_path: str) -> dict:
        """
        Move a file from one location to another.

        Args:
            from_path: Source path relative to vault (e.g., "Needs_Action/EMAIL_test.md")
            to_path: Destination path relative to vault (e.g., "Done/EMAIL_test.md")

        Returns:
            dict: Result with success status and message
        """
        source = self.vault_path / from_path
        dest = self.vault_path / to_path

        # Ensure destination directory exists
        dest.parent.mkdir(parents=True, exist_ok=True)

        if not source.exists():
            return {
                'success': False,
                'error': f'Source file not found: {source}'
            }

        try:
            source.rename(dest)
            self.logger.info(f'Moved: {from_path} -> {to_path}')

            # Log the action
            self.log_action('move_file', {
                'from': from_path,
                'to': to_path
            })

            return {
                'success': True,
                'message': f'Moved {source.name} to {dest.parent.name}/'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to move file: {str(e)}'
            }

    def create_approval_request(self, source_file: str, action: str, **kwargs) -> dict:
        """
        Create an approval request file in /Pending_Approval/.

        Args:
            source_file: Name of the source file triggering approval
            action: Type of action (send_email, mark_as_read, payment, etc.)
            **kwargs: Additional metadata (to, subject, body, amount, etc.)

        Returns:
            dict: Result with success status and file path
        """
        timestamp = datetime.now()
        filename = f'APPROVAL_{source_file.replace(".md", "")}_{timestamp.strftime("%Y%m%d_%H%M%S")}.md'
        filepath = self.vault_path / 'Pending_Approval' / filename

        # Build metadata
        metadata_lines = [
            '---',
            'type: approval_request',
            f'action: {action}',
            f'source_file: {source_file}',
            f'created: {timestamp.isoformat()}',
            f'status: pending',
        ]

        # Add action-specific fields
        if action in ['send_email', 'send_draft']:
            if 'to' in kwargs:
                metadata_lines.append(f'to: {kwargs["to"]}')
            if 'subject' in kwargs:
                metadata_lines.append(f'subject: {kwargs["subject"]}')
            if 'body' in kwargs:
                metadata_lines.append('body: |')
                for line in kwargs['body'].split('\n'):
                    metadata_lines.append(f'    {line}')
            if 'gmail_id' in kwargs:
                metadata_lines.append(f'gmail_id: {kwargs["gmail_id"]}')
        elif action == 'payment':
            if 'amount' in kwargs:
                metadata_lines.append(f'amount: {kwargs["amount"]}')
            if 'recipient' in kwargs:
                metadata_lines.append(f'recipient: {kwargs["recipient"]}')

        metadata_lines.append('---')

        # Build content
        content_lines = [
            '',
            f'# Approval Request: {action.replace("_", " ").title()}',
            '',
            f'**Source File:** {source_file}',
            f'**Action Required:** {action.replace("_", " ")}',
            f'**Created:** {timestamp.strftime("%Y-%m-%d %H:%M:%S")}',
            '',
            '---',
            '',
            '## Details',
            ''
        ]

        # Add action-specific details
        if action in ['send_email', 'send_draft']:
            if 'to' in kwargs:
                content_lines.append(f'**To:** {kwargs["to"]}')
            if 'subject' in kwargs:
                content_lines.append(f'**Subject:** {kwargs["subject"]}')
            if 'body' in kwargs:
                content_lines.append(f'**Body:**')
                content_lines.append(kwargs['body'])
        elif action == 'payment':
            if 'amount' in kwargs:
                content_lines.append(f'**Amount:** {kwargs["amount"]}')
            if 'recipient' in kwargs:
                content_lines.append(f'**Recipient:** {kwargs["recipient"]}')

        content_lines.extend([
            '',
            '---',
            '',
            '## To Approve',
            'Move this file to `/Approved/` folder.',
            '',
            '## To Reject',
            'Move this file to `/Rejected/` folder.',
            '',
            '---',
            '',
            '*Created by TaskExecutor - Awaiting human approval*'
        ])

        content = '\n'.join(metadata_lines + content_lines)

        try:
            filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created approval request: {filename}')

            # Log the action
            self.log_action('create_approval', {
                'source_file': source_file,
                'action': action,
                'file': filename
            })

            return {
                'success': True,
                'message': f'Created approval request: {filename}',
                'file': str(filepath)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to create approval request: {str(e)}'
            }

    def create_file(self, path: str, content: str) -> dict:
        """
        Create a file in the vault.

        Args:
            path: Path relative to vault (e.g., "Plans/PROCESS_test.md")
            content: File content

        Returns:
            dict: Result with success status
        """
        filepath = self.vault_path / path

        # Ensure directory exists
        filepath.parent.mkdir(parents=True, exist_ok=True)

        try:
            filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created file: {path}')

            # Log the action
            self.log_action('create_file', {
                'path': path
            })

            return {
                'success': True,
                'message': f'Created: {filepath.name}',
                'file': str(filepath)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to create file: {str(e)}'
            }

    def list_folder(self, folder: str) -> dict:
        """
        List files in a folder.

        Args:
            folder: Folder name relative to vault (e.g., "Needs_Action")

        Returns:
            dict: List of files
        """
        folder_path = self.vault_path / folder

        if not folder_path.exists():
            return {
                'success': False,
                'error': f'Folder not found: {folder}'
            }

        files = [f.name for f in folder_path.iterdir() if f.is_file()]

        return {
            'success': True,
            'folder': folder,
            'files': files,
            'count': len(files)
        }

    def log_action(self, action_type: str, details: dict):
        """Log an action to the logs folder."""
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.vault_path / 'Logs' / f'{today}.jsonl'

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'task_executor',
            'details': details
        }

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Task Executor - File operations for Qwen Code',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Move a file
  python task_executor.py AI_Employee_Vault move --from "Needs_Action/test.md" --to "Done/test.md"

  # Create approval request
  python task_executor.py AI_Employee_Vault create-approval --file "EMAIL_test.md" --action "send_email" --to "user@example.com" --subject "Re: Test" --body "Reply body"

  # Create any file
  python task_executor.py AI_Employee_Vault create --path "Plans/test.md" --content "# Test Plan"

  # List folder
  python task_executor.py AI_Employee_Vault list --folder "Needs_Action"
        '''
    )

    parser.add_argument('vault_path', help='Path to Obsidian vault')

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Move command
    move_parser = subparsers.add_parser('move', help='Move a file')
    move_parser.add_argument('--from', dest='from_path', required=True,
                             help='Source path relative to vault')
    move_parser.add_argument('--to', dest='to_path', required=True,
                             help='Destination path relative to vault')

    # Create approval command
    approval_parser = subparsers.add_parser('create-approval', help='Create approval request')
    approval_parser.add_argument('--file', required=True,
                                 help='Source file name')
    approval_parser.add_argument('--action', required=True,
                                 choices=['send_email', 'send_draft', 'mark_as_read', 'payment', 'other'],
                                 help='Action type')
    approval_parser.add_argument('--to', help='Email recipient')
    approval_parser.add_argument('--subject', help='Email subject')
    approval_parser.add_argument('--body', help='Email body')
    approval_parser.add_argument('--amount', help='Payment amount')
    approval_parser.add_argument('--recipient', help='Payment recipient')
    approval_parser.add_argument('--gmail-id', help='Gmail message ID')
    approval_parser.add_argument('--metadata', type=json.loads,
                                 help='Additional metadata as JSON')

    # Create file command
    create_parser = subparsers.add_parser('create', help='Create a file')
    create_parser.add_argument('--path', required=True,
                               help='Path relative to vault')
    create_parser.add_argument('--content', required=True,
                               help='File content')

    # List command
    list_parser = subparsers.add_parser('list', help='List folder contents')
    list_parser.add_argument('--folder', required=True,
                             help='Folder name relative to vault')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    vault_path = Path(args.vault_path).resolve()

    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        return 1

    executor = TaskExecutor(str(vault_path))

    # Execute command
    if args.command == 'move':
        result = executor.move_file(args.from_path, args.to_path)

    elif args.command == 'create-approval':
        kwargs = {}
        if args.to:
            kwargs['to'] = args.to
        if args.subject:
            kwargs['subject'] = args.subject
        if args.body:
            kwargs['body'] = args.body
        if args.amount:
            kwargs['amount'] = args.amount
        if args.recipient:
            kwargs['recipient'] = args.recipient
        if args.gmail_id:
            kwargs['gmail_id'] = args.gmail_id
        if args.metadata:
            kwargs.update(args.metadata)

        result = executor.create_approval_request(args.file, args.action, **kwargs)

    elif args.command == 'create':
        result = executor.create_file(args.path, args.content)

    elif args.command == 'list':
        result = executor.list_folder(args.folder)

    else:
        print(f"Unknown command: {args.command}")
        return 1

    # Print result as JSON for easy parsing
    print(json.dumps(result, indent=2))

    return 0 if result.get('success', False) else 1


if __name__ == '__main__':
    sys.exit(main())
