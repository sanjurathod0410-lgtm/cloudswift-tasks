import os
import fitz  # PyMuPDF

os.makedirs("sample_pdfs", exist_ok=True)

sops = {
    "server_restart_sop.pdf": [
        "CloudSwift SOP-101: Production Server Restart Procedure\n\n"
        "1. Purpose and Scope\n"
        "This document outlines the standard operating procedure for safely restarting "
        "CloudSwift Linux production application servers. Following these steps prevents "
        "data corruption, dropped user sessions, and false-positive monitoring alerts.\n\n"
        "2. Pre-Restart Checklist\n"
        "Before initiating a reboot, verify that active traffic has been drained from the "
        "target node via the AWS Application Load Balancer. Confirm that no database "
        "migrations or cron backups are currently executing on the host.",
        
        "3. Execution Steps\n"
        "Step 1: SSH into the bastion host and connect to the target instance.\n"
        "Step 2: Enable maintenance mode in Datadog for 15 minutes to suppress alerts.\n"
        "Step 3: Stop the application service gracefully using 'sudo systemctl stop cloudswift-api'.\n"
        "Step 4: Issue the reboot command using 'sudo shutdown -r now'.\n\n"
        "4. Post-Restart Verification\n"
        "Wait 3 minutes for the instance to pass EC2 status checks. Verify health endpoints "
        "return HTTP 200 before re-registering the node with the load balancer.",
    ],
    "vpn_access_setup.pdf": [
        "CloudSwift SOP-204: Corporate VPN Access Setup\n\n"
        "1. Overview\n"
        "All CloudSwift engineers and contractors must connect through the WireGuard corporate "
        "VPN before accessing internal staging databases, Kubernetes clusters, or admin portals.\n\n"
        "2. Prerequisites\n"
        "You must have an active CloudSwift Okta account with Multi-Factor Authentication (MFA) "
        "enrolled. Administrative approval from your team lead is required for production subnet access.",
        
        "3. Installation and Configuration\n"
        "Step 1: Download the official WireGuard client for macOS, Windows, or Linux.\n"
        "Step 2: Log into the CloudSwift IT Self-Service Portal and generate a new keypair.\n"
        "Step 3: Download your assigned 'cloudswift-wg0.conf' configuration file.\n"
        "Step 4: Import the tunnel configuration into WireGuard and click Activate.\n\n"
        "4. Troubleshooting\n"
        "If DNS resolution fails for '*.internal.cloudswift.io', flush your local DNS cache "
        "and verify that UDP port 51820 is not blocked by your local firewall.",
    ],
    "incident_escalation_process.pdf": [
        "CloudSwift SOP-309: Incident Escalation Process\n\n"
        "1. Severity Definitions\n"
        "SEV-1 (Critical): Complete production outage or active security breach affecting all customers.\n"
        "SEV-2 (High): Major feature degradation or elevated error rates (>5%) with no workaround.\n"
        "SEV-3 (Medium): Minor bug or non-critical service issue affecting a small subset of users.\n\n"
        "2. Initial Triage\n"
        "The on-call engineer must acknowledge PagerDuty alerts within 5 minutes for SEV-1 and "
        "15 minutes for SEV-2 incidents.",
        
        "3. Escalation Workflow\n"
        "Step 1: Create a dedicated Slack channel named '#inc-YYYYMMDD-short-title'.\n"
        "Step 2: Assign an Incident Commander (IC) and a Communications Lead.\n"
        "Step 3: If a SEV-1 issue is not mitigated within 30 minutes, escalate immediately to the "
        "VP of Engineering and Principal Infrastructure Architect.\n\n"
        "4. Post-Incident Review\n"
        "A blameless Post-Mortem document must be completed and shared within 48 hours of resolution.",
    ],
}

for filename, pages in sops.items():
    doc = fitz.open()
    for page_text in pages:
        page = doc.new_page()
        # Insert text inside a standard margin rectangle
        rect = fitz.Rect(50, 50, 545, 792)
        page.insert_textbox(rect, page_text, fontsize=11, fontname="helv")
    doc.save(os.path.join("sample_pdfs", filename))
    doc.close()

print("Generated 3 multi-page sample PDFs in sample_pdfs/")
