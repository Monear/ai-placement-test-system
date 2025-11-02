# AI Placement Test System

**Automated English Placement Test Grading with AI**

Streamlines placement testing by automating writing assessment with OpenAI GPT-4o-mini, reducing grading time from hours to minutes while maintaining consistency.

## Key Features

**🤖 AI-Powered Writing Assessment**
- Automated grading of writing samples using OpenAI GPT-4o-mini
- Processes 200+ student essays in ~2-3 minutes
- Consistent evaluation criteria across all submissions
- Cost-effective: ~$0.01 per full test administration

**⚡ Workflow Automation**
- QR code generation for personalized test delivery
- Auto-grading of grammar (multiple choice)
- AI analysis of writing responses with justifications
- Automated class assignment based on proficiency

**💰 Efficiency Gains**
- **Manual grading:** ~5-10 minutes per writing sample × 200 students = 16-33 hours
- **AI grading:** ~2-3 minutes for all 200 students
- **Time saved:** 95%+ reduction in grading workload

**🎯 Components**
- Grammar: Auto-graded from Microsoft Forms
- Writing: AI-graded using GPT-4o-mini (or mock mode for testing)
- Speaking: Manual teacher assessment (pause for input during workflow)

---

## 🎯 Quick Start for IT Staff

### Prerequisites
- Python 3.8 or higher
- Microsoft Forms account
- OpenAI API key (for production) or use `--mock` flag for testing

### Installation (5 minutes)

```bash
# 1. Navigate to this directory
cd placement-test-system

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure API key
echo "OPENAI_API_KEY=sk-your-key-here" > .env

# 6. Test installation
python src/setup_test.py --help
```

---

## 📁 Directory Structure

```
ai-placement-test-system/
│
├── README.md                      # This file - Main documentation
├── LICENSE                        # MIT License
├── requirements.txt               # Python dependencies
├── .env.example                   # API key template
├── .gitignore                     # Git ignore rules
│
├── docs/                          # Documentation
│   ├── quickstart.md              # Quick start guide
│   └── how_to_get_prefill_url.md  # Microsoft Forms setup guide
│
└── src/                           # Source code
    ├── setup_test.py              # Pre-test setup (main entry point)
    ├── run_grading.py             # Grading workflow (main entry point)
    ├── generate_class_list.py     # Class list generation
    ├── generate_pdf.py            # PDF test paper generation
    ├── grade_test.py              # Writing grading orchestration
    ├── validate_data.py           # Data validation
    │
    ├── config/                    # Configuration
    │   └── test_config.py         # Test configuration settings
    │
    ├── graders/                   # Grading modules
    │   ├── mock_grader.py         # Mock grader (no API)
    │   └── writing_grader.py      # AI writing grader (OpenAI)
    │
    └── utils/                     # Utility modules
        ├── column_mapper.py       # Smart column detection
        ├── convert_to_word.py     # Markdown to Word converter
        └── data_processor.py      # Data processing helpers
```

---

## 🚀 Complete Workflow

### Phase 1: Pre-Test Setup (1-2 hours before test)

**Required Files:**
- `TEST_NAME/student_list.xlsx` - Simple roster with Name and Student Number columns

**Steps:**

1. **Activate virtual environment**
   ```bash
   source venv/bin/activate
   ```

2. **Get Microsoft Forms Pre-Fill URL**
   - See `docs/how_to_get_prefill_url.md` for detailed instructions
   - Create form with Name, Student Number, grammar questions, writing question
   - Fill sample data and get "pre-filled URL"
   - URL must include `&r...=` parameters

3. **Run setup script**
   ```bash
   python src/setup_test.py TEST_NAME "YOUR_PREFILL_URL"
   ```

4. **Verify outputs**
   - `TEST_NAME/master_grading_sheet.xlsx` created
   - `TEST_NAME/placement_test_papers.pdf` created

5. **Print test papers**
   - One page per student with QR code

