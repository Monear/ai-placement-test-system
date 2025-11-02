# Quick Start Guide

**Get the AI grading system running in 5 minutes.**

## What This System Does

- **Automates writing assessment** using OpenAI GPT-4o-mini
- **Reduces grading time by 95%** (hours → minutes)
- **Processes 200+ students** consistently and cost-effectively

---

## Step 1: Install (2 minutes)

```bash
cd ai-placement-test-system

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

---

## Step 2: Configure (1 minute)

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
# Get your key from: https://platform.openai.com/api-keys
```

---

## Step 3: Run Your First Test

### Pre-Test Setup
```bash
# 1. Create test directory with student_list.xlsx
# 2. Get Microsoft Forms pre-fill URL (see: docs/how_to_get_prefill_url.md)
# 3. Run setup

python src/setup_test.py YOUR_TEST_NAME "YOUR_PREFILL_URL"

# Outputs:
# - master_grading_sheet.xlsx (main data file)
# - placement_test_papers.pdf (print and distribute)
```

### Post-Test Grading
```bash
# 1. Export results.xlsx from Microsoft Forms
# 2. Place in test directory
# 3. Run AI grading

python src/run_grading.py YOUR_TEST_NAME

# AI grading workflow:
# ✓ Auto-grades grammar from Forms
# ✓ AI-grades writing samples (GPT-4o-mini)
# ⏸ Pauses for you to add speaking scores
# ✓ Generates final class assignments
```

---

## That's It!

You've automated what used to take 16-33 hours of manual grading down to minutes.

**Next Steps:**
- 📖 Review `README.md` for complete technical details
- 📝 See `docs/how_to_get_prefill_url.md` for Microsoft Forms setup
- 🎯 Run your first test with real students

---

## Troubleshooting

**"No module named..."**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**"API key not found"**
```bash
# Add to .env
echo "OPENAI_API_KEY=sk-your-key" > .env
```

**"Column not found"**
- System auto-detects columns from Microsoft Forms
- Ensure results.xlsx has: Name, Student Number, Total points, Writing response
