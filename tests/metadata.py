"""Run with python3 tests/metadata.py. Requires ExifTool and a C++17 compiler."""
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
fields = {
    "rms_contact_jobTitle": "Data analyst",
    "rms_experience_0_companyDescription": "Transit operator",
    "rms_project_0_isCurrent": "true",
    "rms_research_0_fundingSource": "University grant",
    "rms_military_0_branch": "Army",
    "rms_teaching_0_course": "Statistics",
    "rms_agent_0_name": "Ticket triage assistant",
    "rms_agent_0_skills": "Classification, routing",
    "rms_agent_0_description": "Routes support requests",
    "rms_agent_0_date": "January 2024",
    "rms_agent_0_dateFormat": "MMMM YYYY",
    "rms_agent_0_dateTS": "1704067200000",
}
for section in ("research", "military", "teaching", "agent"):
    fields[f"rms_{section}_count"] = "1"

with tempfile.TemporaryDirectory() as folder:
    parser = Path(folder) / "parser"
    pdf = Path(folder) / "sample.pdf"
    subprocess.run([
        "c++", "-std=c++17", ROOT / "parser/src/parser.cpp", "-o", parser
    ], check=True)
    subprocess.run([
        "exiftool", "-config", ROOT / "resume-builder/.ExifTool_config",
        *(f"-XMP-rms:{key}={value}" for key, value in fields.items()),
        "-o", pdf, ROOT / "pdf-examples/Software Engineer (4).pdf"
    ], check=True)
    # Short inputs must terminate even when no XMP packet is present.
    subprocess.run([parser, "-"], input=b"bad", timeout=2, capture_output=True)
    result = json.loads(subprocess.check_output([parser, pdf]))["data"]
    for key, expected in fields.items():
        if result.get(key) != expected:
            raise AssertionError(f"{key}: expected {expected}, got {result.get(key)}")
    print(f"Verified {len(fields)} RMS fields")
