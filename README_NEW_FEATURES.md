# 🌸 CPR App - Calmness, Productivity & Resilience
## With Urdu Language Support & Voice Input Features

---

## ✨ What's New in This Version

### 🇵🇰 Urdu Language Support
- **Complete UI Translation** - All buttons, labels, and messages translated to Urdu
- **Language Selector** - Easy toggle in top-right corner and sidebar
- **Seamless Switching** - Change language anytime without losing data

### 🎤 Voice Input (Microphone Feature)
- **Speech-to-Text** - Record audio and automatically transcribe to text
- **Available in:** Login, Register, and Assessment pages
- **Google API Integration** - Powered by Google's advanced speech recognition
- **Multi-language** - Works in both English and Urdu

### 🔄 Translation Button
- Located in top-right corner of the app
- Sidebar language toggle for persistent selection
- All content updates instantly when switching

---

## 📋 Features Overview

| Feature | English | Urdu | Status |
|---------|---------|------|--------|
| Dashboard | ✅ | ✅ | Ready |
| E-Learning Workshops | ✅ | ✅ | Ready |
| Assessment | ✅ | ✅ | Ready |
| Breathing Exercises | ✅ | ✅ | Ready |
| Problem Solver | ✅ | ✅ | Ready |
| Teamwork Tools | ✅ | ✅ | Ready |
| Voice Input | ✅ | ✅ | Ready |
| Microphone Recording | ✅ | ✅ | Ready |

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

Or use the automatic installer:
```bash
# Windows
install.bat
```

### 2. Run the App
```bash
streamlit run final.py
```

### 3. Access the App
- Browser opens automatically at `http://localhost:8501`
- Or manually visit: `http://localhost:8501`

---

## 🌍 Using the App in Urdu

### Language Selection
1. **Top-right dropdown:** Click "Language / زبان"
2. **Sidebar:** Select "اردو" for Urdu
3. **Instant update:** All text changes to Urdu

### Navigating in Urdu
```
English         →  Urdu
Login           →  لاگ ان کریں
Register        →  رجسٹر کریں
Dashboard       →  ڈیش بورڈ
E-Learning      →  ای لرننگ
Assessment      →  تشخیص
Breathing       →  سانس لینا
```

---

## 🎤 Using Voice Input

### Where to Use Microphone
1. **Login Page** - Record username instead of typing
2. **Register Page** - Record email/username  
3. **Assessment Page** - Record feedback responses

### How It Works
```
Step 1: Click 🎤 "Record Voice" button
Step 2: App shows: "Recording... Please speak now..."
Step 3: Speak clearly into microphone
Step 4: App transcribes and displays: "Transcribed text: [your speech]"
Step 5: Continue with form or click button again
```

### Tips for Best Results
✅ Speak clearly at normal pace
✅ Reduce background noise
✅ Pause between words or sentences
✅ Test microphone before using
✅ Ensure internet connection active

---

## 📦 What's Included

### Core Files
- **`final.py`** - Main application (1,892 lines)
- **`requirements.txt`** - Python dependencies
- **`install.bat`** - Auto-installer for Windows

### Documentation
- **`QUICKSTART.md`** - Quick start guide
- **`SETUP_GUIDE.md`** - Detailed setup instructions
- **`TRANSLATION_GUIDE.md`** - How translations work
- **`README.md`** - Original project documentation

### Data Files (Auto-created)
- **`user_data.db`** - User database
- **`assessment_data.xlsx`** - Assessment results
- **`workshop_responses.csv`** - Workshop responses
- **`user_reviews.csv`** - User feedback

---

## 🔧 Technical Details

### Technology Stack
- **Frontend:** Streamlit (Python web framework)
- **Speech Recognition:** Google Speech Recognition API
- **Database:** SQLite
- **Data Processing:** Pandas, NumPy
- **File Handling:** openpyxl, Pillow

### Translation System
```python
# Centralized translation dictionary
TRANSLATIONS = {
    "en": { "key": "English text", ... },
    "ur": { "key": "اردو متن", ... }
}

# Usage throughout app
st.button(translate("login", st.session_state.language))
```

### Voice Input System
```python
def record_audio():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        audio = recognizer.listen(source, timeout=10)
    text = recognizer.recognize_google(audio)
    return text
```

---

## 📚 Module Breakdown

### Dashboard
- App introduction and overview
- Latest assessment score display
- Quick links to all modules

### E-Learning Workshops
5 comprehensive workshops covering:
1. Managing Stress
2. Managing Problems
3. Get Going, Keep Doing
4. Strengthening Social Network
5. Staying Calm and Looking Forward

### Assessment
- 8-item workplace stress assessment
- Scoring and interpretation
- Personalized advice based on score
- Voice input for feedback

### Breathing Exercises
- Guided breathing techniques
- 3-5 minute sessions
- Audio guidance
- Box breathing method

### Problem Solver
- Problem tree analysis
- Decision tree generation
- Action plan creation
- Objective tree visualization

