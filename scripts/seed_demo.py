#!/usr/bin/env python3
"""
Seed demo data for Auctor-lite.

This script creates sample documents and ingests them into the API.
"""

import os
import sys
from io import BytesIO
import requests

API_BASE = os.getenv("API_BASE", "http://localhost:8000")
AUTH_TOKEN = os.getenv("AUTH_TOKEN", "dev-secret")

# Sample documents
SAMPLE_DOCS = {
    "company_handbook.txt": """
COMPANY HANDBOOK

Welcome to Auctor Professional Services!

PTO POLICY
Employees receive 15 days of paid time off (PTO) annually. PTO accrues at a rate of 1.25 days per month.
Unused PTO can be carried over up to a maximum of 5 days into the next year.
All PTO requests must be submitted at least 2 weeks in advance through the HR portal.

WORKING HOURS
Our standard working hours are Monday through Friday, 9:00 AM to 5:00 PM.
Flexible working arrangements are available upon approval from your manager.
Remote work is permitted up to 3 days per week for eligible employees.

EXPENSE REIMBURSEMENT
Submit expense reports through the finance portal within 30 days of the expense.
Attach all original receipts for expenses over $25.
Reimbursement is typically processed within 10 business days.
Pre-approval is required for any single expense over $500.

BENEFITS
Health insurance coverage begins on the first day of employment.
We offer medical, dental, and vision insurance with the company covering 80% of premiums.
401(k) matching: Company matches 50% of contributions up to 6% of salary.
Life insurance: Company provides 2x annual salary in life insurance coverage.

ONBOARDING SCHEDULE
Week 1: IT setup, HR paperwork, team introductions
Week 2: Shadow senior team member, begin training modules
Week 3: First project assignment with mentorship
Week 4: One-on-one with manager to set 90-day goals

CODE OF CONDUCT
Treat all colleagues with respect and professionalism.
Maintain confidentiality of client and company information.
Report any concerns to HR immediately.
Zero tolerance for harassment or discrimination.
""",
    "it_procedures.txt": """
IT PROCEDURES AND POLICIES

LAPTOP SETUP
All new employees receive a company laptop on their first day.
Standard configuration includes VPN access, security software, and productivity tools.
Contact IT helpdesk for any setup issues: it@auctor.com or ext. 5555

SOFTWARE ACCESS
Request software licenses through the IT portal.
Most requests are approved within 24 hours.
For specialized software, manager approval is required.

SECURITY REQUIREMENTS
Enable two-factor authentication (2FA) on all company accounts.
Use a password manager for storing credentials.
Passwords must be at least 12 characters with mixed case, numbers, and symbols.
Never share your credentials with anyone, including IT staff.
Lock your computer when away from your desk.

VPN ACCESS
VPN is required when accessing company resources from outside the office.
Download the VPN client from the IT portal.
VPN credentials are separate from your regular login.
Contact IT if you experience connection issues.

HELP DESK
Email: it@auctor.com
Phone: Extension 5555
Portal: https://helpdesk.auctor.com
Average response time: 2 hours for normal priority tickets

EQUIPMENT RETURN
All company equipment must be returned upon termination.
Failure to return equipment may result in deductions from final paycheck.
""",
}


def ingest_document(filename: str, content: str):
    """Ingest a document into the API."""
    
    files = {
        "file": (filename, BytesIO(content.encode("utf-8")), "text/plain")
    }
    
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}"
    }
    
    print(f"Ingesting {filename}...")
    
    try:
        response = requests.post(
            f"{API_BASE}/ingest",
            files=files,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        
        result = response.json()
        print(f"✓ Ingested {result['ingested']} chunks from {filename}")
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Error ingesting {filename}: {e}")
        return None


def main():
    """Main function."""
    print(f"Seeding demo data to {API_BASE}")
    print("-" * 50)
    
    results = []
    for filename, content in SAMPLE_DOCS.items():
        result = ingest_document(filename, content)
        if result:
            results.append(result)
    
    print("-" * 50)
    print(f"Seeded {len(results)} documents")
    print("\nSample questions to try:")
    print("  - What is our PTO policy?")
    print("  - How do I submit expense reports?")
    print("  - What are the IT security requirements?")
    print("  - How do I access the VPN?")


if __name__ == "__main__":
    main()

