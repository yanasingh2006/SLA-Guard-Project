SLA-Guard: Autonomous Vendor Breach & Capital Recovery Orchestrator
Overview

Every year, enterprises lose significant revenue because vendor SLA violations are never claimed. Manually comparing legal service contracts with operational uptime logs is slow, repetitive, and prone to human error.

SLA-Guard is an autonomous procurement auditing system built using Google's Agent Development Kit (ADK). It automatically extracts SLA obligations from vendor contracts, retrieves operational data through a custom Model Context Protocol (MCP) server, detects uptime breaches, calculates financial service credits, redacts sensitive infrastructure information, and requires supervisor approval before generating a formal claim.

Problem

Organizations frequently sign contracts guaranteeing uptime (such as 99.9% availability). When vendors violate these agreements, companies are entitled to service credits but often fail to recover them because reviewing contracts, auditing logs, and calculating penalties is tedious and expensive.

Solution

SLA-Guard automates this process through specialized AI agents.

The workflow consists of:

Contract Parser Agent
Log Auditor Agent
Claim Formulator Agent

The system reads the SLA contract, queries uptime logs through a local MCP server, calculates downtime and compensation, sanitizes confidential infrastructure details, and produces a professional dispute letter.

Architecture
Contract
      │
      ▼
Contract Parser Agent
      │
      ▼
Log Auditor Agent
      │
      ▼
MCP Server
      │
SQLite Database
      │
      ▼
Claim Formulator
      │
      ▼
Security Layer
• Redaction
• Human Approval
      │
      ▼
Final Claim
Course Concepts Demonstrated
Multi-Agent System (ADK)

The project uses Google's Agent Development Kit to coordinate three specialized agents that collaborate to complete the audit pipeline.

Model Context Protocol (MCP)

A custom MCP server securely exposes enterprise tools such as querying uptime logs and retrieving vendor information from a SQLite database.

Security Features

Two enterprise guardrails are implemented:

Automatic redaction of internal IP addresses and hostnames
Human-in-the-loop supervisor approval for claims exceeding $1,000
Session Memory

ADK's InMemorySessionService maintains execution context across the multi-agent workflow.

Deployability

Although demonstrated locally, the architecture can be deployed using Docker, Cloud Run, or Kubernetes with minimal changes.

What I Learned

This project helped me understand how AI agents can move beyond simple chat interfaces into real enterprise automation.

I learned how Google's ADK enables modular multi-agent orchestration, how MCP provides secure access to enterprise systems, and why security guardrails and human oversight are essential when AI makes financial decisions.

Future Improvements
OCR support for scanned contracts
PDF ingestion
Cloud database integrations
Email automation
Vendor dashboard
Risk scoring
RAG over historical contracts
Conclusion

SLA-Guard demonstrates how Google's ADK and MCP can automate enterprise compliance workflows while maintaining transparency, security, and human oversight. By combining multi-agent orchestration, secure tool access, session memory, and approval guardrails, the project provides a practical example of responsible AI for business automation.
