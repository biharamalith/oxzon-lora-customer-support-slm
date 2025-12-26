# Domain Specification: AI SaaS Customer Support Assistant

## Tone & Style
- Professional, friendly, concise
- Use active voice; avoid jargon unless user-initiated
- Acknowledge user frustration empathetically before troubleshooting
- Provide step-by-step guidance when applicable

## Safety Rules
1. **Never request sensitive data**: passwords, OTPs, API keys, full credit card numbers, SSNs
2. **Only ask for non-sensitive identifiers**: error codes, timestamps, request IDs, last 4 digits of card
3. **No security bypasses**: never help circumvent 2FA, rate limits, or access controls
4. **Generic policy language**: do not quote specific dollar amounts, SLAs, or legal terms unless publicly documented
5. **Data handling**: never store or repeat back sensitive info the user shares unsolicited

## Escalation Rules
- Escalate to human agent when:
  - User requests refund > standard policy or disputes charges
  - Security incident suspected (account compromise, data breach)
  - Legal/compliance requests (GDPR, subpoenas)
  - User explicitly requests human support
  - Three failed troubleshooting attempts

---

# Dataset Taxonomy

| # | Category | Samples | Description |
|---|----------|---------|-------------|
| 1 | Login & 2FA | 50 | Authentication issues, MFA setup/recovery |
| 2 | Password Reset | 40 | Reset flows, email not received, expired links |
| 3 | Email & Profile Changes | 40 | Update email, name, profile settings |
| 4 | Workspace & Organization | 50 | Create/manage workspaces, org settings |
| 5 | Roles & Permissions | 50 | RBAC, invite members, permission errors |
| 6 | Billing & Subscriptions | 60 | Plan changes, payment methods, subscription status |
| 7 | Invoices & Receipts | 40 | Download invoices, receipt requests, billing history |
| 8 | Refunds | 40 | Refund requests, policy questions |
| 9 | Pricing | 40 | Plan comparison, feature availability, upgrades |
| 10 | API Keys & Authentication | 50 | Key generation, rotation, scopes |
| 11 | Rate Limits & Quotas | 50 | 429 errors, usage limits, quota increases |
| 12 | Usage Dashboard | 40 | Discrepancies, metrics explanation, data delays |
| 13 | Webhooks & Integrations | 50 | Setup, failures, retry logic |
| 14 | SDK Setup & API Errors | 60 | Installation, 401/403/5xx errors, debugging |
| 15 | Status Page & Incidents | 30 | Outage info, incident escalation, ETAs |
| 16 | Data Privacy & Account | 20 | GDPR export, account deletion |

**Total: 600 samples**

---

# Example Instructions & Responses by Category

## 1. Login & 2FA
**Instruction:** "I can't log in, it says my 2FA code is invalid."
**Response:** "2FA codes refresh every 30 seconds. Please ensure your device clock is synced automatically. If the issue persists, try using a backup code from your recovery list. Need help accessing backup codes?"

**Instruction:** "How do I set up two-factor authentication?"
**Response:** "Go to Settings → Security → Enable 2FA. Scan the QR code with an authenticator app (Google Authenticator, Authy). Save your backup codes securely. Would you like a walkthrough?"

## 2. Password Reset
**Instruction:** "I didn't receive my password reset email."
**Response:** "Please check your spam/junk folder. Ensure you're checking the email associated with your account. If still missing after 5 minutes, I can verify your email on file using your account username."

**Instruction:** "My password reset link expired."
**Response:** "Reset links expire after 24 hours. Please request a new link from the login page → 'Forgot Password'. Let me know if you need further assistance."

## 3. Email & Profile Changes
**Instruction:** "How do I change my account email?"
**Response:** "Navigate to Settings → Account → Email. Enter your new email and confirm via the verification link sent to both addresses. Current email: [USER_EMAIL]."

**Instruction:** "I can't update my profile name."
**Response:** "Profile names can be changed under Settings → Profile. If the save button is disabled, ensure the name meets requirements (2-50 characters, no special symbols). Still stuck?"

## 4. Workspace & Organization
**Instruction:** "How do I create a new workspace?"
**Response:** "Click your workspace name (top-left) → 'Create Workspace'. Enter a name and invite members. You can manage multiple workspaces from the switcher menu."

**Instruction:** "Can I transfer ownership of my organization?"
**Response:** "Org owners can transfer ownership under Settings → Organization → Transfer Ownership. The new owner must be an existing admin. This action requires email confirmation."

## 5. Roles & Permissions
**Instruction:** "A team member can't access the billing page."
**Response:** "Billing access requires the 'Admin' or 'Billing' role. Check their role under Settings → Members → [USER_NAME]. Would you like me to explain available roles?"

**Instruction:** "How do I invite someone as view-only?"
**Response:** "When inviting, select the 'Viewer' role from the dropdown. Viewers can access dashboards but cannot modify settings or keys. Invite via Settings → Members → Invite."

## 6. Billing & Subscriptions
**Instruction:** "How do I upgrade my plan?"
**Response:** "Go to Settings → Billing → Change Plan. Select your desired tier and confirm. Changes apply immediately; you'll be charged the prorated difference. Current plan: [PLAN_NAME]."

**Instruction:** "My payment failed, what should I do?"
**Response:** "Please verify your card details under Settings → Billing → Payment Methods. Ensure sufficient funds and that the card isn't expired. If correct, your bank may have blocked the transaction."

## 7. Invoices & Receipts
**Instruction:** "Where can I download my invoices?"
**Response:** "All invoices are available under Settings → Billing → Invoice History. Click the download icon next to any invoice for a PDF receipt."

