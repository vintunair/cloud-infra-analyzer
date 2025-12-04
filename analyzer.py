import json
from typing import Dict, List
from openai import OpenAI

client = OpenAI()


def analyze_infrastructure(code: str, iac_type: str = "terraform") -> Dict:
    """
    Analyze ONE IaC file / snippet.
    """
    prompt = f"""
You are a senior cloud architect with deep AWS and DevOps experience.

You will be given some Infrastructure-as-Code (IaC) configuration.
Type: {iac_type}

Your job is to:
1) Explain what this infrastructure is doing in clear, concise language.
2) Identify potential risks or misconfigurations, especially around:
   - Security (overly permissive IAM, public access, open ports, etc.)
   - Reliability and resilience (single-AZ, no autoscaling, no health checks, single points of failure)
   - Cost (overprovisioned instances, unnecessary resources, NAT Gateway cost spikes, etc.)
3) Comment on operational considerations (monitoring, logging, alerts).
4) Provide suggestions to improve the configuration following AWS and DevOps best practices.
5) Provide a short "AWS Well-Architected" style assessment across:
   - Security
   - Reliability
   - Cost Optimization
   - Operational Excellence
   - Performance Efficiency
6) Optionally suggest an improved version of the configuration, or a partial refactor.

IMPORTANT:
- Return your answer as a SINGLE VALID JSON OBJECT.
- Do NOT include any markdown.
- Do NOT include backticks.
- Do NOT include comments outside of JSON.

The JSON object must have EXACTLY these keys:
- "summary": string
- "risks": list of strings
- "cost_considerations": list of strings
- "reliability_considerations": list of strings
- "best_practices": list of strings
- "well_architected_assessment": object with keys ["security", "reliability", "cost_optimization", "operational_excellence", "performance_efficiency"]
- "improved_config": string

Here is the IaC configuration to analyze:

{code}
"""

    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.choices[0].message.content.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {"raw_response": raw}

    return data


def analyze_infrastructure_repository(
    files: Dict[str, str],
    iac_type: str = "terraform",
) -> Dict:
    """
    Analyze an entire IaC repository.

    :param files: dict of {relative_path: file_contents}
    :param iac_type: label like "terraform" or "cloudformation"
    """
    files_blob_parts: List[str] = []
    for path, content in files.items():
        files_blob_parts.append(
            f"FILE_PATH: {path}\n---\n{content}\n\n"
        )
    files_blob = "\n".join(files_blob_parts)

    prompt = f"""
You are a senior cloud architect with deep AWS and DevOps experience.

You will be given MULTIPLE Infrastructure-as-Code (IaC) files from the same repository.
Type: {iac_type}

Each file is prefixed with "FILE_PATH: <path>" followed by its contents.

Your job is to:
1) Provide an OVERALL view of the infrastructure:
   - what it roughly provisions
   - main components and how they fit together
2) Identify OVERALL risks or misconfigurations across the repo.
3) Call out OVERALL cost and reliability considerations.
4) Suggest OVERALL best practices and improvements.
5) Provide a short "AWS Well-Architected" style assessment across:
   - Security
   - Reliability
   - Cost Optimization
   - Operational Excellence
   - Performance Efficiency
6) For EACH FILE, give a short per-file view:
   - summary
   - notable risks or comments.

IMPORTANT:
- Return your answer as a SINGLE VALID JSON OBJECT.
- Do NOT include any markdown or backticks.
- Do NOT include commentary outside JSON.

The JSON object must have EXACTLY these keys:
- "overall_summary": string
- "overall_risks": list of strings
- "overall_cost_considerations": list of strings
- "overall_reliability_considerations": list of strings
- "overall_best_practices": list of strings
- "well_architected_assessment": object with keys ["security", "reliability", "cost_optimization", "operational_excellence", "performance_efficiency"]
- "per_file": list of objects, each with:
   - "file_path": string
   - "summary": string
   - "risks": list of strings
   - "notes": list of strings

Here are the files:

{files_blob}
"""

    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.choices[0].message.content.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {"raw_response": raw}

    return data
