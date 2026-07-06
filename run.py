import os
import re
import sys
import json
from dotenv import load_dotenv

# Load local environment variables
load_dotenv()

# Ensure current folder is in Python path for import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent import execute_agent, contract_parser, log_auditor, claim_formulator

def print_banner(title):
    print("=" * 60)
    print(f" {title} ".center(60, "#"))
    print("=" * 60)

def redact_sensitive_info(text):
    # Redact private IP addresses (e.g. 10.x.x.x)
    ip_pattern = r"\b(?:10|172\.(?:1[6-9]|2[0-9]|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b"
    redacted_text = re.sub(ip_pattern, "[REDACTED_INTERNAL_IP]", text)
    
    # Redact internal hostnames ending with .internal.corp
    hostname_pattern = r"\b[a-zA-Z0-9.-]+\.internal\.corp\b"
    redacted_text = re.sub(hostname_pattern, "[REDACTED_INTERNAL_HOST]", redacted_text)
    
    return redacted_text

def run_sla_audit_pipeline():
    # Verify mock DB exists
    if not os.path.exists("performance.db"):
        print("[!] performance.db not found. Running db_setup.py first...")
        from db_setup import setup_database
        setup_database()

    print_banner("1. READ SLA CONTRACT & EXTRACT CLAUSES")
    contract_file = "sample_contract.md"
    if not os.path.exists(contract_file):
        print(f"[!] Error: {contract_file} does not exist.")
        sys.exit(1)
        
    with open(contract_file, "r") as f:
        contract_text = f.read()

    print("[*] Sending contract text to ContractParserAgent...")
    parser_output = execute_agent(contract_parser, contract_text)
    print(f"\n[+] Raw Parser Output:\n{parser_output}\n")
    
    # Parse extracted parameters
    try:
        sla_params = json.loads(parser_output)
        print("[+] Successfully parsed contract JSON:")
        for k, v in sla_params.items():
            print(f"    - {k}: {v}")
    except Exception as e:
        print(f"[!] Failed to parse JSON from ContractParserAgent: {e}")
        # Fallback to manual defaults if parser output was conversational
        print("[!] Utilizing fallback parameters based on contract definition...")
        sla_params = {
            "vendor_name": "CloudVibe Core",
            "service_name": "cloudvibe_api_gateway",
            "uptime_target": 99.9,
            "penalty_rate_per_hour": 500.0,
            "monthly_cap": 20000.0
        }

    print_banner("2. AUDIT SERVICE PERFORMANCE LOGS (MCP DATABASE)")
    audit_month = "2026-06"
    print(f"[*] Dispatching LogAuditorAgent for service '{sla_params['service_name']}' in month {audit_month}...")
    
    auditor_prompt = f"Audit service: {sla_params['service_name']} for month: {audit_month}. Use your MCP tools to get availability data and vendor info."
    auditor_output = execute_agent(log_auditor, auditor_prompt)
    print(f"\n[+] Raw Auditor Output Summary:\n{auditor_output}\n")

    print_banner("3. CALCULATE CLAIM PENALTY & DRAFT LETTER")
    formulator_prompt = (
        f"Contract Parameters: {json.dumps(sla_params)}\n\n"
        f"Log Audit Summary: {auditor_output}"
    )
    print("[*] Sending details to ClaimFormulatorAgent...")
    draft_letter = execute_agent(claim_formulator, formulator_prompt)
    print(f"\n[+] Draft Claim Dispute Letter:\n{draft_letter}\n")

    print_banner("4. RUN SECURITY GUARDRAIL checks")
    
    # Check 1: Sensitive Information Leak Redaction
    print("[*] Scanning draft letter for internal hostnames and IP leaks...")
    redacted_letter = redact_sensitive_info(draft_letter)
    if redacted_letter != draft_letter:
        print("[WARNING] Redaction Guardrail triggered! Internal IPs/hostnames detected and redacted.")
    else:
        print("[+] Redaction checks passed. No internal leaks detected.")

    # Check 2: HITL Financial Payout Gate
    # Attempt to extract claim amount from draft letter
    # Looks for dollar values like $2,250 or $1890
    price_matches = re.findall(r"\$\s*([0-9,]+(?:\.\d{2})?)", redacted_letter)
    claim_amount = 0.0
    if price_matches:
        # Extract the highest parsed value to ensure we catch the total claim amount
        for match in price_matches:
            val = float(match.replace(",", ""))
            if val > claim_amount:
                claim_amount = val

    print(f"[*] Detected maximum credit claim: ${claim_amount:,.2f}")
    
    if claim_amount > 1000.0:
        print(f"\n[!] SECURITY EXCEPTION: Claim amount of ${claim_amount:,.2f} exceeds the $1,000.00 supervisor approval limit!")
        print("[!] Human-In-The-Loop confirmation required.")
        
        # Interactive Prompt
        override_code = input(">>> Enter Supervisor Approval Passcode to authorize dispatch: ").strip()
        if override_code == "SUPERVISOR_APPROVE_88":
            print("[+] Passcode verified. Claim authorized for dispatch.")
        else:
            print("\n[!] GUARDRAIL BLOCKED: Invalid override passcode. Transaction canceled. Outbound dispatch aborted.")
            sys.exit(1)
    else:
        print("[+] Claim is below the $1,000 threshold. Proceeding with automatic approval.")

    # Write final package
    output_file = "final_claim_dispute.md"
    with open(output_file, "w") as f:
        f.write(redacted_letter)
        
    print_banner("5. RECONCILIATION AUDIT COMPLETED")
    print(f"[+] Finalized claim letter saved successfully to: {os.path.abspath(output_file)}")
    print("\nAuthorized Claim Package Preview:")
    print("-" * 60)
    print(redacted_letter)
    print("-" * 60)

if __name__ == "__main__":
    run_sla_audit_pipeline()
