# CPR App - Urdu Translation & Voice Input Setup Guide

## ✨ New Features Added

### 1. **Urdu Language Support** 🇵🇰
   - Full Urdu translation for all UI elements
   - Language selector in the top-right corner and sidebar
   - Seamless switching between English and Urdu

### 2. **Translate Button** 🔄
   - Located in the top-right corner of the app
   - Sidebar language selector for persistent language preference
   - All content changes immediately when language is switched

### 3. **Microphone/Voice Input** 🎤
   - Voice recording for:
     - **Login form** - Use microphone instead of typing username
     - **Registration form** - Voice input for email/username
     - **Assessment** - Record voice feedback
   - Uses Google's Speech Recognition API
   - Automatic transcription of spoken input

## 📦 Installation Instructions

### Step 1: Install Python Packages
Run this command in your terminal:

```bash
pip install -r requirements.txt
```

**Required packages:**
- `streamlit` - Web app framework
- `pandas` - Data handling
- `speech_recognition` - Voice input processing
- `SpeechRecognition` - Audio recognition
- `pydub` - Audio processing
- `openpyxl` - Excel file handling
- `Pillow` - Image processing

### Step 2: Install System Dependencies (Windows)

For audio recording to work, you may need FFmpeg:

```bash
# Using Chocolatey (if installed)
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

### Step 3: Microphone Permission
- Grant microphone permission to your browser when prompted
- Allow Python access to the microphone on Windows

### Step 4: Run the App

```bash
streamlit run final.py
```

The app will open in your browser at `http://localhost:8501`

## 🎯 How to Use the New Features

### Language Switching
1. **Top-right corner:** Quick language selector dropdown
2. **Sidebar:** Persistent language choice that remains across pages

### Voice Input
1. **On Login/Register page:** Click the **🎤 صوت ریکورڈ کریں** (Record Voice) button
2. **On Assessment page:** Click the **🎤 Record Voice** button and speak clearly
3. **Wait for transcription:** The app will convert your speech to text automatically

### Translation Coverage
- All login/register pages
- Dashboard navigation
- Assessment questions and buttons
- All menu items and labels
- Error and success messages

## 🔧 Troubleshooting

### Microphone Not Working
1. Check browser microphone permissions
2. Ensure microphone is connected and working
3. Check Windows microphone settings
4. Try updating `SpeechRecognition` library:
   ```bash
   pip install --upgrade SpeechRecognition
   ```

### Speech Recognition Errors
- Speak clearly and at a moderate pace
- Ensure background noise is minimal
- Check internet connection (Google API needs connectivity)
- Try with English language first if Urdu is having issues

### Language Not Changing
1. Clear browser cache (Ctrl+Shift+Delete)
2. Restart the Streamlit app
3. Check console for error messages

## 📝 Translation Notes

- Core UI elements are translated to Urdu
- Some technical terms remain in English for clarity
- You can add more translations in the `TRANSLATIONS` dictionary in `final.py`

### To Add More Translations:
1. Open `final.py`
2. Find the `TRANSLATIONS` dictionary at the top
3. Add new keys with both English and Urdu versions:
```python
"new_feature": {
    "en": "English Text",
    "ur": "اردو متن"
}
```

## 🚀 Features Summary

| Feature | Location | Supported Languages |
|---------|----------|-------------------|
| Language Selector | Top-right & Sidebar | English, اردو |
| Voice Recording | Login, Register, Assessment | Both |
| UI Translations | All pages | Both |
| Microphone Button | Forms & Assessment | Both |

## 📞 Support

If you encounter any issues:
1. Check internet connection
2. Verify microphone permissions
3. Update all packages: `pip install --upgrade streamlit SpeechRecognition`
4. Check browser console for error messages

Enjoy using the CPR app with Urdu support and voice input! 🎉