### Teamwork & Well-being
- Team communication tools
- Active listening techniques
- Role clarity exercises
- Feedback frameworks

### Progress Tracking
- Assessment history
- Score trends
- Personal insights

---

## 🆘 Troubleshooting

### Microphone Issues
**Problem:** "Could not record audio"
**Solutions:**
- Check browser microphone permission (click Allow)
- Verify microphone is connected
- Test in Windows Sound Settings
- Ensure PyAudio is installed: `pip install pyaudio`

### Speech Recognition Failed
**Problem:** Text doesn't appear after recording
**Solutions:**
- Speak more clearly
- Reduce background noise
- Check internet connection
- Update SpeechRecognition: `pip install --upgrade SpeechRecognition`

### Language Not Changing
**Problem:** UI stays in English
**Solutions:**
- Clear browser cache: `Ctrl+Shift+Delete`
- Restart Streamlit: `Ctrl+C` then run again
- Check for JavaScript errors: `F12 → Console`

### Packages Won't Install
**Problem:** `pip install` command fails
**Solutions:**
```bash
# Update pip first
python -m pip install --upgrade pip

# Try with no cache
pip install --no-cache-dir -r requirements.txt

# If SpeechRecognition specific issue
pip install SpeechRecognition --no-deps
```

### Port Already in Use
**Problem:** "Address already in use"
**Solution:**
```bash
# Run on different port
streamlit run final.py --server.port 8502
```

---

## 🎯 User Guide

### For New Users
1. Start with **Dashboard** to understand the app
2. Try **E-Learning** workshops in your preferred language
3. Use **Assessment** to measure stress levels
4. Practice **Breathing** exercises
5. Track your **Progress** over time

### For Urdu Speakers
1. Select **اردو** from language dropdown (top-right)
2. All content automatically translates
3. Use 🎤 **صوت ریکارڈ کریں** for voice input
4. Language preference persists across pages

### For Accessibility
- Voice input allows hands-free data entry
- Larger text in all UI elements
- Clear, simple language used
- Multiple modalities (text, audio, visual)

---

## 📊 Data Storage

### User Information
```
users.db
├── id
├── username
├── name
├── email
├── password (hashed recommended for production)
├── created_at
└── consent
```

### Assessment Data
```
assessment_data.xlsx
├── user_id
├── score (8-40 scale)
├── category (stress level)
├── answers (individual question scores)
└── created_at
```

### Workshop Responses
```
workshop_responses.csv
├── timestamp
├── workshop_title
├── exercise_id
├── question
└── answer
```

---

## 🔐 Security Notes

### Current State
- User authentication via username/password
- Consent tracking for data use
- Session-based login persistence

### For Production
- Hash passwords using bcrypt
- Implement SSL/HTTPS
- Add rate limiting
- Enable CSRF protection
- Regular security audits

---

## 🌟 Features Highlight

### ✨ Bilingual Support
```
🇬🇧 English ↔️ 🇵🇰 اردو
Complete UI translation with instant switching
```

### 🎤 Voice Input
```
Speak → Transcribe → Fill Form
Available in Login, Register, Assessment
```

### 📱 Responsive Design
```
Works on desktop, tablet, mobile
Optimized layout for all screen sizes
```

### 💾 Data Persistence
```
User accounts, assessment results
Workshop responses, progress tracking
All data stored locally in database
```

---

## 📞 Support & Resources

| Topic | Resource |
|-------|----------|
| Quick Setup | `QUICKSTART.md` |
| Detailed Setup | `SETUP_GUIDE.md` |
| Translations | `TRANSLATION_GUIDE.md` |
| Troubleshooting | See "🆘 Troubleshooting" section above |
| Original Docs | `README.md` |

---

## 🤝 Contributing

To add more translations:
1. Open `final.py`
2. Find `TRANSLATIONS` dictionary
3. Add new language or new keys:
```python
TRANSLATIONS["ur"]["new_key"] = "اردو متن"
TRANSLATIONS["en"]["new_key"] = "English text"
```
4. Use in code: `translate("new_key", st.session_state.language)`

---

## 📄 License

This application is based on the original CPR (Calmness, Productivity, Resilience) framework with added Urdu support and voice input features.

---

## 🎉 Getting Started

### Right Now
1. Run: `streamlit run final.py`
2. Open browser at `http://localhost:8501`
3. Click "Start App"
4. Select language from top-right
5. Use microphone for voice input

### Next Steps
1. Create an account
2. Choose your preferred language
3. Complete the assessment
4. Explore E-Learning workshops
5. Practice breathing exercises
6. Use voice input when available

---

## 💡 Tips

- 🌍 Use English for technical troubleshooting
- 🎤 Test microphone before important input
- 📱 Save progress regularly
- 📊 Review assessments regularly
- 🧘 Practice breathing daily

---

**Version:** 2.0 (With Urdu & Voice Input)  
**Last Updated:** 2025  
**Status:** Production Ready ✅

---

Enjoy using the CPR app in your preferred language! 🎉  
**دونوں زبانوں میں خوش آمدید!** (Welcome in both languages!)
