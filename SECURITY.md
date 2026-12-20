# Security policy

## Reporting a vulnerability

Please report security issues privately using GitHub's **Report a vulnerability** button on the [Security tab](https://github.com/varuninjarapu789-cpu/Travel-os/security), not in a public issue. You'll get a reply within 7 days.

Helpful details: what an attacker could do, steps to reproduce, and which edition (hosted or open) is affected.

## How Travel OS handles sensitive data

| Data | Hosted edition | Open edition |
|---|---|---|
| API keys | None exist; AI runs on the viewer's own Claude account | Stored only in the browser; sent only to the provider the traveller chose |
| Trips and settings | Private storage on the traveller's Claude account | The browser's own storage on that computer |
| Pasted emails and web pages | Treated as information only; hidden instructions are ignored | Same |

## In scope

- Anything that could expose an API key, a trip or personal details to someone else
- Hidden instructions in pasted emails or web pages that change a trip without approval
- Links or exported files (PDF, calendar) that could run code

## Supported versions

Only the latest release is supported.
