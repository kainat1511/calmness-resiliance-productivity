# Translation Dictionary Reference

## How the Translation System Works

The app uses a centralized translation dictionary at the top of `final.py` that supports English (en) and Urdu (ur).

### Translation Function
```python
def translate(key: str, lang: str = "en"):
    """Get translated text, fallback to English if not found"""
    return TRANSLATIONS.get(lang, {}).get(key, TRANSLATIONS["en"].get(key, key))
```

Usage: `translate("login", st.session_state.language)`

## Available Translations

| Key | English | Urdu |
|-----|---------|------|
| title | 🌸 Calmness, Productivity & Resilience 🌈 | 🌸 سکون، پروڈکٹیویٹی اور لچکداری 🌈 |
| subtitle | Breathe deeply. Work mindfully. Rise stronger every day. | گہری سانس لیں۔ احتیاط سے کام کریں۔ ہر دن مضبوط اٹھ کھڑے ہوں۔ |
| welcome | Welcome — a short practical toolkit... | خوش آمدید — کام کی جگہ کے دباؤ کو کم کرنے کے لیے... |
| login | 🔐 Login | 🔐 لاگ ان کریں |
| register | 📝 Register | 📝 رجسٹر کریں |
| microphone | 🎤 Record Voice | 🎤 صوت ریکارڈ کریں |
| stop_recording | ⏹ Stop Recording | ⏹ ریکارڈنگ بند کریں |
| recording | Recording... Please speak now... | ریکارڈ ہو رہا ہے... براہ کرم اب بولیں... |
| transcribed | Transcribed text: | لکھا ہوا متن: |
| voice_error | Error: Could not record audio. Check microphone. | خرابی: آڈیو ریکارڈ نہیں کیا جا سکا۔ مائیکروفون چیک کریں۔ |

## Adding New Translations

### Step 1: Identify the English text
```python
st.button("New Feature")
```

### Step 2: Create a key in snake_case
```
new_feature
```

### Step 3: Add to both language dictionaries
```python
TRANSLATIONS = {
    "en": {
        ...
        "new_feature": "New Feature",
        ...
    },
    "ur": {
        ...
        "new_feature": "نیا خصوصیت",
        ...
    }
}
```

### Step 4: Replace the hardcoded text with the translation function
```python
# Before
st.button("New Feature")

# After
st.button(translate("new_feature", st.session_state.language))
```

## Language State Management

The app stores the current language in session state:
```python
st.session_state.language  # Can be "en" or "ur"
```

This is set by the language selector:
- **Top-right corner**: Quick change
- **Sidebar**: Persistent across pages

## Voice Input Integration

Voice input is available via the `record_audio()` function:

```python
def record_audio():
    """Record audio from microphone and transcribe"""
    # Returns transcribed text or None if error
    
# Usage
if st.button(translate("microphone", st.session_state.language)):
    voice_text = record_audio()
    if voice_text:
        st.info(f"{translate('transcribed', st.session_state.language)}{voice_text}")
```

### Requirements:
- Microphone connected and working
- `speech_recognition` package installed
- Internet connection (uses Google Speech API)
- Browser microphone permission granted

## Key Features

✅ **Persistent Language Selection** - Language choice saved across page reloads
✅ **Voice Input** - Record and transcribe speech to text
✅ **Full UI Translation** - All buttons, labels, and messages translated
✅ **Error Handling** - Graceful fallback to English if translation missing
✅ **Easy to Extend** - Simple dictionary structure for adding new translations

## Examples in the Code

### Form Elements
```python
st.text_input(translate("username", st.session_state.language))
st.text_input(translate("password", st.session_state.language))
```

### Buttons
```python
st.button(translate("login", st.session_state.language))
st.button(translate("submit_assessment", st.session_state.language))
```

### Messages
```python
st.error(translate("invalid_credentials", st.session_state.language))
st.success(translate("create_account", st.session_state.language) + username)
```

### Voice Input
```python
if st.button(translate("microphone", st.session_state.language)):
    voice_response = record_audio()
    if voice_response:
        st.info(f"{translate('transcribed', st.session_state.language)}{voice_response}")
```

## Urdu Text Guidelines

- Written right-to-left
- Proper Unicode support (UTF-8)
- Common translations:
  - Login = لاگ ان کریں
  - Register = رجسٹر کریں
  - Submit = جمع کریں
  - Assessment = تشخیص
  - Microphone = مائیکروفون / صوت ریکارڈ

## Testing Translations

To verify translations are working:

1. **Check the translate() function**
   ```python
   # In console
   print(translate("login", "en"))      # Should print: 🔐 Login
   print(translate("login", "ur"))      # Should print: 🔐 لاگ ان کریں
   ```

2. **Test in app**
   - Click language selector
   - Verify UI elements change language
   - Check error messages are translated

3. **Test voice input**
   - Click microphone button
   - Speak clearly
   - Verify transcribed text appears
