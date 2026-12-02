from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import AsyncImage
from kivy.core.window import Window
import requests, random
from datetime import datetime, date

Window.clearcolor = (0.12, 0.09, 0.22, 1)

FIREBASE_URL = "https://qishloq-3a418-default-rtdb.europe-west1.firebasedatabase.app"
IS_ADMIN = False
CURRENT_USER = ""
CURRENT_TEL = ""

def send_sms(phone, code):
    p = phone.replace(" ", "").replace("+", "").replace("-", "")
    if len(p) == 9: p = "992" + p
    if not p.startswith("992"): p = "992" + p[-9:]
    msg = f"Коди тасдиқи барномаи Қишлоқ: {code}. Ба касе нагӯед!"
    try:
        requests.post("https://textbelt.com/text", data={"phone": f"+{p}", "message": msg, "key": "textbelt"}, timeout=10)
        return True
    except: pass
    try: requests.post(f"{FIREBASE_URL}/sms_codes.json", json={"tel": p, "code": code}, timeout=5)
    except: pass
    return False

def fb_get(table):
    try:
        r = requests.get(f"{FIREBASE_URL}/{table}.json", timeout=8)
        d = r.json()
        if not d: return []
        return [{"key": k, **v} if isinstance(v, dict) else {"key": k, "val": v} for k, v in d.items()]
    except: return []
def fb_post(table, d):
    try: requests.post(f"{FIREBASE_URL}/{table}.json", json=d, timeout=8)
    except: pass
def fb_put(table, key, d):
    try: requests.put(f"{FIREBASE_URL}/{table}/{key}.json", json=d, timeout=8)
    except: pass
def fb_get_village():
    try:
        r = requests.get(f"{FIREBASE_URL}/settings.json", timeout=5)
        d = r.json()
        if d and "qishloq_nom" in d: return d["qishloq_nom"]
    except: pass
    return "ҚИШЛОҚИ МО"
def fb_set_village(nom):
    try: requests.put(f"{FIREBASE_URL}/settings.json", json={"qishloq_nom": nom}, timeout=5)
    except: pass
def days_left(date_str):
    try:
        if "." in date_str: d = datetime.strptime(date_str, "%d.%m.%Y").date()
        else: d = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (d - date.today()).days
        if delta < 0: return "Гузашт"
        if delta == 0: return "🔴 ИМРӮЗ!"
        if delta == 1: return "🟡 ФАРДО!"
        return f"⏳ {delta} рӯз монд"
    except: return ""

# РАНГҲО - АЙНАН МИСЛИ РАСМҲО
GREEN = (0.1, 0.85, 0.3, 1); BLUE = (0.2, 0.6, 1, 1); ORANGE = (0.95, 0.5, 0.1, 1); WHITE = (1, 1, 1, 1); RED = (0.9, 0.2, 0.2, 1); DARK = (0.22, 0.18, 0.32, 1); DARK2 = (0.12, 0.09, 0.22, 1); PURPLE = (0.6, 0.2, 0.9, 1); PINK = (0.95, 0.3, 0.6, 1)
def styled_button(t, c=GREEN):
    return Button(text=t, font_size=17, size_hint_y=None, height=58, background_color=c, color=WHITE, bold=True, background_normal='')
def title_label(t):
    return Label(text=t, font_size=24, bold=True, color=WHITE, size_hint_y=None, height=40)
def input_styled(hint, password=False):
    return TextInput(hint_text=hint, multiline=False, password=password, font_size=16, background_normal='', background_color=DARK, foreground_color=WHITE, hint_text_color=(0.7,0.7,0.75,1), size_hint_y=None, height=52, padding=[14,14,14,14])
def nav_bar(manager, active):
    nav = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=4)
    for txt, scr in [("Хона","menu"),("Кор","job"),("Бозор","market"),("Паёмҳо","notif"),("Шахсӣ","aholi")]:
        b = Button(text=txt, font_size=13, background_normal='', background_color=GREEN if scr==active else DARK, color=WHITE, bold=True)
        b.bind(on_press=lambda x, s=scr: setattr(manager, 'current', s)); nav.add_widget(b)
    return nav

class BaseScreen(Screen): pass

# ============ 1. ЛОГИН - МИСЛИ РАСМИ БАҚАЙДГИРӢ ============
class LoginScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='login', **kwargs)
        lay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        lay.add_widget(AsyncImage(source="https://images.unsplash.com/photo-1500076656116-558758c991c1?w=800", size_hint_y=0.26))
        self.title_lbl = Label(text=fb_get_village(), font_size=30, bold=True, color=WHITE, size_hint_y=0.12)
        lay.add_widget(self.title_lbl)
        lay.add_widget(Label(text="✨ Барномаи қишлоқи мо - Онлайн 🌐", font_size=15, color=(0.8,0.8,0.8,1), size_hint_y=0.06))
        self.tel = input_styled("📱 Телефон"); self.parol = input_styled("🔒 Парол", True)
        lay.add_widget(self.tel); lay.add_widget(self.parol)
        self.msg = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.06); lay.add_widget(self.msg)
        b_reg = styled_button("📝 РЕГИСТРАЦИЯ", GREEN); b_reg.bind(on_press=lambda x: setattr(self.manager, 'current', 'register')); lay.add_widget(b_reg)
        b1 = styled_button("➡️ ВОРИД ШУДАН", BLUE); b1.bind(on_press=self.login); lay.add_widget(b1)
        b3 = styled_button("👑 ВОРИД ШУДАН ҲАМЧУН РАИСИ МАҲАЛЛА", ORANGE); b3.bind(on_press=lambda x: setattr(self.manager, 'current', 'rais_login')); lay.add_widget(b3)
        forgot = Button(text="Пароламро фаромӯш кардам? 🔑 Иваз кардан", font_size=14, size_hint_y=None, height=42, background_normal='', background_color=(0,0,0,0), color=(0.5,1,0.6,1), bold=True)
        forgot.bind(on_press=lambda x: setattr(self.manager, 'current', 'forgot')); lay.add_widget(forgot)
        self.add_widget(lay)
    def login(self, x):
        global IS_ADMIN, CURRENT_USER, CURRENT_TEL
        self.msg.text = "Пайвастшавӣ..."
        for r in fb_get("aholi"):
            if r.get("telefon") == self.tel.text and r.get("parol") == self.parol.text:
                IS_ADMIN = False; CURRENT_USER = f"{r.get('nom','')} {r.get('familiya','')}"; CURRENT_TEL = self.tel.text
                self.manager.current = 'menu'; return
        self.msg.text = "Ном ё парол нодуруст!"
    def on_pre_enter(self): self.title_lbl.text = fb_get_village()