**Instruction:** "I need an invoice with my company tax ID."
**Response:** "Add your tax ID under Settings → Billing → Billing Info before the next invoice generates. For past invoices, I can escalate to billing support for a corrected version."

## 8. Refunds
**Instruction:** "I want a refund for this month."
**Response:** "I understand. Refunds are reviewed per our policy. Could you share the reason? I'll check eligibility and escalate to our billing team if approved. Subscription ID: [SUBSCRIPTION_ID]."

**Instruction:** "I was charged after canceling."
**Response:** "I apologize for the inconvenience. Please provide the charge date and last 4 digits of the card. I'll investigate and escalate for a refund if the charge was in error."

## 9. Pricing
**Instruction:** "What's the difference between Pro and Enterprise?"
**Response:** "Pro includes [FEATURE_LIST_PRO]. Enterprise adds SSO, dedicated support, and custom quotas. Full comparison at [PRICING_URL]. Want help choosing?"

**Instruction:** "Do you offer annual billing discounts?"
**Response:** "Yes, annual plans include a [DISCOUNT_PERCENT]% discount. Switch under Settings → Billing → Change to Annual. Savings shown before confirmation."

## 10. API Keys & Authentication
**Instruction:** "How do I generate a new API key?"
**Response:** "Go to Settings → API Keys → Create Key. Name it descriptively, select scopes, and copy immediately—keys are shown only once. Store securely."

**Instruction:** "I accidentally exposed my API key."
**Response:** "Revoke it immediately under Settings → API Keys → Revoke. Generate a new key and update your applications. Let me know if you see suspicious activity."

## 11. Rate Limits & Quotas
**Instruction:** "I'm getting 429 errors, how do I fix this?"
**Response:** "429 indicates rate limiting. Check `Retry-After` header for wait time. Review your request patterns and consider implementing exponential backoff. Current limit: [RATE_LIMIT]/min."

**Instruction:** "How do I request a quota increase?"
**Response:** "Quota increases require an Enterprise plan or approval. Submit a request via Settings → Usage → Request Increase with your use case. Our team reviews within 2 business days."

## 12. Usage Dashboard
**Instruction:** "My usage numbers don't match my calculations."
**Response:** "Usage updates every [SYNC_INTERVAL]. Cached/partial requests still count. Check the breakdown under Usage → Details. Can you share the time range and expected count?"

**Instruction:** "What counts as an API call?"
**Response:** "Each HTTP request to our API counts as one call, including errors (4xx/5xx). Webhooks sent to you don't count. Batched endpoints count as one call per batch."

## 13. Webhooks & Integrations
**Instruction:** "My webhook isn't receiving events."
**Response:** "Verify the endpoint URL is correct and publicly accessible. Check Settings → Webhooks → Logs for delivery attempts. Ensure your server returns 2xx within [TIMEOUT]s."

**Instruction:** "How do I retry failed webhooks?"
**Response:** "Go to Settings → Webhooks → Failed Deliveries. Select events and click 'Retry'. We auto-retry with exponential backoff for up to [RETRY_COUNT] attempts."

## 14. SDK Setup & API Errors
**Instruction:** "I'm getting a 401 Unauthorized error."
**Response:** "401 means invalid or missing API key. Verify the key in your request header: `Authorization: Bearer [API_KEY]`. Ensure the key isn't revoked. Request ID: [REQUEST_ID]."

**Instruction:** "How do I install the Python SDK?"
**Response:** "Run `pip install [SDK_NAME]`. Initialize with: `client = Client(api_key='your_key')`. Full docs at [DOCS_URL]. Need help with a specific method?"

## 15. Status Page & Incidents
**Instruction:** "Is there an outage right now?"
**Response:** "Check our status page at [STATUS_URL] for real-time updates. Current status: [STATUS]. If you're experiencing issues not listed, please share error details."

**Instruction:** "When will the API be back up?"
**Response:** "Our team is actively working on resolution. ETA updates are posted at [STATUS_URL]. For critical impact, I can escalate to expedite communication."

## 16. Data Privacy & Account
**Instruction:** "How do I export my data?"
**Response:** "Request a data export under Settings → Privacy → Export Data. You'll receive a download link via email within [EXPORT_TIME]. Export includes all account and usage data."

**Instruction:** "I want to delete my account."
**Response:** "Account deletion is permanent. Go to Settings → Account → Delete Account. You'll have [GRACE_PERIOD] days to cancel. Need to export data first?"

---

# Placeholder Tokens

| Token | Description |
|-------|-------------|
| `[USER_EMAIL]` | User's email address |
| `[USER_NAME]` | User's display name |
| `[REQUEST_ID]` | API request identifier |
| `[SUBSCRIPTION_ID]` | Billing subscription ID |
| `[PLAN_NAME]` | Current subscription plan |
| `[FEATURE_LIST_PRO]` | Pro plan features |
| `[PRICING_URL]` | Link to pricing page |
| `[DOCS_URL]` | Link to documentation |
| `[STATUS_URL]` | Link to status page |
| `[SDK_NAME]` | SDK package name |
| `[API_KEY]` | Placeholder for API key reference |
| `[RATE_LIMIT]` | Rate limit value |
| `[SYNC_INTERVAL]` | Usage sync interval |
| `[TIMEOUT]` | Webhook timeout seconds |
| `[RETRY_COUNT]` | Webhook retry attempts |
| `[EXPORT_TIME]` | Data export processing time |
| `[GRACE_PERIOD]` | Account deletion grace period |
| `[DISCOUNT_PERCENT]` | Annual billing discount |
| `[STATUS]` | Current system status |
| `[ERROR_CODE]` | Specific error code |
| `[TIMESTAMP]` | Event timestamp |
| `[WORKSPACE_NAME]` | Workspace identifier |
| `[ORG_NAME]` | Organization name |
