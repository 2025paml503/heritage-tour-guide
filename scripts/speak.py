import re, torch, numpy as np
# compatibility shim: this torch build (2.16) removed torch.jit.script/trace, but transformers'
# VITS model still decorates helpers with @torch.jit.script, so importing VitsModel fails. Provide
# no-op stand-ins (the model works fine un-scripted) before importing transformers.
if not hasattr(torch.jit, "script"): torch.jit.script = lambda obj=None, *a, **k: obj if obj is not None else (lambda f: f)
if not hasattr(torch.jit, "trace"): torch.jit.trace = lambda obj=None, *a, **k: obj if obj is not None else (lambda f: f)
from transformers import VitsModel, AutoTokenizer
from IPython.display import Audio
TTS = {l: (AutoTokenizer.from_pretrained(f"facebook/mms-tts-{c}"), VitsModel.from_pretrained(f"facebook/mms-tts-{c}").eval()) for l, c in [("en", "eng"), ("hi", "hin")]}
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
HI = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस "
      "इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
      "इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()

def words(n, lang):
    if lang == "hi":
        if n < 100: return HI[n]
        if n < 1000: return HI[n // 100] + " सौ" + (" " + HI[n % 100] if n % 100 else "")
        return words(n // 1000, lang="hi") + " हज़ार" + (" " + words(n % 1000, lang="hi") if n % 1000 else "")
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000: return ONES[n // 100] + " hundred" + (" " + words(n % 100, lang="en") if n % 100 else "")
    return words(n // 1000, lang="en") + " thousand" + (" " + words(n % 1000, lang="en") if n % 1000 else "")

def normalise(text, lang):
    """digits, rupees and times -> spoken words (MMS-TTS has no digits)"""
    rs = "rupees" if lang == "en" else "रुपये"
    text = re.sub(r"(?i:Rs\.?|INR|₹)\s*(\d+)", lambda m: f"{words(int(m[1]), lang)} {rs}", text)
    def clock(m):
        h, mi = int(m[1]), int(m[2]); ap = "am" if h < 12 else "pm"
        if lang == "hi": return f"{words(h % 12 or 12, lang='hi')} बजकर {words(mi, lang='hi')} मिनट" if mi else f"{words(h % 12 or 12, lang='hi')} बजे"
        return f"{words(h % 12 or 12, lang='en')} {words(mi, lang='en') if mi else ''} {ap}"
    text = re.sub(r"\b(\d{1,2}):(\d{2})\b(?:\s*([ap]\.?m\.?))?", clock, text)   # absorb a following am/pm
    text = re.sub(r"\d+", lambda m: words(int(m[0]), lang), text)
    return re.sub(r"[+\-](?=\d)", "", text).replace("(", "") if lang == "hi" else re.sub(r"[^\w\s.,!?]", "", text)

@torch.no_grad()
def speak(text, lang):
    tok, model = TTS[lang]; torch.manual_seed(0)
    wav = model(**tok(normalise(text, lang), return_tensors="pt")).waveform[0].numpy()
    return wav, model.config.sampling_rate

if __name__ == "__main__":
    for lang in ("en", "hi"):
        txt = "Entry is Rs. 75 and it is open till 18:30"
        print(lang, normalise(txt, lang))
        print("  audio:", type(speak(txt, lang)).__name__)