# ============ 2. РАИС ЛОГИН ============
class RaisLoginScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='rais_login', **kwargs)
        lay = BoxLayout(orientation='vertical', padding=30, spacing=15)
        lay.add_widget(Label(text="👑 ВОРИДИ РАИСИ МАҲАЛЛА", font_size=26, bold=True, color=WHITE))
        self.tel = input_styled("📱 Телефони Раис"); self.p = input_styled("🔒 Пароли Раис", True)
        lay.add_widget(self.tel); lay.add_widget(self.p)
        self.msg = Label(text="", color=(1,0.3,0.3,1)); lay.add_widget(self.msg)
        b = styled_button("Ворид ҳамчун Раис 👑", ORANGE); b.bind(on_press=self.check); lay.add_widget(b)
        reg = styled_button("📝 Регистрацияи Раис - Агар нав бошӣ", GREEN)
        reg.bind(on_press=lambda x: setattr(self.manager, 'current', 'rais_register')); lay.add_widget(reg)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'login')); lay.add_widget(back)
        self.add_widget(lay)
    def check(self, x):
        global IS_ADMIN, CURRENT_USER, CURRENT_TEL
        for r in fb_get("rais"):
            if r.get("telefon") == self.tel.text and r.get("parol") == self.p.text:
                IS_ADMIN = True; CURRENT_USER = f"РАИСИ МАҲАЛЛА - {r.get('nom','')}"; CURRENT_TEL = self.tel.text
                self.manager.current = 'menu'; return
        self.msg.text = "Телефон ё пароли Раис нодуруст!\nАввал Регистрацияи Раис кун!"

# ============ 3. РАИС РЕГИСТРАЦИЯ ============
class RaisRegisterScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='rais_register', **kwargs)
        self.sms_code = ""
        lay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        lay.add_widget(Label(text="👑 РЕГИСТРАЦИЯИ РАИСИ МАҲАЛЛА", font_size=24, bold=True, color=WHITE, size_hint_y=0.12))
        lay.add_widget(Label(text="Раис худаш регистрация мекунад ва пароли худашро мемонад", font_size=13, color=(0.8,0.8,0.8,1), size_hint_y=0.07))
        self.nom = input_styled("👤 Ном"); lay.add_widget(self.nom)
        self.fam = input_styled("👤 Насаб"); lay.add_widget(self.fam)
        self.tel = input_styled("📱 Телефон: 935123456"); lay.add_widget(self.tel)
        self.parol = input_styled("🔒 Парол мондан", True); lay.add_widget(self.parol)
        self.parol2 = input_styled("🔒 Паролро дубора навиш", True); lay.add_widget(self.parol2)
        lay.add_widget(Label(text="📩 SMS Подтверждения - Код ба рақами Раис меравад:", font_size=14, bold=True, size_hint_y=0.07, color=WHITE))
        send_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=52, spacing=5)
        self.code_in = input_styled("Код: ____"); send_box.add_widget(self.code_in)
        send_btn = styled_button("Код фиристон 📩", BLUE); send_btn.bind(on_press=self.send_code); send_box.add_widget(send_btn)
        lay.add_widget(send_box)
        self.sms_info = Label(text="", color=(0.5,1,0.6,1), size_hint_y=0.08); lay.add_widget(self.sms_info)
        b = styled_button("Регистрацияи Раис ✅", ORANGE); b.bind(on_press=self.save); lay.add_widget(b)
        self.msg = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.07); lay.add_widget(self.msg)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'rais_login')); lay.add_widget(back)
        self.add_widget(lay)
    def send_code(self, x):
        if len(self.tel.text) < 9: self.sms_info.text = "❌ Телефонро дуруст навиш!"; return
        self.sms_code = str(random.randint(1000, 9999))
        send_sms(self.tel.text, self.sms_code)
        self.sms_info.text = f"✅ Код ба {self.tel.text} фиристода шуд!\n[Санҷиш: Коди ту {self.sms_code}]"
    def save(self, x):
        if not self.nom.text or not self.tel.text or not self.parol.text: self.msg.text = "Ном, Телефон, Парол ҳатмӣ!"; return
        if self.parol.text != self.parol2.text: self.msg.text = "❌ Паролҳо як хел нестанд!"; return
        if self.code_in.text != self.sms_code or not self.sms_code: self.msg.text = "❌ Код нодуруст! Аввал Код фиристон."; return
        fb_post("rais", {"nom": self.nom.text, "familiya": self.fam.text, "telefon": self.tel.text, "parol": self.parol.text})
        self.msg.text = "✅ Табрик! Раис регистрация шуд."; self.manager.current = 'rais_login'

