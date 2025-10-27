from enum import Enum


class Language(Enum):
    BENGALI = "bn-IN"
    ENGLISH = "en-IN"
    GUJARATI = "gu-IN"
    HINDI = "hi-IN"
    KANNADA = "kn-IN"
    MALAYALAM = "ml-IN"
    MARATHI = "mr-IN"
    ODIA = "od-IN"
    PUNJABI = "pa-IN"
    TAMIL = "ta-IN"
    TELUGU = "te-IN"


def get_language_code_by_state(state_name: str) -> str:
    """Return the language code (for TTS/ASR) spoken in an Indian state, given its name."""
    state_language_codes = {
        "Andhra Pradesh": "te-IN",  # Telugu
        "Arunachal Pradesh": "hi-IN",  # Hindi
        "Assam": "bn-IN",  # Bengali
        "Bihar": "hi-IN",  # Hindi
        "Chhattisgarh": "hi-IN",  # Hindi
        "Goa": "en-IN",  # English
        "Gujarat": "gu-IN",  # Gujarati
        "Haryana": "hi-IN",  # Hindi
        "Himachal Pradesh": "hi-IN",  # Hindi
        "Jharkhand": "hi-IN",  # Hindi
        "Karnataka": "kn-IN",  # Kannada
        "Kerala": "ml-IN",  # Malayalam
        "Madhya Pradesh": "hi-IN",  # Hindi
        "Maharashtra": "mr-IN",  # Marathi
        "Manipur": "en-IN",  # English
        "Meghalaya": "en-IN",  # English
        "Mizoram": "en-IN",  # English
        "Nagaland": "en-IN",  # English
        "Odisha": "od-IN",  # Odia
        "Punjab": "pa-IN",  # Punjabi
        "Rajasthan": "hi-IN",  # Hindi
        "Sikkim": "en-IN",  # English
        "Tamil Nadu": "ta-IN",  # Tamil
        "Telangana": "te-IN",  # Telugu
        "Tripura": "bn-IN",  # Bengali
        "Uttar Pradesh": "hi-IN",  # Hindi
        "Uttarakhand": "hi-IN",  # Hindi
        "West Bengal": "bn-IN",  # Bengali
        "Andaman and Nicobar Islands": "en-IN",  # English
        "Chandigarh": "hi-IN",  # Hindi
        "Dadra and Nagar Haveli and Daman and Diu": "gu-IN",  # Gujarati
        "Delhi": "hi-IN",  # Hindi
        "Jammu and Kashmir": "hi-IN",  # Hindi
        "Ladakh": "hi-IN",  # Hindi
        "Lakshadweep": "ml-IN",  # Malayalam
        "Puducherry": "ta-IN",  # Tamil
    }
    return state_language_codes.get(state_name.title(), "en-IN")


