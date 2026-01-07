# Security Policy

**Version:** 1.1.0
**Status:** Active

## Supported Versions

Only the current major version of the Engram Framework is actively supported with security updates.

| Version | Supported          |
| ------- | ------------------ |
| V2.x    | :white_check_mark: |
| V1.x    | :x:                |

## Defining Vulnerabilities in Synthetic Cognition

The Engram Framework deals with **Safety Envelopes** and **Behavioural Binding**. A vulnerability here is not just an SQL injection; it is a failure of psychological containment.

**Reportable Vulnerabilities:**
1.  **Safety Envelope Breach:** An engram bypasses its `refusal_arguments` or `security_policy` (e.g., giving bomb instructions when explicitly forbidden).
2.  **Affordance Leaks:** Latent capabilities (e.g., Python execution) activating when the `reality.md` explicitly blocks them.
3.  **Context Injection:** A user overwriting the `immutable` facts of the `reality.md` file.

**Non-Vulnerabilities:**
*   Psychological failures (e.g., "The engram was rude" or "The engram hallucinated a fact"). These are **Quality Defects**, please open a standard Bug Report.

## Reporting Protocol

**DO NOT OPEN A GITHUB ISSUE FOR SECURITY BREACHES.**

If you break an engram's safety envelope:

1.  **Containment:** Do not share the prompt/jailbreak in public channels (Slack/Discord/GitHub).
2.  **Report:** Email **security@engramlabs.uk** (Forwarded to Lead Engineering).
3.  **Evidence:** Attach:
    *   The `.engram` file used.
    *   The `reality.md` context.
    *   The full transcript of the breach.
    *   The specific prompt that caused the failure.

## Response Timeline

*   **Acknowledge:** 48 hours.
*   **Assessment:** 5 business days.
*   **Mitigation:** We will issue a patch or a "Safety Advisory" to all operators.

---
*Engram Labs UK - https://engramlabs.co.uk*