# ============ 4. РЕГИСТРАЦИЯ - ҲАМААШ НАВИШТАН ============
class RegisterScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='register', **kwargs)
        self.sms_code = ""
        sc = ScrollView(); lay = BoxLayout(orientation='vertical', padding=15, spacing=8, size_hint_y=None); lay.bind(minimum_height=lay.setter('height'))
        lay.add_widget(Label(text="🌿  QISHLOQ", font_size=28, bold=True, color=(0.5,1,0.6,1), size_hint_y=None, height=40))
        lay.add_widget(Label(text="📝 РЕГИСТРАЦИЯ", font_size=26, bold=True, color=WHITE, size_hint_y=None, height=38))
        self.nom = input_styled("👤 Ном"); lay.add_widget(self.nom)
        self.fam = input_styled("👤 Насаб"); lay.add_widget(self.fam)
        self.yosh = input_styled("🎂 Сину сол: масалан 25"); lay.add_widget(self.yosh)
        self.sathi = input_styled("💍 Сатҳи оилавӣ: Оиладор / Муҷаррад"); lay.add_widget(self.sathi)
        self.farzand = input_styled("👶 Чанд фарзанд дорӣ? масалан 2"); lay.add_widget(self.farzand)
        self.khona = input_styled("🏠 Хонаи чанд? масалан Хонаи 12"); lay.add_widget(self.khona)
        self.tel = input_styled("📱 Телефон: 935123456"); lay.add_widget(self.tel)
        self.parol = input_styled("🔒 Парол мондан", True); lay.add_widget(self.parol)
        lay.add_widget(Label(text="📩 SMS Подтверждения - Код ба рақами ту меравад:", font_size=14, bold=True, size_hint_y=None, height=30, color=WHITE))
        send_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=52, spacing=5)
        self.code_in = input_styled("Код: ____"); send_box.add_widget(self.code_in)
        send_btn = styled_button("Код фиристон 📩", BLUE); send_btn.bind(on_press=self.send_code); send_box.add_widget(send_btn)
        lay.add_widget(send_box)
        self.sms_info = Label(text="", color=(0.5,1,0.6,1), size_hint_y=None, height=40); lay.add_widget(self.sms_info)
        b = styled_button("Регистрация кардан ✅", GREEN); b.bind(on_press=self.save); lay.add_widget(b)
        self.msg = Label(text="", color=(1,0.3,0.3,1), size_hint_y=None, height=30); lay.add_widget(self.msg)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'login')); lay.add_widget(back)
        sc.add_widget(lay); self.add_widget(sc)
    def send_code(self, x):
        if len(self.tel.text) < 9: self.sms_info.text = "❌ Телефонро дуруст навиш!"; return
        self.sms_code = str(random.randint(1000, 9999))
        send_sms(self.tel.text, self.sms_code)
        self.sms_info.text = f"✅ Код ба {self.tel.text} фиристода шуд!\n[Санҷиш: Коди ту {self.sms_code}]"
    def save(self, x):
        if not self.nom.text or not self.tel.text or not self.parol.text:
            self.msg.text = "Ном, Телефон, Парол ҳатмӣ!"; return
        if self.code_in.text != self.sms_code or not self.sms_code:
            self.msg.text = "❌ Код нодуруст! Аввал 'Код фиристон'-ро пахш кун ва кодро зан."; return
        fb_post("aholi", {"nom": self.nom.text, "familiya": self.fam.text, "yosh": self.yosh.text, "oilador": self.sathi.text, "farzand": self.farzand.text, "khona": self.khona.text, "telefon": self.tel.text, "parol": self.parol.text})
        self.msg.text = "✅ Табрик! SMS тасдиқ шуд, регистрация шудӣ."; self.manager.current = 'login'