def greet_user(language: str) -> str:
    """Function to greet the user depending on the language preference"""
    print(f"Greeting user in language: {language}")

    # Define greetings in different languages
    greetings = {
        Language.ENGLISH.value: "Hello, this is Priya calling from AC Friends of the Court. I hope you're doing well today. We're reaching out to gather some important information for your case intake. This will only take a few minutes, and all information will be kept confidential. Is now a good time to talk?",
        Language.HINDI.value: "नमस्ते, मैं प्रिया हूँ और AC Friends of the Court से कॉल कर रही हूँ। आशा है आप ठीक होंगे। हम आपके केस के लिए कुछ जरूरी जानकारी इकट्ठा करने के लिए संपर्क कर रहे हैं। इसमें बस कुछ मिनट लगेंगे और सभी जानकारी गोपनीय रखी जाएगी। क्या अभी बात करने का सही समय है?",
        Language.TAMIL.value: "வணக்கம், நான் பிரியா, AC Friends of the Court-இல் இருந்து அழைக்கிறேன். நீங்கள் நலமாக இருக்கிறீர்கள் என நம்புகிறேன். உங்கள் வழக்கு விவரங்களுக்கு சில முக்கியமான தகவல்களை சேகரிக்க நாங்கள் தொடர்பு கொள்கிறோம். இதற்கு சில நிமிடங்கள் மட்டுமே ஆகும், மேலும் அனைத்து தகவல்களும் ரகசியமாக பாதுகாக்கப்படும். இப்போது பேசுவதற்கு சரியான நேரமா?",
        Language.TELUGU.value: "హలో, నేను ప్రియా, AC Friends of the Court నుండి కాల్ చేస్తున్నాను. మీరు బాగున్నారని ఆశిస్తున్నాను. మీ కేసు కోసం కొన్ని ముఖ్యమైన సమాచారాన్ని సేకరించడానికి మేము సంప్రదిస్తున్నాము. దీనికి కొన్ని నిమిషాలు మాత్రమే పడుతుంది మరియు అన్ని సమాచారం గోప్యంగా ఉంచబడుతుంది. ఇప్పుడు మాట్లాడటానికి మంచి సమయమా?",
        Language.KANNADA.value: "ಹಲೋ, ನಾನು ಪ್ರಿಯಾ, AC Friends of the Court ನಿಂದ ಕರೆ ಮಾಡುತ್ತಿದ್ದೇನೆ. ನೀವು ಚೆನ್ನಾಗಿದ್ದೀರಿ ಎಂದು ಭಾವಿಸುತ್ತೇನೆ. ನಿಮ್ಮ ಪ್ರಕರಣಕ್ಕಾಗಿ ಕೆಲವು ಮುಖ್ಯ ಮಾಹಿತಿಯನ್ನು ಸಂಗ್ರಹಿಸಲು ನಾವು ಸಂಪರ್ಕಿಸುತ್ತಿದ್ದೇವೆ. ಇದಕ್ಕೆ ಕೆಲವೇ ನಿಮಿಷಗಳು ಬೇಕಾಗುತ್ತದೆ ಮತ್ತು ಎಲ್ಲಾ ಮಾಹಿತಿಯನ್ನು ಗೌಪ್ಯವಾಗಿ ಇರಿಸಲಾಗುವುದು. ಈಗ ಮಾತನಾಡಲು ಸೂಕ್ತ ಸಮಯವೇ?",
        Language.MALAYALAM.value: "ഹലോ, ഞാൻ പ്രിയ, AC Friends of the Court-ൽ നിന്ന് വിളിക്കുന്നു. നിങ്ങൾ സുഖമായിരിക്കുന്നുവെന്ന് പ്രതീക്ഷിക്കുന്നു. നിങ്ങളുടെ കേസിനായി ചില പ്രധാനപ്പെട്ട വിവരങ്ങൾ ശേഖരിക്കുന്നതിനാണ് ഞങ്ങൾ ബന്ധപ്പെടുന്നത്. ഇതിന് കുറച്ച് മിനിറ്റ് മാത്രമേ എടുക്കൂ, എല്ലാ വിവരങ്ങളും രഹസ്യമായി സൂക്ഷിക്കും. ഇപ്പോൾ സംസാരിക്കാൻ സൗകര്യപ്രദമായ സമയമാണോ?",
        Language.GUJARATI.value: "હેલો, હું પ્રિયા છું, AC Friends of the Court તરફથી કૉલ કરી રહી છું. આશા છે કે તમે સારા હશો. તમારા કેસ માટે કેટલીક મહત્વપૂર્ણ માહિતી એકત્રિત કરવા અમે સંપર્ક કરી રહ્યા છીએ. આમાં માત્ર થોડી જ મિનિટો લાગશે અને બધી માહિતી ગોપનીય રાખવામાં આવશે. શું અત્યારે વાત કરવાનો યોગ્ય સમય છે?",
        Language.PUNJABI.value: "ਹੈਲੋ, ਮੈਂ ਪ੍ਰਿਯਾ ਹਾਂ, AC Friends of the Court ਤੋਂ ਕਾਲ ਕਰ ਰਹੀ ਹਾਂ। ਉਮੀਦ ਹੈ ਕਿ ਤੁਸੀਂ ਠੀਕ ਹੋਵੋਗੇ। ਅਸੀਂ ਤੁਹਾਡੇ ਕੇਸ ਲਈ ਕੁਝ ਜ਼ਰੂਰੀ ਜਾਣਕਾਰੀ ਇਕੱਠੀ ਕਰਨ ਲਈ ਸੰਪਰਕ ਕਰ ਰਹੇ ਹਾਂ। ਇਸ ਵਿੱਚ ਕੁਝ ਹੀ ਮਿੰਟ ਲੱਗਣਗੇ ਅਤੇ ਸਾਰੀ ਜਾਣਕਾਰੀ ਗੁਪਤ ਰੱਖੀ ਜਾਵੇਗੀ। ਕੀ ਹੁਣ ਗੱਲ ਕਰਨ ਦਾ ਸਹੀ ਸਮਾਂ ਹੈ?",
        Language.BENGALI.value: "হ্যালো, আমি প্রিয়া, AC Friends of the Court থেকে কল করছি। আশা করি আপনি ভালো আছেন। আপনার মামলার জন্য কিছু গুরুত্বপূর্ণ তথ্য সংগ্রহ করতে আমরা যোগাযোগ করছি। এতে মাত্র কয়েক মিনিট লাগবে এবং সমস্ত তথ্য গোপনীয় রাখা হবে। এখন কথা বলার জন্য কি সুবিধাজনক সময়?",
        Language.MARATHI.value: "नमस्कार, मी प्रिया आहे, AC Friends of the Court कडून कॉल करत आहे. आशा आहे की तुम्ही बरे असाल. तुमच्या केसवर काही महत्त्वाची माहिती गोळा करण्यासाठी आम्ही संपर्क करत आहोत. यात फक्त काही मिनिटे लागतील आणि सर्व माहिती गोपनीय ठेवली जाईल. आता बोलण्यासाठी योग्य वेळ आहे का?",
        Language.ODIA.value: "ହେଲୋ, ମୁଁ ପ୍ରିୟା, AC Friends of the Court ରୁ କଲ୍ କରୁଛି। ଆଶା କରେ ଆପଣ ଭଲ ଅଛନ୍ତି। ଆପଣଙ୍କ ମାମଲା ପାଇଁ କିଛି ଗୁରୁତ୍ୱପୂର୍ଣ୍ଣ ସୂଚନା ସଂଗ୍ରହ କରିବାକୁ ଆମେ ସମ୍ପର୍କ କରୁଛୁ। ଏଥିରେ କେବଳ କିଛି ମିନିଟ୍ ଲାଗିବ ଏବଂ ସମସ୍ତ ସୂଚନା ଗୋପନୀୟ ରଖାଯିବ। ବର୍ତ୍ତମାନ କଥା ହେବାର ଉପଯୁକ୍ତ ସମୟ କି?",
    }

    # Default greeting in Hindi if language not found
    default_greeting = greetings[Language.HINDI.value]

    return greetings.get(language, default_greeting)
