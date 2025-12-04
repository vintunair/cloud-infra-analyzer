# ☁️ AI Cloud Infrastructure Explainer & Risk Analyzer

A small tool that uses AI to review Infrastructure-as-Code (IaC) such as Terraform or CloudFormation.

You can paste a single file, or point the tool at a whole repository.  
The output is structured, predictable, and easy to use during reviews.

---

## Architecture

![Architecture](images/Architecture.png)
## 🚀 What It Does

### **Single-file analysis**
Given a Terraform / CloudFormation snippet, the tool provides:

- A clear summary of what the infrastructure does  
- Potential risks or misconfigurations  
- Cost considerations  
- Reliability and resilience notes  
- Best-practice suggestions based on AWS patterns  
- A lightweight AWS Well-Architected style assessment  
- An optional “improved” version of the configuration  

---

### **Repository-wide analysis**

Point the tool at any folder (e.g., `infra/`), and it will:

- Scan all IaC files (`.tf`, `.tfvars`, `.yaml`, `.yml`, `.json`)  
- Build an **overall** view of the entire project  
- Identify repo-level risks (security, reliability, cost)  
- Provide repo-wide best-practice suggestions  
- Produce an AWS Well-Architected style assessment  
- Generate **per-file** notes, summaries, and risks  
- Save everything into a single `repo_analysis.json` file  

This is useful for:

- Multi-module Terraform projects  
- Environment folders (dev/stage/prod)  
- CloudFormation stacks spread across repos  
- Any IaC setup where “one file at a time” doesn’t tell the full story

---

## 🧩 How It Works (High Level)

1. The tool loads your IaC (single file or whole repo).  
2. The content is sent to an OpenAI model with a strict JSON schema.  
3. The model returns a structured breakdown covering:
   - Summary  
   - Risks  
   - Cost considerations  
   - Reliability notes  
   - Best practices  
   - Well-Architected assessment  
   - Optional improved config  
4. You can view the output in the Streamlit UI or save it as JSON.  

The goal is consistency:  
**same input → same style of analysis every time.**

---

## ⚙️ Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your OpenAI API key
macOS / Linux:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

Windows PowerShell:

```bash
setx OPENAI_API_KEY "your_api_key_here"
```

🌐 Run the Web UI
```bash
streamlit run streamlit_app.py
```
Open your browser at:
```bash
http://localhost:8501
```

## 📦 Repository Analysis via ZIP Upload (Streamlit UI)

You can now analyze an entire Infrastructure-as-Code repository directly from the Streamlit web interface by uploading a ZIP file.

This is useful when your project is split across multiple modules or environments and you want a single, combined analysis.

How it works

- Compress your IaC folder into a .zip file
(for example: infra.zip, terraform-prod.zip)

- Open the Streamlit app:

- Select “Repository (ZIP upload)” mode

- Upload your zipped folder

Result View:

- overall infrastructure summary

- repo-level risks and misconfigurations

- cost and reliability considerations

- best-practices recommendations

- AWS Well-Architected style assessment

- per-file notes and highlights

- Download the full JSON report

File types supported

The tool scans the ZIP for:

- .tf

- .tfvars

- .yaml, .yml

- .json

Any files with these extensions are included in the repo analysis.

Example folder structure you can upload

```bash
infra/
├── main.tf
├── variables.tf
├── modules/
│   ├── network/
│   │   └── main.tf
│   └── compute/
│       └── main.tf
└── envs/
    └── prod/
        └── backend.tf
```       


Just zip infra/ and upload it.

### Notes & recommendations

Do not include secrets, credentials or production-sensitive configs.

The ZIP extraction happens in a temporary sandboxed directory.

Very large repos may hit model token limits — consider uploading
envs/prod or modules/network separately if needed.

Paste your IaC and click Analyze.


## Analyze a single file

💻 Run the CLI
```bash
python app.py examples/sample_terraform.tf terraform
```

Analyze an entire repo
```bash
python app.py ./infra terraform --repo
```
Outputs:
```bash
./infra/repo_analysis.json
```

## ❓ Why not just paste Terraform into ChatGPT?

You can, but:

- the structure changes each time 
- the level of detail varies

- answers mix commentary with code

- you can’t easily automate or compare results

- multi-file repos need manual stitching

This tool fixes that by giving you:

- consistent JSON

- clear, repeatable sections

- repo-wide and per-file breakdowns

- predictable patterns you can automate or script

- It’s ChatGPT, but shaped into something DevOps engineers can actually depend on.



## 🛡️ Safety Notes

Don’t paste secrets, credentials or private production configs.

Treat the tool like any external reviewer.


## 📌 Use Cases

Quick reviews of Terraform/CFN before PRs

Understanding new repos or modules

Teaching/mentoring juniors on cloud fundamentals

Generating consistent architecture notes

Cost/security/reliability sanity checks