# ============ 5. ФАРОМӮШ ============
class ForgotScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='forgot', **kwargs)
        self.sms_code = ""; self.found_user = None; self.found_rais = False
        lay = BoxLayout(orientation='vertical', padding=20, spacing=10)
        lay.add_widget(Label(text="🔑 БАРҚАРОР КАРДАНИ ПАРОЛ", font_size=24, bold=True, color=WHITE, size_hint_y=0.12))
        lay.add_widget(Label(text="Телефонатро навиш, код ба SMS меравад", font_size=14, size_hint_y=0.07, color=(0.8,0.8,0.8,1)))
        self.tel = input_styled("📱 Телефон: 935123456"); lay.add_widget(self.tel)
        b1 = styled_button("Код фиристон 📩", BLUE); b1.bind(on_press=self.send_code); lay.add_widget(b1)
        self.info = Label(text="", color=(0.5,1,0.6,1), size_hint_y=0.12); lay.add_widget(self.info)
        self.code_in = input_styled("Кодро аз SMS навиш: ____"); lay.add_widget(self.code_in)
        self.new_parol = input_styled("Пароли нав", True); lay.add_widget(self.new_parol)
        b2 = styled_button("Паролро иваз кун ✅", GREEN); b2.bind(on_press=self.reset); lay.add_widget(b2)
        self.msg = Label(text="", color=(1,0.3,0.3,1), size_hint_y=0.08); lay.add_widget(self.msg)
        back = styled_button("Бозгашт", (0.6,0.6,0.6,1)); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'login')); lay.add_widget(back)
        self.add_widget(lay)
    def send_code(self, x):
        for r in fb_get("aholi"):
            if r.get("telefon") == self.tel.text:
                self.found_user = r; self.found_rais = False; self.sms_code = str(random.randint(1000, 9999)); send_sms(self.tel.text, self.sms_code)
                self.info.text = f"✅ Код ба {self.tel.text} фиристода шуд!\n[Санҷиш: Коди ту {self.sms_code}]"; return
        for r in fb_get("rais"):
            if r.get("telefon") == self.tel.text:
                self.found_user = r; self.found_rais = True; self.sms_code = str(random.randint(1000, 9999)); send_sms(self.tel.text, self.sms_code)
                self.info.text = f"✅ Код ба Раис {self.tel.text} фиристода шуд!\n[Санҷиш: Коди ту {self.sms_code}]"; return
        self.info.text = "❌ Ин телефон ёфт нашуд!"
    def reset(self, x):
        if not self.found_user: self.msg.text = "Аввал код гир!"; return
        if self.code_in.text != self.sms_code: self.msg.text = "❌ Код нодуруст!"; return
        if len(self.new_parol.text) < 4: self.msg.text = "Парол камаш 4 ҳарф бошад!"; return
        d = dict(self.found_user); d.pop("key", None); d["parol"] = self.new_parol.text
        table = "rais" if self.found_rais else "aholi"
        fb_put(table, self.found_user.get("key"), d)
        self.msg.text = "✅ Парол иваз шуд!"; self.manager.current = 'login'

# ============ 6. МЕНЮ / ХОНА - АЙНАН МИСЛИ РАСМИ ХОНА ============
class MenuScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='menu', **kwargs)
        main = BoxLayout(orientation='vertical', padding=12, spacing=10)
        head = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        head.add_widget(Label(text="QISHLOQ", font_size=30, bold=True, color=WHITE))
        head.add_widget(Label(text="🔍", font_size=22, color=WHITE)); head.add_widget(Label(text="🔔", font_size=22, color=WHITE))
        main.add_widget(head)
        sc = ScrollView(); grid = GridLayout(cols=1, spacing=12, size_hint_y=None); grid.bind(minimum_height=grid.setter('height'))
        self.title = Label(text=fb_get_village(), font_size=22, bold=True, color=WHITE, size_hint_y=None, height=30); grid.add_widget(self.title)
        self.who = Label(text="", font_size=14, color=(0.8,0.8,0.8,1), size_hint_y=None, height=22); grid.add_widget(self.who)
        grid.add_widget(Label(text="ҲИКОЯҲО", font_size=14, bold=True, color=WHITE, size_hint_y=None, height=20))
        stories = BoxLayout(orientation='horizontal', size_hint_y=None, height=85, spacing=8)
        for nom in ["Ҳикояи ту","Деҳқонон","Майдонҳо","Мутахассисон","Бозор"]:
            stories.add_widget(Button(text=f"👤\n{nom}", font_size=12, bold=True, background_normal='', background_color=DARK, color=WHITE))
        grid.add_widget(stories)
        box1 = BoxLayout(orientation='vertical', padding=12, spacing=4, size_hint_y=None, height=110)
        t1 = BoxLayout(orientation='horizontal', size_hint_y=None, height=30); t1.add_widget(Label(text="Маълумоти имрӯза", font_size=18, bold=True, color=WHITE)); t1.add_widget(Label(text="22°C • Соф", font_size=13, color=WHITE)); box1.add_widget(t1)
        box1.add_widget(Label(text="Ҳосили мавсимӣ • +12% ҳосил", font_size=13, color=(0.8,0.8,0.8,1), size_hint_y=None, height=20))
        box1.add_widget(Label(text="📈  Дар тренд", font_size=13, bold=True, color=(0.7,1,0.75,1), size_hint_y=None, height=24)); grid.add_widget(box1)
        box2 = BoxLayout(orientation='vertical', padding=12, spacing=4, size_hint_y=None, height=130)
        box2.add_widget(Label(text="Навори Ҷамоат", font_size=18, bold=True, color=WHITE, size_hint_y=None, height=26))
        box2.add_widget(Label(text="Бекзод  •  2 соат пеш • Қишлоқи наздик", font_size=13, color=(0.8,0.8,0.8,1), size_hint_y=None, height=20))
        box2.add_widget(Label(text="Системаи нави обёрӣ хуб кор мекунад 🌿", font_size=14, color=WHITE, size_hint_y=None, height=22))
        box2.add_widget(Label(text="♡ 128    💬 24    ↗ 11", font_size=14, color=WHITE, size_hint_y=None, height=24)); grid.add_widget(box2)
        self.edit_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=52, spacing=5)
        self.new_name = input_styled("Номи нави қишлоқ..."); self.edit_box.add_widget(self.new_name)
        sb = styled_button("Иваз 💾", ORANGE); sb.bind(on_press=self.change_name); self.edit_box.add_widget(sb); grid.add_widget(self.edit_box)
        for txt, scr, col in [("🔔 Уведомленияи ман", "notif", RED), ("👥 Аҳолии қишлоқ", "aholi", BLUE), ("📰 Навгониҳо", "news", GREEN), ("🎉 Чорабиниҳо", "event", ORANGE), ("💍 Тӯй / Маърака", "tuy", BLUE), ("💡 Пул: Свет / Об / Навсозӣ", "tolov", GREEN), ("🛒 Бозор: Фурӯш", "market", ORANGE), ("💼 Кор", "job", BLUE)]:
            b = styled_button(txt, col); b.bind(on_press=lambda x, s=scr: setattr(self.manager, 'current', s)); grid.add_widget(b)
        out = styled_button("Баромадан", (0.6,0.6,0.6,1)); out.bind(on_press=lambda x: setattr(self.manager, 'current', 'login')); grid.add_widget(out)
        sc.add_widget(grid); main.add_widget(sc)
        main.add_widget(nav_bar(self.manager, 'menu'))
        self.add_widget(main)
    def on_pre_enter(self):
        self.title.text = fb_get_village()
        cnt = len([n for n in fb_get("notif") if n.get("to_tel") == CURRENT_TEL or n.get("to_name") == CURRENT_USER])
        self.who.text = f"👋 {CURRENT_USER} {'👑 РАИС' if IS_ADMIN else ''}  |  🔔 {cnt} хабар"
        self.edit_box.opacity = 1 if IS_ADMIN else 0; self.edit_box.disabled = not IS_ADMIN
    def change_name(self, x):
        if self.new_name.text: fb_set_village(self.new_name.text); self.title.text = self.new_name.text; self.new_name.text = ""

class NotifScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='notif', **kwargs)
        lay = BoxLayout(orientation='vertical', padding=10, spacing=6)
        lay.add_widget(title_label("🔔 УВЕДОМЛЕНИЯИ МАН"))
        sc = ScrollView(size_hint_y=0.75); self.lbl = Label(text="", size_hint_y=None, height=600, text_size=(350, None), halign='left', valign='top', color=WHITE)
        sc.add_widget(self.lbl); lay.add_widget(sc)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); lay.add_widget(back)
        self.add_widget(lay)
    def on_pre_enter(self):
        txt = ""
        for n in fb_get("notif"):
            if n.get("to_tel") == CURRENT_TEL or n.get("to_name") == CURRENT_USER or CURRENT_USER.startswith("РАИС"): txt += f"📩 {n.get('matn','')}\n\n"
        self.lbl.text = txt if txt else "Ҳоло хабар нест"; self.lbl.height = max(600, len(txt.split("\n"))*22)

class AholiScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='aholi', **kwargs)
        lay = BoxLayout(orientation='vertical', padding=10, spacing=6)
        lay.add_widget(title_label("👥 АҲОЛИИ ҚИШЛОҚ"))
        lay.add_widget(Label(text="Ҳамаи одамонро ҳама мебинад 🌐", font_size=13, color=(0.8,0.8,0.8,1), size_hint_y=None, height=22))
        self.search = input_styled("🔍 Ҷустуҷӯ..."); self.search.bind(text=lambda i, v: self.refresh(v)); lay.add_widget(self.search)
        sc = ScrollView(size_hint_y=0.65); self.lbl = Label(text="", size_hint_y=None, height=600, text_size=(350, None), halign='left', valign='top', font_size=15, color=WHITE)
        sc.add_widget(self.lbl); lay.add_widget(sc)
        ref = styled_button("Навсозӣ 🔄", GREEN); ref.bind(on_press=lambda x: self.refresh("")); lay.add_widget(ref)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); lay.add_widget(back)
        self.add_widget(lay)
    def on_pre_enter(self): self.refresh("")
    def refresh(self, q):
        data = fb_get("aholi")
        txt = f"👥 Ҷамъ: {len(data)} нафар\n\n"
        for r in data:
            fn = f"{r.get('nom','')} {r.get('familiya','')}"
            if q and q.lower() not in fn.lower(): continue
            txt += f"┌─────────────────\n👤 {fn}\n🎂 Сину сол: {r.get('yosh','')}\n💍 Сатҳи оилавӣ: {r.get('oilador','')}\n👶 Фарзанд: {r.get('farzand','')}\n🏠 Хонаи: {r.get('khona','')} | 📞 {r.get('telefon','')}\n└─────────────────\n\n"
        self.lbl.text = txt; self.lbl.height = max(600, len(txt.split("\n"))*20)

class EventScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='event', **kwargs)
        self.selected = []
        lay = BoxLayout(orientation='vertical', padding=10, spacing=6)
        lay.add_widget(title_label("🎉 ЧОРАБИНИҲО"))
        self.event_name = input_styled("Номи чорабини: Ҳашар"); lay.add_widget(self.event_name)
        lay.add_widget(Label(text="📅 Рӯзи чорабини:", font_size=14, bold=True, size_hint_y=None, height=22, color=WHITE))
        date_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=52, spacing=5)
        self.event_date = input_styled("07.12.2026"); date_box.add_widget(self.event_date)
        tb = styled_button("Имрӯз", BLUE); tb.bind(on_press=lambda x: setattr(self.event_date, 'text', date.today().strftime("%d.%m.%Y"))); date_box.add_widget(tb)
        lay.add_widget(date_box)
        self.info = Label(text="", font_size=13, size_hint_y=None, height=22, color=WHITE); lay.add_widget(self.info)
        lay.add_widget(Label(text="👇 Одамҳоро интихоб кун:", font_size=14, size_hint_y=None, height=22, color=WHITE))
        sc = ScrollView(size_hint_y=0.28); self.grid = GridLayout(cols=1, size_hint_y=None, spacing=5); self.grid.bind(minimum_height=self.grid.setter('height'))
        sc.add_widget(self.grid); lay.add_widget(sc)
        self.save_btn = styled_button("Сабт (Раис) ✅", ORANGE); self.save_btn.bind(on_press=self.save); lay.add_widget(self.save_btn)
        sc2 = ScrollView(size_hint_y=0.28); self.lbl = Label(text="", size_hint_y=None, height=400, text_size=(350, None), halign='left', valign='top', color=WHITE)
        sc2.add_widget(self.lbl); lay.add_widget(sc2)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); lay.add_widget(back)
        self.add_widget(lay)
    def on_pre_enter(self):
        self.info.text = "Раис интихоб мекунад ✅" if IS_ADMIN else "Шумо фақат мебинед"
        self.event_name.disabled = not IS_ADMIN; self.event_date.disabled = not IS_ADMIN; self.save_btn.disabled = not IS_ADMIN
        self.refresh_people(); self.refresh_events()
    def refresh_people(self):
        self.grid.clear_widgets()
        for r in fb_get("aholi"):
            fn = f"{r.get('nom','')} {r.get('familiya','')}"; tel = r.get('telefon','')
            btn = Button(text=f"☐ {fn}", size_hint_y=None, height=45, background_normal='', background_color=DARK, color=WHITE)
            btn.bind(on_press=lambda x, n=fn, t=tel, b=btn: self.toggle(n, t, b)); btn.disabled = not IS_ADMIN; self.grid.add_widget(btn)
    def toggle(self, n, t, btn):
        if not IS_ADMIN: return
        item = (n, t)
        if item in self.selected: self.selected.remove(item); btn.text = f"☐ {n}"; btn.background_color = DARK
        else: self.selected.append(item); btn.text = f"✅ {n}"; btn.background_color = (0.4,1,0.4,1)
    def save(self, x):
        if not IS_ADMIN or not self.event_name.text or not self.event_date.text: return
        fb_post("chorabini", {"nom": self.event_name.text, "date": self.event_date.text, "ishtirokchiyon": ", ".join([n for n, t in self.selected]) if self.selected else "Ҳама"})
        for n, t in self.selected:
            fb_post("notif", {"to_name": n, "to_tel": t, "matn": f"🔔 {n}! Рӯзи {self.event_date.text} чорабини '{self.event_name.text}' аст. {days_left(self.event_date.text)} - Ҳатман ҳозир шав! - Раис"})
        self.selected = []; self.refresh_people(); self.refresh_events()
    def refresh_events(self):
        txt = ""
        for r in fb_get("chorabini"): txt += f"📌 {r.get('nom','')}\n📅 {r.get('date','')} | {days_left(r.get('date',''))}\n👥 {r.get('ishtirokchiyon','')}\n\n"
        self.lbl.text = txt; self.lbl.height = max(400, len(txt.split("\n"))*22)

class TolovScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='tolov', **kwargs)
        lay = BoxLayout(orientation='vertical', padding=10, spacing=6)
        lay.add_widget(title_label("💡 ПУЛ: СВЕТ / ОБ / НАВСОЗӢ"))
        self.nom = input_styled("Номи шахс..."); self.navi = input_styled("Свет / Об / Навсозӣ")
        self.dod = TextInput(hint_text="Чанд сум дод?", input_filter='int', size_hint_y=None, height=52, background_normal='', background_color=DARK, foreground_color=WHITE, hint_text_color=(0.7,0.7,0.75,1))
        self.qarzdor = TextInput(hint_text="Чанд сум қарздор?", input_filter='int', size_hint_y=None, height=52, background_normal='', background_color=DARK, foreground_color=WHITE, hint_text_color=(0.7,0.7,0.75,1))
        for w in [self.nom, self.navi, self.dod, self.qarzdor]: lay.add_widget(w)
        self.save_btn = styled_button("Сабт ✅ (Раис)", GREEN); self.save_btn.bind(on_press=self.save); lay.add_widget(self.save_btn)
        sc = ScrollView(size_hint_y=0.5); self.lbl = Label(text="", size_hint_y=None, height=600, text_size=(350, None), halign='left', valign='top', color=WHITE)
        sc.add_widget(self.lbl); lay.add_widget(sc)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); lay.add_widget(back)
        self.add_widget(lay)
    def on_pre_enter(self):
        for w in [self.nom, self.navi, self.dod, self.qarzdor, self.save_btn]: w.disabled = not IS_ADMIN
        self.refresh()
    def save(self, x):
        if not IS_ADMIN: return
        fb_post("tolov", {"nom": self.nom.text, "navi": self.navi.text, "dod": int(self.dod.text or 0), "qarzdor": int(self.qarzdor.text or 0)}); self.refresh()
    def refresh(self):
        txt = ""; jd = 0; jq = 0
        for r in fb_get("tolov"):
            st = "✅ ДОД" if int(r.get('qarzdor', 0)) == 0 else "❌ ҚАРЗДОР"
            txt += f"{st} {r.get('nom','')} | {r.get('navi','')}\n💰 Дод: {r.get('dod',0)} | Қарз: {r.get('qarzdor',0)}\n\n"
            jd += int(r.get('dod', 0)); jq += int(r.get('qarzdor', 0))
        txt += f"\nҶАМЪ: Дод: {jd} сом | Қарз: {jq} сом"; self.lbl.text = txt; self.lbl.height = max(600, len(txt.split("\n"))*22)

