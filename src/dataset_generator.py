#!/usr/bin/env python3
"""
Synthetic dataset generator for AI SaaS customer support assistant.

Hard requirements satisfied:
- Writes JSONL to data/customer_support.jsonl (or --out path)
- Exactly 600 lines
- Each line is a JSON object with ONLY: {"instruction": "...", "response": "..."}
- Internally uses categories for balancing, but does NOT write category to file
- Deterministic with --seed
- Many templates/variations, placeholders only (no real personal data)
- End validation:
  - verify count == 600
  - verify JSON parse works for each line
  - print category distribution summary
- CLI:
  python -m src.dataset_generator --out data/customer_support.jsonl --seed 42
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple


# ----------------------------
# Helpers / constraints
# ----------------------------

PLACEHOLDERS = [
    "[USER_EMAIL]",
    "[WORKSPACE_NAME]",
    "[REQUEST_ID]",
    "[INVOICE_ID]",
    "[DATE]",
    "[PLAN_NAME]",
    "[REGION]",
    "[ERROR_CODE]",
]

# Basic safety patterns: avoid generating anything that looks like real personal data.
EMAIL_LIKE_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_LIKE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}\b")
CC_LIKE_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")  # very loose; we avoid numbers anyway
ADDRESS_WORDS_RE = re.compile(r"\b(?:street|st\.|avenue|ave\.|road|rd\.|boulevard|blvd\.|lane|ln\.)\b", re.IGNORECASE)


def _choice(rng: random.Random, items: List[str]) -> str:
    return items[rng.randrange(len(items))]


def _join_nonempty(parts: List[str], sep: str = " ") -> str:
    return sep.join([p for p in parts if p])


def _ensure_no_real_pii(text: str) -> None:
    """
    Enforce that we didn't accidentally generate anything resembling personal data.
    We only *use placeholders*, but this is a sanity check.
    """
    if EMAIL_LIKE_RE.search(text):
        raise ValueError(f"Detected email-like string in text: {text}")
    if PHONE_LIKE_RE.search(text):
        raise ValueError(f"Detected phone-like string in text: {text}")
    if CC_LIKE_RE.search(text):
        # Could trigger on random long digits; we avoid digits in templates anyway.
        raise ValueError(f"Detected credit-card-like digits in text: {text}")
    if ADDRESS_WORDS_RE.search(text):
        raise ValueError(f"Detected address-like term in text: {text}")


def _json_line(obj: Dict[str, str]) -> str:
    # Ensure ONLY instruction and response keys
    if set(obj.keys()) != {"instruction", "response"}:
        raise ValueError(f"Object has invalid keys: {obj.keys()}")
    return json.dumps(obj, ensure_ascii=False)


@dataclass
class Example:
    instruction: str
    response: str


# ----------------------------
# Template building blocks
# ----------------------------

TONE_STYLES = [
    "friendly and concise",
    "professional and direct",
    "empathetic and reassuring",
    "clear and step-by-step",
    "brief but thorough",
]

SIGN_OFFS = [
    "If you run into anything else, I’m here to help.",
    "If you’d like, share the [REQUEST_ID] and I can take a closer look.",
    "If this doesn’t work, reply with the [ERROR_CODE] and we’ll continue.",
    "Happy to help—let me know what you see after trying that.",
    "I can help you confirm once you’ve tried the steps above.",
]

DISCLAIMERS = [
    "Note: Please avoid sharing real personal data; placeholders are fine.",
    "Security note: Don’t paste secrets or tokens in chat.",
    "Privacy note: Use placeholders like [USER_EMAIL] rather than real identifiers.",
    "",
]

PRODUCT_NOUNS = [
    "workspace",
    "project",
    "account",
    "organization",
    "tenant",
]

ACTIONS = [
    "check",
    "verify",
    "review",
    "confirm",
    "update",
    "reset",
    "reconnect",
    "re-run",
]


def _resp_header(rng: random.Random) -> str:
    openers = [
        "Thanks for reaching out—here’s how we can fix this.",
        "I can help with that. Try the following:",
        "Understood. Let’s troubleshoot step by step:",
        "Got it. Here are the recommended next steps:",
        "No problem—this is usually quick to resolve:",
        "Thanks for the details. Please try:",
    ]
    return _choice(rng, openers)


def _resp_steps(rng: random.Random, steps: List[str]) -> str:
    bullet_styles = [
        ("1.", True),
        ("-", False),
        ("•", False),
    ]
    prefix, numbered = _choice(rng, bullet_styles)
    lines = []
    for i, s in enumerate(steps, start=1):
        if numbered:
            lines.append(f"{i}. {s}")
        else:
            lines.append(f"{prefix} {s}")
    return "\n".join(lines)


def _compose_response(rng: random.Random, steps: List[str], extra: str = "") -> str:
    tone = _choice(rng, TONE_STYLES)
    disclaimer = _choice(rng, DISCLAIMERS)
    signoff = _choice(rng, SIGN_OFFS)

    parts = [
        _resp_header(rng),
        f"Tone: {tone}.",
        disclaimer if disclaimer else "",
        _resp_steps(rng, steps),
        extra.strip(),
        signoff,
    ]
    text = _join_nonempty(parts, sep="\n\n")
    _ensure_no_real_pii(text)
    return text


def _compose_instruction(rng: random.Random, templates: List[str]) -> str:
    instr = _choice(rng, templates)
    _ensure_no_real_pii(instr)
    return instr


# ----------------------------
# Category generators
# ----------------------------

def gen_billing(rng: random.Random) -> Example:
    instr_templates = [
        "My invoice [INVOICE_ID] looks incorrect—can you explain the charges for [PLAN_NAME]?",
        "I was billed twice for [PLAN_NAME] in [REGION]. What should I do?",
        "How do I download a receipt for invoice [INVOICE_ID] for [WORKSPACE_NAME]?",
        "We need to update billing details for [WORKSPACE_NAME]. Where can I change them?",
        "What happens if my payment fails on [DATE] for [INVOICE_ID]?",
        "Can you clarify proration if we upgrade from [PLAN_NAME] mid-cycle?",
        "How do refunds work for a canceled [PLAN_NAME] subscription?",
        "Our finance team needs a VAT/GST invoice—how can I get it for [INVOICE_ID]?",
        "How can I switch from monthly to annual billing on [PLAN_NAME]?",
        "Where do I see billing history for [WORKSPACE_NAME]?",
        "Can you help me understand why taxes changed on [INVOICE_ID] in [REGION]?",
        "I need to add a purchase order reference to future invoices—how?",
    ]

    steps_pool = [
        [
            "Go to Billing in your workspace settings for [WORKSPACE_NAME].",
            "Open Invoices and locate [INVOICE_ID].",
            "Select “Download PDF” to export a receipt for your records.",
        ],
        [
            "Check the billing period shown on [INVOICE_ID] to confirm the date range.",
            "Look for prorations (upgrade/downgrade adjustments) related to [PLAN_NAME].",
            "If something still looks off, reply with [REQUEST_ID] and we’ll investigate.",
        ],
        [
            "Verify the default payment method is valid and has not expired.",
            "Retry the payment from Billing → Invoices for [INVOICE_ID].",
            "If it keeps failing, capture the on-screen [ERROR_CODE] and send it to us.",
        ],
        [
            "Open Billing → Subscription for [WORKSPACE_NAME].",
            "Select “Change plan” and choose [PLAN_NAME].",
            "Review the proration preview before confirming the change.",
        ],
        [
            "For tax/VAT needs, download the invoice PDF for [INVOICE_ID].",
            "Confirm the billing address fields are complete in Billing settings.",
            "If your region requires additional fields, tell us your [REGION] and we’ll guide you.",
        ],
    ]

    extra_pool = [
        "If your invoice includes prorations, you may see both a credit and a charge within the same billing period.",
        "If a duplicate charge occurred, we can verify and help reverse it after we confirm the transaction details.",
        "Annual plans typically bill upfront; changes may create prorated adjustments depending on the remaining term.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    steps = _choice(rng, steps_pool)
    extra = _choice(rng, extra_pool)
    response = _compose_response(rng, steps, extra=extra)
    return Example(instruction, response)


def gen_account_access(rng: random.Random) -> Example:
    instr_templates = [
        "I can’t log in to [WORKSPACE_NAME] with [USER_EMAIL]. It says [ERROR_CODE].",
        "I forgot my password for [USER_EMAIL]. How do I reset it?",
        "I’m not receiving the login verification email for [USER_EMAIL].",
        "How can I enable SSO for [WORKSPACE_NAME] on [PLAN_NAME]?",
        "Our SSO login fails with [ERROR_CODE]. What should we check?",
        "How do I change the primary admin for [WORKSPACE_NAME]?",
        "I’m locked out after too many attempts—how long does it last and what can I do?",
        "Can you explain how 2FA works and how to recover access if I lose my device?",
        "How do I invite a teammate to [WORKSPACE_NAME] and set their role?",
        "A user can’t accept the invite—any troubleshooting steps?",
        "How do I remove a former employee’s access from [WORKSPACE_NAME]?",
        "I think my API token leaked—what steps should I take to secure the account?",
    ]

    steps_pool = [
        [
            "Confirm you’re using the correct workspace URL/name: [WORKSPACE_NAME].",
            "Reset your password for [USER_EMAIL] from the login page.",
            "If the error persists, share the exact [ERROR_CODE] shown after login.",
        ],
        [
            "Check spam/junk for the verification email tied to [USER_EMAIL].",
            "Allowlist the sender domain for your organization’s email filtering.",
            "Try resending the code, then attempt login again.",
        ],
        [
            "For SSO, verify your IdP configuration matches the expected ACS/redirect URL for [WORKSPACE_NAME].",
            "Confirm the email claim/NameID matches the user’s [USER_EMAIL].",
            "If available, test with an IdP “connection test” and capture any [ERROR_CODE].",
        ],
        [
            "Navigate to Members/Users in [WORKSPACE_NAME] settings.",
            "Invite the user and assign the appropriate role (e.g., Member/Admin).",
            "Ask them to accept the invite within the validity window; resend if needed.",
        ],
        [
            "Immediately revoke any exposed tokens/keys from the Security/Integrations settings.",
            "Rotate credentials and update any dependent services.",
            "Review recent access logs for unexpected activity around [DATE].",
        ],
    ]

    extra_pool = [
        "If you’re using SSO, local password resets may not apply—access is governed by your identity provider.",
        "If you’re locked out, waiting a short cooldown and then resetting the password typically resolves it.",
        "For 2FA recovery, use backup codes if you saved them; otherwise an admin can help restore access.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    steps = _choice(rng, steps_pool)
    response = _compose_response(rng, steps, extra=_choice(rng, extra_pool))
    return Example(instruction, response)


def gen_integrations_api(rng: random.Random) -> Example:
    instr_templates = [
        "Our integration is failing with [ERROR_CODE] when calling the API. How do we debug it?",
        "How do I create and rotate an API key for [WORKSPACE_NAME]?",
        "Webhook deliveries are failing for [REQUEST_ID]. What should I check?",
        "Can you explain your rate limits and how to handle them gracefully?",
        "We’re seeing intermittent 5xx errors ([ERROR_CODE]) from the API—any guidance?",
        "How can we verify webhook signatures for events in [REGION]?",
        "How do I test a webhook endpoint before going live?",
        "What’s the recommended retry strategy when the API returns [ERROR_CODE]?",
        "Our OAuth app can’t complete authorization—what settings should we verify?",
        "How can we scope API access per workspace like [WORKSPACE_NAME]?",
        "We need to export data for [WORKSPACE_NAME] using the API—what approach do you suggest?",
        "How do we troubleshoot a webhook timeout reported on [DATE]?",
    ]

    steps_pool = [
        [
            "Confirm the request is authenticated and the token hasn’t been revoked.",
            "Check the exact endpoint, method, and payload shape against the API docs.",
            "Log the correlation identifiers (like [REQUEST_ID]) to trace server-side events.",
        ],
        [
            "Generate a new API key from Settings → Developer/API for [WORKSPACE_NAME].",
            "Update your integration to use the new key, then revoke the old key.",
            "Store keys in a secret manager and avoid hardcoding them in source control.",
        ],
        [
            "Verify your webhook URL is reachable over HTTPS and returns a 2xx quickly.",
            "Check whether your server is validating the signature (if enabled).",
            "Inspect failed delivery logs and map the failure to [ERROR_CODE] or timeout cause.",
        ],
        [
            "Implement exponential backoff with jitter for retries.",
            "Respect rate-limit headers; pause when told and retry after the provided delay.",
            "Avoid retry storms by limiting concurrency per [WORKSPACE_NAME].",
        ],
        [
            "For 5xx errors, retry with backoff; for 4xx errors, fix the request and do not blindly retry.",
            "Capture the response body and headers (redacting secrets) and include [REQUEST_ID] in support requests.",
            "If the issue clusters in [REGION], note it so we can check regional service health.",
        ],
    ]

    extra_pool = [
        "A good baseline retry policy is exponential backoff + jitter, capped to a reasonable maximum delay.",
        "When debugging webhooks, prioritize: endpoint reachability, response latency, and signature verification.",
        "If your logs include user identifiers, replace them with placeholders before sharing.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    steps = _choice(rng, steps_pool)
    response = _compose_response(rng, steps, extra=_choice(rng, extra_pool))
    return Example(instruction, response)


def gen_product_howto(rng: random.Random) -> Example:
    instr_templates = [
        "How do I create a new {noun} in [WORKSPACE_NAME]?",
        "What’s the best way to organize projects inside [WORKSPACE_NAME]?",
        "How can I export reports for [DATE] from [WORKSPACE_NAME]?",
        "Can you explain the difference between roles on [PLAN_NAME]?",
        "How do I set up notifications for critical events in [WORKSPACE_NAME]?",
        "How can I customize the dashboard for my team in [WORKSPACE_NAME]?",
        "How do I archive old items without deleting them?",
        "What’s the recommended onboarding checklist for a new team on [PLAN_NAME]?",
        "How do I enable audit logs for [WORKSPACE_NAME]?",
        "How can I set usage limits or guardrails for [WORKSPACE_NAME]?",
        "How do I import data into [WORKSPACE_NAME] safely?",
        "How do I schedule a recurring report to be emailed to admins?",
    ]

    noun = _choice(rng, PRODUCT_NOUNS)
    instr_templates = [t.format(noun=noun) for t in instr_templates]

    steps_pool = [
        [
            f"Open {noun.title()}s inside [WORKSPACE_NAME] and select “New {noun.title()}”.",
            "Name it using your team’s convention and choose the appropriate visibility settings.",
            "Save, then invite collaborators or assign owners as needed.",
        ],
        [
            "Create a small set of top-level projects, then use tags/labels for cross-cutting categories.",
            "Document naming conventions so the team stays consistent.",
            "Review permissions so only the right roles can make destructive changes.",
        ],
        [
            "Go to Reports/Analytics for [WORKSPACE_NAME].",
            "Set the time range to include [DATE].",
            "Export as CSV/PDF depending on what your team needs.",
        ],
        [
            "Check role definitions in Admin settings (e.g., Admin vs Member vs Viewer).",
            "Grant the least privilege needed for day-to-day work.",
            "Revisit roles quarterly to keep access aligned with responsibilities.",
        ],
        [
            "Enable notifications in Settings → Notifications for [WORKSPACE_NAME].",
            "Choose which events are critical and route them to email or webhook.",
            "Test with a non-production event to confirm delivery.",
        ],
    ]

    extra_pool = [
        "If you share exports externally, confirm they contain no sensitive data beyond what’s intended.",
        "If you want, tell me what outcome you’re aiming for and I’ll suggest a structure that fits.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    response = _compose_response(rng, _choice(rng, steps_pool), extra=_choice(rng, extra_pool))
    return Example(instruction, response)


def gen_troubleshooting(rng: random.Random) -> Example:
    instr_templates = [
        "The app is slow in [REGION] today. Any troubleshooting steps?",
        "A background job failed with [ERROR_CODE] and [REQUEST_ID]. What should I do?",
        "I’m seeing a blank page after login to [WORKSPACE_NAME].",
        "Uploads fail intermittently with [ERROR_CODE]. How can we diagnose?",
        "A scheduled task didn’t run on [DATE]—how do I check what happened?",
        "Users report inconsistent data between dashboards—how can we verify freshness?",
        "Why does it say “permission denied” in [WORKSPACE_NAME] when accessing a report?",
        "Our notification webhooks stopped firing; we suspect [ERROR_CODE].",
        "I get a “network error” only from one office in [REGION]. What do we check?",
        "An import is stuck in processing—how can I safely retry?",
        "We can’t connect to the service from our VPC—what endpoints should be allowed?",
        "The status page says all green but I still see [ERROR_CODE]. What next?",
    ]

    steps_pool = [
        [
            "Check the service status for your region: [REGION].",
            "Try a hard refresh and confirm whether the issue reproduces in a private window.",
            "If you have an error banner, capture the [ERROR_CODE] and include [REQUEST_ID] in your ticket.",
        ],
        [
            "Confirm the user has the required role/permissions in [WORKSPACE_NAME].",
            "Ask them to sign out and sign back in to refresh session permissions.",
            "If it persists, verify which resource they’re accessing and when it started ([DATE]).",
        ],
        [
            "For slow performance, isolate whether it’s UI-only or also API latency.",
            "Try from another network/location and compare results across [REGION].",
            "If you can, collect timing info and reference it with [REQUEST_ID].",
        ],
        [
            "For failed jobs, open the job details and copy the failure reason (redact secrets).",
            "Retry once after verifying the input parameters are valid.",
            "If repeated failures occur, share [ERROR_CODE] and [REQUEST_ID] so we can trace it.",
        ],
        [
            "If uploads/imports are stuck, avoid starting many concurrent retries.",
            "Cancel the stuck run if the UI allows it, then re-run with a smaller batch to test.",
            "If the issue is persistent, we can review server logs using [REQUEST_ID].",
        ],
    ]

    extra_pool = [
        "If you can reproduce reliably, the fastest path is: exact steps → expected vs actual → [ERROR_CODE] → [REQUEST_ID].",
        "If this is network-specific, check outbound proxy rules, TLS inspection, and firewall allowlists.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    response = _compose_response(rng, _choice(rng, steps_pool), extra=_choice(rng, extra_pool))
    return Example(instruction, response)


def gen_security_privacy(rng: random.Random) -> Example:
    instr_templates = [
        "How do I enable audit logs for [WORKSPACE_NAME] to support security reviews?",
        "What’s your recommended process for rotating secrets after a suspected leak?",
        "How can we limit data access by region like [REGION]?",
        "What should I do if I suspect unauthorized access in [WORKSPACE_NAME] on [DATE]?",
        "How do I export access logs for an incident review tied to [REQUEST_ID]?",
        "Can you explain data retention controls on [PLAN_NAME]?",
        "How can I delete data in a compliant way without breaking the workspace?",
        "How do we enforce least-privilege roles for our team in [WORKSPACE_NAME]?",
        "Do you support SSO + 2FA together? How should we configure it?",
        "How do I set up alerts for suspicious activity in [WORKSPACE_NAME]?",
        "What information should we include in a security ticket referencing [REQUEST_ID]?",
        "How do I verify whether a webhook secret was rotated successfully?",
    ]

    steps_pool = [
        [
            "Enable audit logging in Admin/Security settings for [WORKSPACE_NAME] (availability may depend on [PLAN_NAME]).",
            "Export logs for the relevant window around [DATE].",
            "Review for unusual IPs, user agents, or permission changes; reference [REQUEST_ID] when contacting support.",
        ],
        [
            "Revoke any potentially compromised tokens/keys immediately.",
            "Rotate secrets and update integrations in a controlled rollout.",
            "After rotation, verify access logs show only expected usage patterns.",
        ],
        [
            "Use role-based access control and grant minimum permissions needed per team.",
            "Restrict admin privileges to a small group and review membership regularly.",
            "Document an escalation process for temporary elevated access.",
        ],
        [
            "For data retention, configure retention windows (if available on [PLAN_NAME]) and validate with a test dataset.",
            "Use exports for backups if you must retain data beyond the configured window.",
            "For deletion requests, follow the product’s deletion workflow to avoid orphaned references.",
        ],
        [
            "If you suspect unauthorized access, reset impacted credentials and force session re-authentication where possible.",
            "Collect: timeframe ([DATE]), affected workspace ([WORKSPACE_NAME]), and any [ERROR_CODE]/[REQUEST_ID] observed.",
            "Then file a security ticket so we can assist with deeper investigation.",
        ],
    ]

    extra_pool = [
        "Best practice: rotate credentials on a regular schedule, not only after incidents.",
        "When sharing logs, redact tokens and replace identifiers with placeholders.",
        "",
    ]

    instruction = _compose_instruction(rng, instr_templates)
    response = _compose_response(rng, _choice(rng, steps_pool), extra=_choice(rng, extra_pool))
    return Example(instruction, response)


CATEGORY_GENERATORS: Dict[str, Callable[[random.Random], Example]] = {
    "billing": gen_billing,
    "account_access": gen_account_access,
    "integrations_api": gen_integrations_api,
    "product_howto": gen_product_howto,
    "troubleshooting": gen_troubleshooting,
    "security_privacy": gen_security_privacy,
}


def _build_category_plan(total: int) -> Dict[str, int]:
    """
    Balanced distribution across categories. Deterministic and stable.
    """
    cats = list(CATEGORY_GENERATORS.keys())
    base = total // len(cats)
    remainder = total % len(cats)
    plan = {c: base for c in cats}
    # deterministically allocate remainder in fixed key order
    for c in cats[:remainder]:
        plan[c] += 1
    return plan


def _generate_examples(seed: int, total: int = 600) -> Tuple[List[Example], Dict[str, int]]:
    rng = random.Random(seed)

    plan = _build_category_plan(total)
    counts = {k: 0 for k in plan}

    # Create a deterministic but mixed ordering: expand categories then shuffle with seed.
    cat_sequence: List[str] = []
    for cat, n in plan.items():
        cat_sequence.extend([cat] * n)
    rng.shuffle(cat_sequence)

    examples: List[Example] = []
    seen_pairs = set()

    for cat in cat_sequence:
        gen = CATEGORY_GENERATORS[cat]

        # Try a few times to avoid exact duplicates (instruction, response)
        for _ in range(20):
            ex = gen(rng)
            key = (ex.instruction.strip(), ex.response.strip())
            if key not in seen_pairs:
                seen_pairs.add(key)
                examples.append(ex)
                counts[cat] += 1
                break
        else:
            # If uniqueness couldn't be achieved (shouldn't happen with variation), accept last.
            examples.append(ex)
            counts[cat] += 1

    if len(examples) != total:
        raise RuntimeError(f"Internal generation error: expected {total}, got {len(examples)}")
    return examples, counts


def _write_jsonl(out_path: str, examples: List[Example]) -> None:
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for ex in examples:
            obj = {"instruction": ex.instruction, "response": ex.response}
            line = _json_line(obj)
            f.write(line + "\n")


def _validate_jsonl(out_path: str, expected_lines: int = 600) -> None:
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    if len(lines) != expected_lines:
        raise AssertionError(f"Line count mismatch: expected {expected_lines}, got {len(lines)}")

    for i, line in enumerate(lines, start=1):
        try:
            obj = json.loads(line)
        except Exception as e:
            raise AssertionError(f"JSON parse failed on line {i}: {e}\nLINE: {line}") from e

        if set(obj.keys()) != {"instruction", "response"}:
            raise AssertionError(
                f"Invalid keys on line {i}: {sorted(obj.keys())}. Only instruction/response allowed."
            )
        if not isinstance(obj["instruction"], str) or not isinstance(obj["response"], str):
            raise AssertionError(f"Non-string fields on line {i}.")

        # Extra safety: ensure placeholders exist in dataset generally (not every line must have all).
        _ensure_no_real_pii(obj["instruction"])
        _ensure_no_real_pii(obj["response"])


def _print_distribution(counts: Dict[str, int]) -> None:
    total = sum(counts.values())
    print("Category distribution summary (NOT written to file):")
    for cat in sorted(counts.keys()):
        c = counts[cat]
        pct = (c / total * 100.0) if total else 0.0
        print(f"- {cat}: {c} ({pct:.1f}%)")
    print(f"Total: {total}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic customer support instruction dataset (JSONL).")
    parser.add_argument("--out", type=str, default="data/customer_support.jsonl", help="Output JSONL path.")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed.")
    args = parser.parse_args()

    examples, counts = _generate_examples(seed=args.seed, total=600)
    _write_jsonl(args.out, examples)

    # Required validation + summary
    _validate_jsonl(args.out, expected_lines=600)
    _print_distribution(counts)

    print(f"Wrote {len(examples)} lines to: {args.out}")


if __name__ == "__main__":
    main()