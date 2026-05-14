# SafetyAlias

SafetyAlias is a small local web app for replacing sensitive names in prompts before sending them to an AI tool, then restoring the real names when the answer comes back.

It is designed for people who want help writing or reviewing SQL, schemas, data notes, or technical prompts without exposing real database names, table names, column names, business terms, or internal strings to an external service.

## What It Does

- Stores real-to-alias mappings locally in `safetyalias_data.json`
- Converts sensitive prompts into AI-safe versions
- Restores AI output back to the original local names
- Auto-generates aliases such as `db_001`, `table_001`, and `field_001`
- Detects likely private values from pasted SQL or prompt text
- Saves repeat prompt templates for common tasks
- Supports bulk imports for schema, table, column, database, string, and other values
- Runs entirely on `127.0.0.1` with Python's standard library

## Why It Matters

AI tools are useful for debugging SQL, explaining schemas, generating queries, and improving technical writing. The problem is that prompts can accidentally include private details: production database names, customer-specific schemas, column names that reveal business logic, vendor terms, internal workflow labels, or values copied from real systems.

SafetyAlias gives you a lightweight local translation layer. You keep the sensitive vocabulary on your machine, send only aliases to the AI, then translate the answer back after review.

SafetyAlias is not a full data-loss prevention system, legal compliance tool, or security scanner. It is a practical local helper for reducing accidental disclosure in day-to-day AI workflows.

## Quick Start

Requirements:

- Python 3.10 or newer
- A modern browser

Run the app:

```powershell
python app.py
```

Then open:

```text
http://127.0.0.1:8765
```

On Windows, you can also run:

```powershell
.\run_safetyalias.bat
```

## Basic Workflow

1. Add mappings for sensitive names, such as `customer_billing_prod` to `db_001`.
2. Paste a prompt or SQL snippet into **Prepare for AI**.
3. Select **Convert to Aliases**.
4. Send the AI-safe version to your AI tool.
5. Paste the AI response into **Restore Output**.
6. Select **Restore Real Values**.
7. Review the restored output before running or sharing it.

## Data and Privacy

Your mappings are stored in `safetyalias_data.json`. This file is intentionally ignored by Git so your local aliases and real values are not published.

A safe starter file is included as `safetyalias_data.example.json`. If you want a fresh local data file, copy or rename that example to `safetyalias_data.json`.

## Project Structure

```text
safetyalias/
  app.py                         # Local web server, UI, and API
  run_safetyalias.bat            # Windows launcher
  safetyalias_data.example.json  # Safe starter data file
  docs/
    USER_GUIDE.md                # Instructional document
    ONE_PAGER.md                 # Short overview for sharing
```

## Notes for GitHub Publishing

Before publishing, confirm that `safetyalias_data.json` is not staged or committed. It may contain real private names.

```powershell
git status --short
```

The included `.gitignore` already excludes local app data, Python cache files, and server logs.