# ============ БОЗОР - АЙНАН МИСЛИ РАСМИ БОЗОР ============
class MarketScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='market', **kwargs)
        main = BoxLayout(orientation='vertical', padding=12, spacing=10)
        main.add_widget(Label(text="ҚИШЛОҚ  •  Бозор", font_size=24, bold=True, color=WHITE, size_hint_y=None, height=36))
        main.add_widget(Label(text="Эълонҳои назди ту • Душанбе", font_size=15, color=(0.7,0.7,0.75,1), size_hint_y=None, height=22))
        self.search = input_styled("🔍 Ҷустуҷӯ: хона, мошин, телефон..."); main.add_widget(self.search)
        cats = BoxLayout(orientation='horizontal', size_hint_y=None, height=44, spacing=8)
        for name in ["Ҳама","Хона","Мошин","Телефон"]:
            cats.add_widget(Button(text=name, font_size=15, bold=True, background_normal='', background_color=PURPLE if name=="Ҳама" else DARK, color=WHITE))
        main.add_widget(cats)
        self.title_in = input_styled("Чӣ мефурӯшӣ?"); self.price = TextInput(hint_text="Нарх (сом)", input_filter='int', size_hint_y=None, height=52, background_normal='', background_color=DARK, foreground_color=WHITE, hint_text_color=(0.7,0.7,0.75,1))
        self.desc = input_styled("Характеристика..."); self.img = input_styled("Линки сурат")
        for w in [self.title_in, self.price, self.desc, self.img]: main.add_widget(w)
        b = styled_button("Эълон мондан 📸", GREEN); b.bind(on_press=self.add_item); main.add_widget(b)
        sc = ScrollView(size_hint_y=0.45); self.grid = GridLayout(cols=1, size_hint_y=None, spacing=10); self.grid.bind(minimum_height=self.grid.setter('height'))
        sc.add_widget(self.grid); main.add_widget(sc)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); main.add_widget(back)
        main.add_widget(nav_bar(self.manager, 'market'))
        self.add_widget(main)
    def on_pre_enter(self): self.refresh()
    def add_item(self, x):
        if not self.title_in.text: return
        fb_post("market", {"title": self.title_in.text, "price": self.price.text, "desc": self.desc.text, "img": self.img.text, "owner": CURRENT_USER, "status": "Фурӯшда аст"}); self.refresh()
    def refresh(self):
        self.grid.clear_widgets()
        for r in fb_get("market"):
            box = BoxLayout(orientation='vertical', size_hint_y=None, height=260, spacing=4)
            if r.get("img"): box.add_widget(AsyncImage(source=r.get("img"), size_hint_y=0.55))
            box.add_widget(Label(text=f"{r.get('title','')} - {r.get('price','')} сом", font_size=16, bold=True, size_hint_y=None, height=28, color=WHITE))
            box.add_widget(Label(text=f"{r.get('desc','')}\nСоҳиб: {r.get('owner','')} | {r.get('status','')}", font_size=13, size_hint_y=None, height=40, color=(0.8,0.8,0.8,1)))
            if r.get("owner") == CURRENT_USER or IS_ADMIN:
                tb = Button(text="Фурӯхта шуд ✅" if r.get("status") != "Фурӯхта шуд" else "Боз ба фурӯш", size_hint_y=None, height=40, background_normal='', background_color=ORANGE, color=WHITE)
                tb.bind(on_press=lambda x, k=r.get("key"), d=dict(r): self.toggle_status(k, d)); box.add_widget(tb)
            self.grid.add_widget(box)
    def toggle_status(self, key, d):
        d["status"] = "Фурӯхта шуд" if d.get("status") != "Фурӯхта шуд" else "Фурӯшда аст"; d.pop("key", None); fb_put("market", key, d); self.refresh()

# ============ КОР - АЙНАН МИСЛИ РАСМИ КОР ============
class JobScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(name='job', **kwargs)
        main = BoxLayout(orientation='vertical', padding=14, spacing=10)
        main.add_widget(Label(text="ҚИШЛОҚ", font_size=28, bold=True, color=(0.7,1,0.75,1), size_hint_y=None, height=36))
        self.search = input_styled("🔍 Кор, ҷой, ё касб ҷустуҷӯ кун..."); main.add_widget(self.search)
        filt = BoxLayout(orientation='horizontal', size_hint_y=None, height=44, spacing=6)
        for txt, col in [("Ҳама",GREEN),("Пурра",DARK),("Дурдаст",DARK),("Наздик",DARK)]: filt.add_widget(Button(text=txt, font_size=14, bold=True, background_normal='', background_color=col, color=WHITE))
        main.add_widget(filt)
        up = BoxLayout(orientation='horizontal', size_hint_y=None, height=30); up.add_widget(Label(text="Эълонҳои Кор", font_size=18, bold=True, color=WHITE)); up.add_widget(Label(text="12 нав имрӯз", font_size=14, color=(0.7,1,0.75,1), bold=True)); main.add_widget(up)
        self.title_in = input_styled("Кадом кор?"); self.salary = input_styled("Маош: Чанд сом?"); self.desc = input_styled("Маълумот...")
        for w in [self.title_in, self.salary, self.desc]: main.add_widget(w)
        b = styled_button("Кор эълон кардан", GREEN); b.bind(on_press=self.add_job); main.add_widget(b)
        sc = ScrollView(size_hint_y=0.55); self.lbl = Label(text="", size_hint_y=None, height=600, text_size=(350, None), halign='left', valign='top', color=WHITE)
        sc.add_widget(self.lbl); main.add_widget(sc)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); main.add_widget(back)
        main.add_widget(nav_bar(self.manager, 'job'))
        self.add_widget(main)
    def on_pre_enter(self): self.refresh()
    def add_job(self, x):
        if not self.title_in.text: return
        fb_post("job", {"title": self.title_in.text, "salary": self.salary.text, "desc": self.desc.text, "owner": CURRENT_USER}); self.refresh()
    def refresh(self):
        txt = "🔥 ГАРМ  •  Ронанда - 1200$ / моҳ  •  Тошкент\n🔥 Сохтмончӣ - 1500$ / моҳ  •  Самарқанд\n🔥 Ошпаз - 900$ / моҳ  •  Бухоро\n🔥 Омӯзгор - 1100$ / моҳ  •  Андиҷон\n\n"
        for r in fb_get("job"): txt += f"💼 {r.get('title','')} - {r.get('salary','')} сом\n📝 {r.get('desc','')}\n👤 {r.get('owner','')}\n\n"
        self.lbl.text = txt; self.lbl.height = max(600, len(txt.split("\n"))*22)

