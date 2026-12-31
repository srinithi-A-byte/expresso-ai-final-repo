from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = "".join((ROOT / "app/templates" / f).read_text(encoding="utf-8") for f in ("index.html", "investors.html", "../company.py"))
REGISTER = (ROOT / "docs/ESPRESSO_AI_Source_Content_Register.md").read_text(encoding="utf-8")
PDF = ROOT / "docs/ESPRESSO_AI_Original_Pitch_Deck.pdf"
REQUIRED_HTML = [
    "AI for Advertising", "AI for Media & Content Creation", "Workflow Automation",
    "Content Intelligence", "Media Technology Solutions", "transcription",
    "content drafting", "media processing", "technology should empower creativity",
    "PSA for Velammal", "MUSK", "Terabyte", "Swede (Sellingly)",
    "₹2.9 Cr", "Udhayashankar", "Mind Screen Film Institute",
    "52-camera time-slice rig", "PRASAD CORPORATION", "₹70 Cr",
    "Amount TBC", "International expansion", "udhayashankar.mail@gmail.com",
]
missing = [term for term in REQUIRED_HTML if term.casefold() not in HTML.casefold()]
assert not missing, f"Missing website content: {missing}"
assert PDF.exists() and PDF.stat().st_size > 100_000, "Original pitch deck PDF missing"
assert all(f"### Page {i}" in REGISTER for i in range(1, 12)), "Source register must include all 11 pages"
print("Content completeness check passed: company brief + all 11 pitch-deck pages + original PDF present.")
