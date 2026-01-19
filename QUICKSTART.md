# 🚀 Quick Start Guide - CPR App with Urdu & Voice Input

## 🎯 What's New?

✅ **Urdu Language Support** - Full app translation to Urdu  
✅ **Language Switcher** - Easy toggle between English & اردو  
✅ **Voice Input** - Record audio instead of typing  
✅ **Microphone Button** - 🎤 Click to record speech  

---

## ⚡ Quick Installation (2 minutes)

### Option 1: Automatic Installation (Recommended)
**Double-click** `install.bat` and wait for completion.

### Option 2: Manual Installation
Open PowerShell and run:
```powershell
pip install -r requirements.txt
```

---

## 🎮 Running the App

**Open PowerShell in this folder and run:**
```powershell
streamlit run final.py
```

The app will open automatically in your browser at `http://localhost:8501`

---

## 🌍 Using Language Features

### Switch Language
1. **Top-right corner:** Click the language selector
2. **Sidebar:** Select "English" or "اردو"
3. **Instant change:** All text updates immediately

```
English  →  اردو
Login    →  لاگ ان کریں
Register →  رجسٹر کریں
```

---

## 🎤 Using Voice Input

### Where Voice Input is Available
- ✅ Login page (record username)
- ✅ Register page (record email)
- ✅ Assessment page (record feedback)

### How to Use
1. Click the **🎤 Record Voice** button (or **🎤 صوت ریکارڈ کریں** in Urdu)
2. **Speak clearly** into your microphone
3. App automatically **transcribes your speech**
4. Text appears in the form field

### Example Flow
```
Step 1: Click 🎤 button
Step 2: App says "Recording... Please speak now..."
Step 3: You speak: "My username is Ali"
Step 4: App shows: "Transcribed text: My username is Ali"
```

---

## 📋 Microphone Setup

### Prerequisites
- Microphone connected to computer
- Browser permission granted (click "Allow" when prompted)
- Internet connection (uses Google's speech API)

### Windows Microphone Check
1. Open Sound Settings: `Settings → Sound`
2. Under "Input": Select your microphone
3. **Test it:** Click the red dot to test recording

### Browser Permission
When you first click a microphone button:
- Browser may show: "This site is requesting access to your microphone"
- Click **"Allow"** to proceed
- Permission stays active for the session

---

## 🔐 Login Example with Voice

**Traditional Login:**
```
Username: [type: admin]
Password: [type: password]
```

**With Voice Input:**
```
Click 🎤 button
Say: "admin" → Auto-filled
Say password → Auto-filled
Click Login
```

---

## 🎯 Features by Page

### Dashboard
- View app introduction
- Latest assessment score
- English/Urdu support

### E-Learning
- Workshop videos
- Interactive exercises
- Breathing techniques
- Language: English/Urdu

### Assessment
- Stress evaluation
- 8 questions to assess workplace stress
- Voice input for feedback

### Breathing
- Guided breathing exercises
- 3-5 minute sessions
- Calming music support

### Other Pages
- Problem Solver
- Teamwork tools
- Progress tracking
- Admin panel

---

## 🆘 Troubleshooting

### Microphone Not Working
❌ **Problem:** "Error: Could not record audio"
✅ **Solution:** 
- Check browser microphone permission
- Restart the app: `Ctrl+C` then `streamlit run final.py`
- Verify microphone in Windows Sound settings

### Speech Recognition Failed
❌ **Problem:** Text doesn't appear after recording
✅ **Solution:**
- Speak clearly at normal pace
- Reduce background noise
- Check internet connection
- Ensure microphone is working

### Language Not Changing
❌ **Problem:** Text stays in English
✅ **Solution:**
- Clear browser cache: `Ctrl+Shift+Delete`
- Restart Streamlit: `Ctrl+C` then restart
- Select language again from dropdown

### Packages Not Installing
❌ **Problem:** `pip install` fails
✅ **Solution:**
```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Then install packages
pip install -r requirements.txt

# If SpeechRecognition fails, try:
pip install SpeechRecognition --no-cache-dir
```

---

## 📚 File Structure

```
cpr final/
├── final.py                 ← Main app (run this!)
├── requirements.txt         ← Python packages needed
├── install.bat             ← Auto-installer for Windows
├── SETUP_GUIDE.md          ← Detailed setup guide
├── TRANSLATION_GUIDE.md    ← Translation documentation
├── README.md               ← Original project info
├── responses_ex*.csv       ← User responses (auto-created)
└── user_data.db           ← User database (auto-created)
```

---

## 🎨 UI Navigation

```
┌─────────────────────────────────────────┐
│  Language Selector (Top Right)          │
│  English | اردو                         │
└─────────────────────────────────────────┘
│ 🌸 Calmness, Productivity & Resilience 🌈│
│                                          │
│  🚀 Start App                           │
│  (Login / Register)                     │
│                                          │
│  Navigation Sidebar                     │
│  ├─ Dashboard                           │
│  ├─ E-Learning                          │
│  ├─ Assessment                          │
│  ├─ Breathing                           │
│  ├─ Problem Solver                      │
│  ├─ Teamwork                            │
│  ├─ Progress                            │
│  └─ End                                 │
└─────────────────────────────────────────┘
```

---

## 💡 Tips & Tricks

### Voice Input Best Practices
- 🎤 Speak naturally (not robotic)
- 🔇 Reduce background noise
- ⏱️ Pause between words
- 📞 Test your microphone first

### Language Switching
- 🌍 Switch anytime without losing data
- 💾 Language preference saves in session
- ✍️ All forms support both languages

### Keyboard Shortcuts
- `Ctrl+C` - Stop the app
- `R` - Rerun the app (in Streamlit)
- `C` - Clear cache

---

## 📞 Getting Help

1. **Check SETUP_GUIDE.md** - Detailed installation help
2. **Check TRANSLATION_GUIDE.md** - Translation details
3. **Check browser console** - `F12` → Console tab for errors
4. **Test microphone** - Windows Sound settings

---

## 🎉 You're Ready!

**Everything is set up. Now:**
1. Run: `streamlit run final.py`
2. Open browser at `http://localhost:8501`
3. Select language (top-right)
4. Use 🎤 button to record voice input
5. Enjoy the CPR app in English and Urdu! 

---

## 📞 Support Resources

| Feature | File | Description |
|---------|------|-------------|
| Setup Help | `SETUP_GUIDE.md` | Detailed setup instructions |
| Translations | `TRANSLATION_GUIDE.md` | How translation system works |
| Dependencies | `requirements.txt` | All Python packages needed |
| Auto-Install | `install.bat` | One-click installation |

---

**Enjoy using the CPR app! 🎉 مستقبل روشن ہو! (Have a bright future!)**
