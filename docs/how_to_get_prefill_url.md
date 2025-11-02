# How to Get Microsoft Forms Pre-Fill URL

## Why Do We Need This?

Microsoft Forms assigns **unique field IDs** to every form. These IDs are different for each form you create. To generate personalized test papers with the correct student names and numbers pre-filled, we need to know these specific field IDs.

---

## Step-by-Step Instructions

### 1. Open Your Microsoft Form

Go to your placement test form in Microsoft Forms.

### 2. Fill in Sample Data

Fill in the form fields with sample data:
- **Name field:** Enter "Test Name" (or any test name)
- **Student Number field:** Enter "S001" (or any test number)
- Fill in any other required fields with dummy data

### 3. Get the Pre-Fill URL

1. Click the **"..." menu** (three dots) at the top right of the form
2. Select **"Get pre-filled URL"**
3. Microsoft Forms will generate a special URL

### 4. Copy the ENTIRE URL

The URL will look like this:

```
https://forms.office.com/Pages/ResponsePage.aspx?id=d1mqSFIaekWJPkWX4jID-_i8bzlYcfREjTkcpbTUI-FUQjFCV0cxWkhUTElaSjNHQVhBNThOWUlISy4u&r8c3a4fbd930f4ef182d792ba3668dc26=Test%20Name&r0b4deb47718f43de9d35470639a8ffc2=S001&rb400b01c5e0748929d2b42e73dcdad85=S001
```

**Important parts:**
- `id=...` → Form ID (always there)
- `&r8c3a4fbd...=Test%20Name` → Name field ID and sample value
- `&r0b4deb...=S001` → Student Number field ID and sample value
- `&rb400b...=S001` → Other field IDs (tracking, hidden fields, etc.)

### 5. Copy the ENTIRE URL

Make sure to copy the **complete URL** including all the `&r...=` parameters!

---

## Using the Pre-Fill URL

Now use this URL with the setup script:

```bash
python src_v2/setup_test.py AF_Sem2_2025 "https://forms.office.com/Pages/ResponsePage.aspx?id=...&r8c3a...=Test%20Name&r0b4d...=S001"
```

The script will:
1. ✅ Extract the form ID
2. ✅ Extract all field IDs (r8c3a..., r0b4d..., etc.)
3. ✅ Detect which field is for Name and which is for Student Number (based on sample values)
4. ✅ Generate personalized URLs for all students

---

## What If I Don't Use a Pre-Fill URL?

If you just use the base form URL (without `&r...=` parameters):

```bash
# This WON'T work properly:
python src_v2/setup_test.py AF_Sem2_2025 "https://forms.office.com/Pages/ResponsePage.aspx?id=ABC123"
```

**Result:**
- ⚠️ The script will generate QR codes
- ⚠️ But student names/numbers won't be pre-filled
- ⚠️ Students will have to type their own info (prone to errors!)

---

## Troubleshooting

### "No pre-fill fields found in URL"

**Problem:** You used the base form URL, not the pre-filled URL.

**Solution:** Follow steps 1-4 above to get the correct URL with `&r...=` parameters.

### "Field mapping looks wrong"

**Problem:** The sample data you entered doesn't match expected patterns.

**Solution:**
- Use clear sample data: "Test Name" for name, "S001" for student number
- Re-generate the pre-fill URL with better sample data

---

## Visual Summary

```
Regular Form URL (DON'T USE):
https://forms.office.com/Pages/ResponsePage.aspx?id=ABC123
                                                  ↑
                                         Only has Form ID

Pre-Fill URL (USE THIS):
https://forms.office.com/Pages/ResponsePage.aspx?id=ABC123&r8c3a...=Test&r0b4d...=S001
                                                  ↑         ↑              ↑
                                            Form ID   Name Field ID  Number Field ID
```

---

**Remember:** Get a NEW pre-fill URL every time you create a new Microsoft Form!
