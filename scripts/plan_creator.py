#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Plan Creator - Generates Plan.md files for Qwen Code reasoning loop.

Creates structured task breakdown plans with checkboxes for tracking progress.
Used by Qwen Code to maintain context across multi-step tasks.

Usage:
    python scripts/plan_creator.py /path/to/vault --task "Task description"
"""

import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class PlanCreator:
    """Creates structured Plan.md files for task tracking."""
    
    def __init__(self, vault_path: str):
        """
        Initialize the Plan Creator.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.plans_folder = self.vault_path / 'Plans'
        self.plans_folder.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger('PlanCreator')
    
    def create_plan(self, task_name: str, objective: str, 
                    steps: List[str], source_file: Optional[str] = None,
                    priority: str = 'medium',
                    completion_criteria: Optional[List[str]] = None) -> Path:
        """
        Create a new Plan.md file.
        
        Args:
            task_name: Name of the task
            objective: What needs to be accomplished
            steps: List of steps to complete
            source_file: Optional source file that triggered this plan
            priority: Task priority (low, medium, high)
            completion_criteria: Optional list of completion criteria
            
        Returns:
            Path: Path to created plan file
        """
        timestamp = datetime.now().isoformat()
        plan_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Sanitize task name for filename
        safe_name = "".join(c if c.isalnum() or c in ' -_' else '_' for c in task_name)[:50]
        filename = f'PLAN_{safe_name}_{plan_id}.md'
        filepath = self.plans_folder / filename
        
        # Generate steps markdown
        steps_md = '\n'.join([f'- [ ] {step}' for step in steps])
        
        # Generate completion criteria
        if completion_criteria:
            criteria_md = '\n'.join([f'- [ ] {criterion}' for criterion in completion_criteria])
        else:
            criteria_md = '- [ ] All steps completed\n- [ ] Output verified\n- [ ] File moved to /Done/'
        
        # Source context
        source_context = f'**Source:** {source_file}' if source_file else '**Source:** Manual task creation'
        
        content = f'''---
created: {timestamp}
type: task_plan
status: in_progress
priority: {priority}
estimated_steps: {len(steps)}
completed_steps: 0
task_name: {task_name}
---

# Plan: {task_name}

## Objective

{objective}

## Context

{source_context}
**Deadline:** As soon as possible
**Related Files:** [[Company_Handbook]], [[Business_Goals]]

## Steps

{steps_md}

## Resources Needed

- [ ] Access to required systems/tools
- [ ] Information from relevant sources
- [ ] Approval for sensitive actions (if needed)

## Potential Blockers

1. Missing context - Mitigation: Search previous communications
2. Approval delays - Mitigation: Flag for urgent review
3. System issues - Mitigation: Retry with exponential backoff

## Completion Criteria

Task is complete when:
{criteria_md}

---

## Progress Log

| Timestamp | Step Completed | Notes |
|-----------|----------------|-------|
| | | |

---

*Created by Plan Creator - AI Employee Silver Tier (Qwen Code)*
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f"Created plan: {filepath.name}")
        
        return filepath
    
    def create_email_response_plan(self, email_file: Path) -> Path:
        """
        Create a plan for responding to an email.
        
        Args:
            email_file: Path to the email action file
            
        Returns:
            Path: Path to created plan file
        """
        # Read email file to get context
        content = email_file.read_text(encoding='utf-8')
        
        # Extract subject from frontmatter
        subject = "Unknown"
        from_addr = "Unknown"
        for line in content.split('\n')[:20]:
            if line.startswith('subject:'):
                subject = line.split(':', 1)[1].strip()
            elif line.startswith('from:'):
                from_addr = line.split(':', 1)[1].strip()
        
        task_name = f"Respond to Email: {subject[:40]}"
        
        objective = f"Draft and send a professional response to the email from {from_addr}."
        
        steps = [
            "Read full email content carefully",
            "Identify sender's request and urgency level",
            "Check Company_Handbook.md for response guidelines",
            "Search /Done/ for similar past responses",
            "Draft response email",
            "Create approval request in /Pending_Approval/",
            "Wait for human approval",
            "Send email via email_mcp_server",
            "Log action to /Logs/",
            "Move original email to /Done/"
        ]
        
        completion_criteria = [
            "Response drafted and reviewed",
            "Approval obtained (if required)",
            "Email sent successfully",
            "Action logged in audit trail"
        ]
        
        return self.create_plan(
            task_name=task_name,
            objective=objective,
            steps=steps,
            source_file=str(email_file),
            priority='high',
            completion_criteria=completion_criteria
        )
    
    def create_linkedin_post_plan(self, topic: str) -> Path:
        """
        Create a plan for creating a LinkedIn post.
        
        Args:
            topic: Topic for the LinkedIn post
            
        Returns:
            Path: Path to created plan file
        """
        task_name = f"Create LinkedIn Post: {topic[:40]}"
        
        objective = f"Create and publish a LinkedIn post about {topic} to generate business leads."
        
        steps = [
            "Identify key message and value proposition",
            "Draft post content (max 3000 characters)",
            "Add relevant hashtags (3-5)",
            "Review against Company_Handbook tone guidelines",
            "Create post draft via LinkedIn watcher",
            "Create approval request in /Pending_Approval/",
            "Wait for human approval",
            "Publish post after approval",
            "Track initial engagement metrics"
        ]
        
        completion_criteria = [
            "Post content drafted and reviewed",
            "Approval obtained",
            "Post published successfully",
            "Engagement tracked"
        ]
        
        return self.create_plan(
            task_name=task_name,
            objective=objective,
            steps=steps,
            source_file='Manual task creation',
            priority='medium',
            completion_criteria=completion_criteria
        )
    
    def get_plan_status(self, plan_file: Path) -> Dict:
        """
        Get the status of a plan.
        
        Args:
            plan_file: Path to the plan file
            
        Returns:
            dict: Plan status information
        """
        content = plan_file.read_text(encoding='utf-8')
        
        # Count checkboxes
        total_steps = content.count('- [ ]') + content.count('- [x]')
        completed_steps = content.count('- [x]')
        
        # Get status from frontmatter
        status = 'unknown'
        for line in content.split('\n')[:15]:
            if line.startswith('status:'):
                status = line.split(':', 1)[1].strip()
                break
        
        return {
            'file': str(plan_file),
            'status': status,
            'total_steps': total_steps,
            'completed_steps': completed_steps,
            'progress_percent': round((completed_steps / total_steps * 100) if total_steps > 0 else 0, 1)
        }
    
    def list_plans(self) -> List[Path]:
        """
        List all active plans.
        
        Returns:
            list: List of plan file paths
        """
        if not self.plans_folder.exists():
            return []
        
        plans = []
        for plan_file in self.plans_folder.glob('PLAN_*.md'):
            status = self.get_plan_status(plan_file)
            if status['status'] == 'in_progress':
                plans.append(plan_file)
        
        return sorted(plans, key=lambda p: p.stat().st_mtime, reverse=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Plan Creator')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--task', type=str, required=True, help='Task description')
    parser.add_argument('--objective', type=str, default='', help='Task objective')
    parser.add_argument('--steps', type=str, nargs='+', help='Task steps')
    parser.add_argument('--priority', type=str, default='medium', 
                        choices=['low', 'medium', 'high'], help='Task priority')
    parser.add_argument('--type', type=str, default='generic',
                        choices=['generic', 'email', 'linkedin'], help='Plan type')
    parser.add_argument('--source', type=str, default=None, help='Source file')
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)
    
    creator = PlanCreator(str(vault_path))
    
    if args.type == 'email' and args.source:
        # Create email response plan
        source_file = Path(args.source)
        if source_file.exists():
            plan_file = creator.create_email_response_plan(source_file)
        else:
            print(f"Error: Source file not found: {source_file}")
            sys.exit(1)
    elif args.type == 'linkedin':
        # Create LinkedIn post plan
        plan_file = creator.create_linkedin_post_plan(args.task)
    else:
        # Create generic plan
        steps = args.steps or ['Complete the task', 'Verify results', 'Log action']
        objective = args.objective or args.task
        
        plan_file = creator.create_plan(
            task_name=args.task,
            objective=objective,
            steps=steps,
            source_file=args.source,
            priority=args.priority
        )
    
    print(f"\n✓ Plan created: {plan_file}")
    print(f"\nTo process with Qwen Code:")
    print(f"  qwen \"Read and execute the plan in {plan_file.name}\"")


if __name__ == '__main__':
    main()