---

### Phase 2: Test Day (2-3 hours)

1. **Distribute test papers** - Students receive paper with personalized QR code
2. **Students complete test**:
   - Scan QR code (auto-fills name & student number)
   - Complete grammar questions (15-20 min)
   - Complete writing question (25 min)
3. **Teachers conduct speaking interviews** (10-15 min each)

---

### Phase 3: Post-Test Grading (1-2 hours)

**Required Files:**
- Export `results.xlsx` from Microsoft Forms to test directory

**Steps:**

1. **Activate virtual environment**
   ```bash
   source venv/bin/activate
   ```

2. **Run grading workflow**
   ```bash
   python src/run_grading.py TEST_NAME
   ```

3. **System will automatically**:
   - ✅ Load results from Microsoft Forms
   - ✅ Update grammar scores
   - ✅ Grade writing samples using AI
   - ✅ Validate data (check duplicates, missing scores)
   - ⏸️ **PAUSE** and prompt: "Add speaking scores, then press Enter"

4. **Manual step during pause**:
   - Open `TEST_NAME/master_grading_sheet.xlsx`
   - Add speaking scores in "Speaking Score" column
   - Format: `Beginner`, `Elementary`, `Pre-Int`, `Intermediate`
   - Can add modifiers: `Elementary +`, `Pre-Int -`
   - Save file

5. **Press Enter to continue**
   - System generates `TEST_NAME/class_list_graded.xlsx`
   - Color-coded, sorted by proficiency
   - Ready for distribution

---

## 🔧 Technical Details

### System Requirements

**Software:**
- Python 3.8+
- pip (package manager)
- Microsoft Excel or compatible spreadsheet software

**Services:**
- Microsoft Forms account
- OpenAI API account (or use `--mock` flag)

**Disk Space:**
- ~200-300 MB for virtual environment
- ~100-200 MB per test administration

---

### Python Dependencies

All dependencies in `requirements.txt`:

```txt
pandas>=2.0.0
openpyxl>=3.1.0
qrcode[pil]>=7.4.0
reportlab>=4.0.0
openai>=1.0.0
python-dotenv>=1.0.0
```

**To install:**
```bash
pip install -r requirements.txt
```

---

### Environment Variables

Create `.env` file in project root:

```bash
OPENAI_API_KEY=sk-your-api-key-here
```

**For testing without API:**
```bash
python src/run_grading.py TEST_NAME --mock
```

---

### API Usage and Costs

**OpenAI GPT-4o-mini pricing** (as of 2025):
- Input: ~$0.15 per 1M tokens
- Output: ~$0.60 per 1M tokens

**Estimated cost per test:**
- ~100 tokens per writing sample
- Class of 30 students = ~3000 tokens
- **Total cost: < $0.01 per test**

Very affordable for classroom use.

---

## 🐛 Troubleshooting

### Common Issues

**1. "No module named 'pandas'"**
```bash
# Solution: Activate venv and install dependencies
source venv/bin/activate
pip install -r requirements.txt
```

**2. "OpenAI API key not found"**
```bash
# Solution 1: Add to .env file
echo "OPENAI_API_KEY=sk-your-key" > .env

# Solution 2: Use mock mode
python src/run_grading.py TEST_NAME --mock
```

**3. "Column not found" error**
```bash
# Solution: System uses smart column mapping and should auto-detect
# If it fails, check that results.xlsx has columns:
# - Name, Student Number, Total points, [Long answer field]
# System will fallback to index-based mapping
```

**4. Vietnamese characters not showing in PDF**
```bash
# Solution: Install Arial Unicode font
# macOS: Should be at /Library/Fonts/Arial Unicode.ttf
# Windows: Should be in C:\Windows\Fonts\
# Linux: sudo apt-get install fonts-arphic-uming
```