# ============ ТӮЙ + ЯНГИЛИК - АЙНАН МИСЛИ РАСМИ ТӮЙ ============
class SimpleTextScreen(BaseScreen):
    def __init__(self, title, name, table, **kwargs):
        super().__init__(name=name, **kwargs)
        self.table = table
        main = BoxLayout(orientation='vertical', padding=14, spacing=10)
        if name == 'tuy':
            main.add_widget(Label(text="ҚИШЛОҚ", font_size=28, bold=True, color=(1,0.8,0.4,1), size_hint_y=None, height=36))
            main.add_widget(Label(text="Тӯй ва Чорабиниҳо", font_size=30, bold=True, color=WHITE, size_hint_y=None, height=38))
            main.add_widget(Label(text="Нақша  •  Ҷашн  •  Ҳамроҳӣ", font_size=15, color=(1,0.6,0.6,1), size_hint_y=None, height=22))
            box1 = BoxLayout(orientation='vertical', padding=14, spacing=6, size_hint_y=None, height=170)
            box1.add_widget(Label(text="ИНТИХОБШУДА", font_size=12, bold=True, color=(1,0.8,0.4,1), size_hint_y=None, height=20))
            box1.add_widget(Label(text="Тӯйи Софӣ ва Амир", font_size=24, bold=True, color=WHITE, size_hint_y=None, height=32))
            box1.add_widget(Label(text="📅  21 Сен 2026  •  5:30", font_size=14, color=WHITE, size_hint_y=None, height=22))
            box1.add_widget(Label(text="📍  Боғи Тошкент", font_size=14, color=WHITE, size_hint_y=None, height=22))
            box1.add_widget(Button(text="Иштирок мекунам", size_hint_y=None, height=44, background_normal='', background_color=(1,0.8,0.4,1), color=(0,0,0,1), bold=True))
            main.add_widget(box1)
            main.add_widget(Label(text="Чорабиниҳои наздик  •  Зодрӯзи Акмал - 5 Окт  •  Номзадии Дилноза ва Ҷасур - 12 Окт", font_size=13, color=(0.8,0.8,0.8,1), size_hint_y=None, height=28))
        else:
            main.add_widget(title_label(title))
        self.date_in = input_styled("Рӯз: 10.12.2026"); main.add_widget(self.date_in)
        self.inp = TextInput(hint_text="Ин ҷо нависед...", size_hint_y=None, height=60, background_normal='', background_color=DARK, foreground_color=WHITE, hint_text_color=(0.7,0.7,0.75,1)); main.add_widget(self.inp)
        b = styled_button("Дар лента мондан", GREEN); b.bind(on_press=self.save); main.add_widget(b)
        sc = ScrollView(size_hint_y=0.55); self.lbl = Label(text="", size_hint_y=None, height=500, text_size=(350, None), halign='left', valign='top', color=WHITE)
        sc.add_widget(self.lbl); main.add_widget(sc)
        back = styled_button("Бозгашт", BLUE); back.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu')); main.add_widget(back)
        main.add_widget(Button(text="+ Эҷод кардан", size_hint_y=None, height=44, background_normal='', background_color=PINK if name=='tuy' else GREEN, bold=True))
        self.add_widget(main)
    def on_pre_enter(self): self.refresh()
    def save(self, x):
        fb_post(self.table, {"matn": self.inp.text, "date": self.date_in.text}); self.inp.text = ""; self.refresh()
    def refresh(self):
        txt = ""
        for r in fb_get(self.table):
            d = r.get("date", ""); txt += f"• {r.get('matn','')}"
            if d: txt += f"\n  📅 {d} | {days_left(d)}"
            txt += "\n\n"
        self.lbl.text = txt

class QishloqApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen()); sm.add_widget(ForgotScreen())
        sm.add_widget(RaisLoginScreen()); sm.add_widget(RaisRegisterScreen()); sm.add_widget(RegisterScreen())
        sm.add_widget(MenuScreen()); sm.add_widget(NotifScreen()); sm.add_widget(AholiScreen())
        sm.add_widget(EventScreen()); sm.add_widget(TolovScreen()); sm.add_widget(MarketScreen()); sm.add_widget(JobScreen())
        sm.add_widget(SimpleTextScreen("📰 Навгониҳо", "news", "yangilik"))
        sm.add_widget(SimpleTextScreen("💍 Тӯй / Маърака", "tuy", "tuy"))
        return sm

QishloqApp().run()