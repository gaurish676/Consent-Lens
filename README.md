# Consent Lens — Offline Hidden Impact Analyzer

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Ollama-Offline%20Inference-orange.svg)](https://ollama.com/)
[![Local Model](https://img.shields.io/badge/Local%20Model-Phi--2-blueviolet.svg)](https://ollama.com/library/phi)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An offline, privacy-first consent form and privacy policy analyzer. This CLI tool uses a local large language model (LLM) to parse long privacy terms, consent disclosures, or user agreements and extracts hidden permissions, data/control concessions, and risk ratings into a structured report.

![Consent Lens Banner](assets/banners/repo_banner.jpg)

---

## Table of Contents
- [Overview](#overview)
- [Motivation & Problem Statement](#motivation--problem-statement)
- [Key Features](#key-features)
- [Architecture & Sequence Flow](#architecture--sequence-flow)
- [Workflow Pipeline](#workflow-pipeline)
- [Installation & Local Setup](#installation--local-setup)
- [Usage Guide](#usage-guide)
- [Sample Output Report](#sample-output-report)
- [License](#license)

---

## Overview
**Consent Lens** is designed to give users a clear look into terms of service and consent agreements before clicking "Agree." By utilizing a local LLM running on your own machine, you can analyze private or sensitive text documents without sending your data to any cloud service. The tool parses agreement texts and formats outputs directly into structured categories.

## Motivation & Problem Statement
Most software applications present users with lengthy, complex legal agreements. These documents are deliberately designed to be difficult to read, leading to "consent fatigue" where users agree to terms without realizing the hidden permissions they are granting (e.g., location tracking, contact syncing, third-party data sharing). 

Cloud-based AI tools can summarize these, but uploading personal agreements or confidential policies to cloud services violates the very privacy users are trying to protect. **Consent Lens** resolves this by operating **100% offline**, performing local inference to audit policy files on device.

---

## Key Features
* **Zero Cloud Reliance**: Runs completely offline using [Ollama](https://ollama.com/) to process data locally.
* **Intelligent JSON Extraction**: Leverages the lightweight and fast **Phi** model to perform targeted extraction without text summaries or rewrites.
* **Risk Categorization**: Automatically classifies risk levels (Low, Medium, High) and assesses whether you can safely refuse the consent terms.
* **CLI Report Renderer**: Features a clean, formatted terminal viewer with spinners and bulleted summaries for quick review.

---

## Architecture & Sequence Flow

```mermaid
sequenceDiagram
    actor User as Developer/User
    participant CLI as consent_lens.py
    participant OLL as Ollama Service
    participant LLM as Phi Model (Local)
    
    User->>CLI: python3 consent_lens.py policy.txt
    CLI->>CLI: Read & Validate policy.txt
    CLI->>CLI: Format strict JSON extraction prompt
    CLI->>OLL: Subprocess Call: ollama run phi "Prompt..."
    note over CLI,OLL: Spinner displays during local inference
    OLL->>LLM: Load model & perform local inference
    LLM->>OLL: Output text with JSON blocks
    OLL->>CLI: Return raw stdout string
    CLI->>CLI: Parse stdout & extract valid JSON
    CLI->>User: Display structured CLI Report
```

---

## Workflow Pipeline

```mermaid
flowchart TD
    A[Start CLI Run] --> B{Text File Provided?}
    B -- No --> C[Print Usage & Exit]
    B -- Yes --> D[Read file contents & check empty]
    D --> E[Inject text into strict JSON output prompt]
    E --> F[Start CLI spinner thread]
    F --> G[Execute subprocess: ollama run phi]
    G --> H[Stop CLI spinner thread]
    H --> I[Locate and extract curly brace JSON block]
    I --> J[Deserialize JSON to Python dictionary]
    J --> K[Print formatted security audit report]
    K --> L[End CLI Run]
```

---

## Installation & Local Setup

### Prerequisites
1. **Python 3.8+** must be installed on your machine.
2. Install **Ollama** by following instructions on [Ollama's Website](https://ollama.com/) or run:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```
3. Pull the lightweight **Phi** model:
   ```bash
   ollama pull phi
   ```

### Setup
1. Clone this repository:
   ```bash
   git clone https://github.com/gaurish676/Consent-Lens.git
   cd Consent-Lens
   ```

---

## Usage Guide
Run the analyzer by passing a path to a plain text file containing a policy, consent page, or terms of service:

```bash
python3 consent_lens.py policy.txt
```

---

## Sample Output Report
Given an example `policy.txt` containing:
> *By continuing, you agree that the application may collect usage data, diagnostic logs, interaction metadata, and share information with third-party partners to improve services.*

Running **Consent Lens** outputs:

```text
⏳ Analyzing consent text... /

🛡️  CONSENT LENS REPORT
=============================================

🔍 Hidden Permissions:
  • Share information with third-party partners
  • Collect interaction metadata

📦 Data / Control Given:
  • Usage data
  • Diagnostic logs
  • Interaction metadata

⏳ Long-Term Consequences:
  • Target profile building by third-party partners
  • Potential tracking across services/interactions

🚦 Can User Refuse Safely:
  No

⚠️  Risk Level:
  Medium

🧠 Reasoning:
  The text states that continuing constitutes agreement, meaning the user cannot safely refuse if they wish to use the service. Sharing with third-party partners and collecting metadata presents a moderate privacy risk.

=============================================
```

---

## License
Distributed under the MIT License. See [LICENSE](LICENSE) (or create one) for more information.