**5. QR codes don't work**
```bash
# Solution: Make sure you used PRE-FILL URL, not base form URL
# See: docs/how_to_get_prefill_url.md
# URL must contain &r...= parameters
```

---

## 📊 System Architecture

### Data Flow

```
1. student_list.xlsx
   ↓
2. setup_test.py → master_grading_sheet.xlsx + placement_test_papers.pdf
   ↓
3. [Test Day] → Students complete test
   ↓
4. Microsoft Forms → results.xlsx
   ↓
5. run_grading.py → Updates master_grading_sheet.xlsx
   ↓
6. [Manual] → Add speaking scores to master_grading_sheet.xlsx
   ↓
7. run_grading.py → class_list_graded.xlsx
```

### Single Source of Truth

**master_grading_sheet.xlsx** contains everything:
- Student info (Name, Student Number)
- Form links (personalized URLs)
- Grammar scores (from Microsoft Forms)
- Writing scores (from AI grading)
- Speaking scores (manually added by teachers)

All other files are derived from or feed into this file.

---

## 🔐 Security & Privacy

### Data Protection

**Sensitive data in test directories:**
- Student names and IDs
- Test scores
- Form responses

**Best practices:**
1. ✅ Add test directories to `.gitignore`
2. ✅ Keep `.env` file local (never commit)
3. ✅ Archive test directories securely after semester
4. ✅ Delete old test data after retention period

### API Key Security

**Never:**
- ❌ Commit `.env` to version control
- ❌ Share API keys in chat/email
- ❌ Hardcode keys in scripts

**Always:**
- ✅ Use `.env` file for API keys
- ✅ Rotate keys periodically
- ✅ Monitor API usage for anomalies

---

## 📈 Performance & Scalability

### System Capacity

Tested with:
- ✅ 50 students per test (typical)
- ✅ 200+ students per test (stress tested)
- ✅ Multiple concurrent tests

**Processing times:**
- Setup: ~30 seconds for 50 students
- Grading: ~2-3 minutes for 50 students (with API)
- Grading: ~10 seconds for 50 students (mock mode)

### Optimization Tips

1. **Use mock mode for testing**
   ```bash
   python src/run_grading.py TEST --mock
   ```

2. **Batch multiple tests**
   ```bash
   # Can run multiple test directories sequentially
   for dir in TEST_*; do
     python src/run_grading.py "$dir"
   done
   ```

3. **Monitor API usage**
   - Check OpenAI dashboard for usage
   - Set usage limits if needed

---

## 🧪 Testing & Validation

### Unit Testing (Development)

```bash
# Activate venv
source venv/bin/activate

# Run with example data
python src/run_grading.py EXAMPLE_TEST_Sem1_2025 --mock

# Verify outputs
ls EXAMPLE_TEST_Sem1_2025/
# Should see: master_grading_sheet.csv, class_list_graded.csv
```

### Integration Testing

```bash
# Test complete workflow with real API
python src/setup_test.py TEST_INTEGRATION "YOUR_PREFILL_URL"
python src/run_grading.py TEST_INTEGRATION

# Clean up
rm -rf TEST_INTEGRATION
```

---

## 📞 Support & Maintenance

### For IT Staff

**System maintenance:**
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Check for Python updates: `python --version`
- Monitor API costs in OpenAI dashboard

**Backup strategy:**
- Archive test directories after each semester
- Keep `src/` directory under version control
- Regular backups of `.env` file (securely)

### For Test Coordinators

**See comprehensive documentation:**
- `documentation/01_ADMINISTRATIVE_CHECKLIST.md`
- `documentation/README.md`

**For Microsoft Forms help:**
- `docs/how_to_get_prefill_url.md`

---

## 🔄 Updates & Migration

### Updating the System

```bash
# Pull latest code (if using git)
git pull

# Reinstall dependencies
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

### Migrating from Old System

Both systems can coexist:
- Old tests: Use original `src/` scripts
- New tests: Use this system (`src/`)
- Files are compatible between versions

---

## 📋 Deployment Checklist

**Before first use:**
- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with API key
- [ ] System tested with `--mock` flag
- [ ] Documentation reviewed by test coordinators
- [ ] Microsoft Forms created and pre-fill URL obtained
- [ ] Example test run completed successfully

**Before each test:**
- [ ] Virtual environment activated
- [ ] Student list prepared
- [ ] Microsoft Forms pre-fill URL ready
- [ ] Setup script run successfully
- [ ] Test papers printed
- [ ] Teachers briefed on speaking assessment

**After each test:**
- [ ] Results exported from Microsoft Forms
- [ ] Grading script run successfully
- [ ] Speaking scores added
- [ ] Class list generated and reviewed
- [ ] Test directory archived

---

## 💡 Best Practices

### For IT Administration

1. **Version Control**
   - Keep `src/` directory in git
   - Tag releases with version numbers
   - Document changes in commit messages

2. **Environment Management**
   - One venv per system installation
   - Keep dependencies up to date
   - Test updates in staging before production

3. **Monitoring**
   - Track API usage and costs
   - Monitor system performance
   - Log errors for debugging

### For Test Coordinators

1. **File Management**
   - One directory per test session
   - Keep all related files together
   - Archive after semester ends

2. **Documentation**
   - Keep staff guides up to date
   - Share example workflows
   - Collect feedback for improvements

3. **Quality Assurance**
   - Test QR codes before distribution
   - Verify data after each step
   - Review final class lists carefully

---

## 🎓 Training Resources

### For IT Staff
- `README.md` (this file) - Complete technical guide
- `src/README_V2.md` - System architecture and workflow

### For Test Coordinators
- `documentation/01_ADMINISTRATIVE_CHECKLIST.md` - Complete workflow
- `documentation/00_SETUP_INSTRUCTIONS.md` - Setup guide

### For Teachers
- `documentation/02_SPEAKING_ASSESSMENT_GUIDE.md` - Assessment criteria
- `documentation/03_SPEAKING_QUESTIONS.md` - Question bank

### For Students
- `documentation/04_STUDENT_INSTRUCTIONS.md` - Test instructions (EN/VN)

**Print documentation:**
```bash
cd documentation
source ../venv/bin/activate
python convert_to_word.py
# Word files in: documentation/word_documents/
```

---

## 📄 License & Credits

**Version:** 2.0 (Production Ready)
**Last Updated:** October 2025
**System:** Digital Placement Test with AI Grading

**Technology Stack:**
- Python 3.8+
- OpenAI GPT-4o-mini
- Microsoft Forms
- ReportLab (PDF generation)
- pandas (data processing)

---

## ✅ System Health Check

Run this to verify everything is working:

```bash
#!/bin/bash

echo "=== Placement Test System Health Check ==="

# Check Python version
echo -n "Python version: "
python --version

# Check venv exists
if [ -d "venv" ]; then
  echo "✓ Virtual environment exists"
else
  echo "✗ Virtual environment missing (run: python3 -m venv venv)"
fi

# Check .env exists
if [ -f ".env" ]; then
  echo "✓ .env file exists"
else
  echo "✗ .env file missing (create from .env.example)"
fi

# Check dependencies
source venv/bin/activate
echo -n "Checking dependencies... "
pip list | grep -q pandas && echo "✓ pandas installed" || echo "✗ pandas missing"
pip list | grep -q openai && echo "✓ openai installed" || echo "✗ openai missing"

# Test import
echo -n "Testing imports... "
python -c "import pandas, openai, qrcode, reportlab" && echo "✓ All imports successful" || echo "✗ Import errors"

echo ""
echo "=== Health Check Complete ==="
```

Save as `health_check.sh` and run: `bash health_check.sh`

---

**Ready to deploy? Start with the EXAMPLE_TEST_Sem1_2025 directory to see the complete workflow!**
