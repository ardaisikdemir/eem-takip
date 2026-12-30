import html
import json
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# 130 Priority EEM & Engineering-Hiring Companies with matching aliases
COMPANIES = [
    # A. Savunma, Havacılık, Uzay (28)
    ("ASELSAN", ["aselsan"]),
    ("TUSAŞ (TAI)", ["tusaş", "tusas", "türk havacılık", "turk havacilik"]),
    ("ROKETSAN", ["roketsan"]),
    ("HAVELSAN", ["havelsan"]),
    ("BAYKAR", ["baykar"]),
    ("STM", ["stm"]),
    ("TEI (TUSAŞ Motor Sanayii)", ["tei (tusaş motor", "tusaş motor sanayii", "tusas motor sanayii", "tusaş motor", "tusas motor", "tei"]),
    ("TÜBİTAK (BİLGEM / SAGE / UZAY)", ["tübitak", "tubitak"]),
    ("Meteksan Savunma", ["meteksan"]),
    ("FNSS", ["fnss"]),
    ("Otokar", ["otokar"]),
    ("SDT Uzay ve Savunma", ["sdt uzay", "sdt savunma", "sdt"]),
    ("KoçSavunma", ["koçsavunma", "kocsavunma", "koç savunma", "koc savunma"]),
    ("ASPİLSAN Enerji", ["aspilsan", "aspİlsan"]),
    ("MKE", ["mke", "makine ve kimya"]),
    ("TÜRKSAT", ["türksat", "turksat"]),
    ("MilSOFT", ["milsoft"]),
    ("AYESAŞ", ["ayesaş", "ayesas"]),
    ("Savronik", ["savronik"]),
    ("CTech", ["ctech"]),
    ("Tualcom", ["tualcom"]),
    ("Profen", ["profen"]),
    ("Lentatek", ["lentatek"]),
    ("Altınay Savunma / Teknoloji", ["altınay", "altinay"]),
    ("BMC / BMC Power", ["bmc"]),
    ("Nurol Makina", ["nurol makina", "nurol teknoloji"]),
    ("ASFAT", ["asfat"]),
    ("Anova Ar-Ge", ["anova"]),
    # B. Otomotiv, Mobilite, Raylı Sistemler (15)
    ("Ford Otosan", ["ford otosan"]),
    ("Togg", ["togg"]),
    ("Mercedes-Benz Türk", ["mercedes-benz", "mercedes benz"]),
    ("TOFAŞ", ["tofaş", "tofas"]),
    ("Oyak Renault", ["oyak renault", "renault"]),
    ("Bosch Türkiye", ["bosch"]),
    ("AVL Türkiye", ["avl"]),
    ("Bozankaya", ["bozankaya"]),
    ("Anadolu Isuzu", ["anadolu isuzu", "isuzu"]),
    ("Karsan", ["karsan"]),
    ("TEMSA", ["temsa"]),
    ("Hyundai Assan", ["hyundai assan", "hyundai motor türkiye"]),
    ("Toyota Otomotiv Sanayi Türkiye", ["toyota otomotiv", "toyota türkiye", "toyota turkiye"]),
    ("TürkTraktör", ["türktraktör", "turktraktor", "türk traktör"]),
    ("Daiichi Elektronik", ["daiichi"]),
    # C. Çip, Gömülü, Donanım, Beyaz Eşya (17)
    ("Arçelik (Beko)", ["arçelik", "arcelik", "beko"]),
    ("Vestel", ["vestel"]),
    ("BSH Türkiye", ["bsh"]),
    ("YongaTek", ["yongatek"]),
    ("Electra IC", ["electra ic", "electraic"]),
    ("Pavotek", ["pavotek", "pavo group"]),
    ("Karel Elektronik", ["karel"]),
    ("Netaş", ["netaş", "netas"]),
    ("AirTies", ["airties"]),
    ("Asis Elektronik", ["asis elektronik"]),
    ("Ortem Elektronik", ["ortem"]),
    ("ENTES Elektronik", ["entes"]),
    ("İnform Elektronik", ["inform elektronik"]),
    ("Makelsan", ["makelsan"]),
    ("FİGES", ["figes", "fİges"]),
    ("Volt Elektrik Motorları", ["volt elektrik", "volt motor"]),
    ("Teksan", ["teksan"]),
    # D. Enerji, Güç, Trafo, Kablo, Otomasyon (23)
    ("Siemens Türkiye", ["siemens"]),
    ("ABB Türkiye", ["abb"]),
    ("Schneider Electric Türkiye", ["schneider electric", "schneider"]),
    ("GE Vernova", ["ge vernova", "ge grid", "general electric"]),
    ("Enerjisa", ["enerjisa"]),
    ("Astor Enerji", ["astor"]),
    ("Kontrolmatik Teknoloji", ["kontrolmatik"]),
    ("Europower Enerji (Girişim Elektrik)", ["europower", "girişim elektrik", "girisim elektrik"]),
    ("EAE Elektrik", ["eae elektrik", "eae"]),
    ("TEİAŞ", ["teiaş", "teias"]),
    ("Zorlu Enerji", ["zorlu enerji"]),
    ("EÜAŞ", ["eüaş", "euas"]),
    ("Eaton Türkiye", ["eaton"]),
    ("Legrand Türkiye", ["legrand"]),
    ("Honeywell Türkiye", ["honeywell"]),
    ("Prysmian Group Türkiye", ["prysmian"]),
    ("Nexans Türkiye", ["nexans"]),
    ("Aksa Enerji", ["aksa enerji"]),
    ("BEST Trafo", ["best trafo", "best transformer", "balıkesir elektromekanik"]),
    ("Ekos Electric", ["ekos electric", "ekos elektrik"]),
    ("Aydem Enerji", ["aydem"]),
    ("Kalyon Enerji", ["kalyon enerji"]),
    ("Anel Elektrik", ["anel elektrik", "anel grup"]),
    # E. Telekom, Ağ, Haberleşme (9)
    ("Turkcell", ["turkcell"]),
    ("Türk Telekom", ["türk telekom", "turk telekom"]),
    ("Vodafone Türkiye", ["vodafone"]),
    ("Huawei Türkiye", ["huawei"]),
    ("Ericsson Türkiye", ["ericsson"]),
    ("ULAK Haberleşme", ["ulak haberleşme", "ulak haberlesme"]),
    ("Nokia Türkiye", ["nokia"]),
    ("Cisco Türkiye", ["cisco"]),
    ("Argela", ["argela"]),
    # F. Havacılık MRO, Ağır Sanayi, Medikal, Robotik (8)
    ("THY Teknik", ["thy teknik", "turkish technic", "türk hava yolları teknik"]),
    ("TÜPRAŞ", ["tüpraş", "tupras"]),
    ("Şişecam", ["şişecam", "sisecam"]),
    ("Erdemir (OYAK Maden Metalürji)", ["erdemir", "isdemir", "oyak maden"]),
    ("PETKİM / SOCAR Türkiye", ["petkim", "socar"]),
    ("Siemens Healthineers Türkiye", ["siemens healthineers"]),
    ("GE HealthCare Türkiye", ["ge healthcare"]),
    ("FANUC Türkiye", ["fanuc"]),
    # G. Büyük Havacılık, Sanayi & Mühendislik MT Devleri (+15 -> 115)
    ("Türk Hava Yolları (THY)", ["türk hava yolları", "turk hava yollari", "turkish airlines"]),
    ("Pegasus Hava Yolları", ["pegasus"]),
    ("Kale Arge / Kale Aero", ["kale arge", "kale aero", "kale havacılık", "kale grubu"]),
    ("Borusan", ["borusan"]),
    ("Brisa", ["brisa"]),
    ("Kordsa", ["kordsa"]),
    ("SASA", ["sasa polyester", "sasa"]),
    ("ENKA", ["enka inşaat", "enka enerji", "enka"]),
    ("Rönesans Holding", ["rönesans", "ronesans"]),
    ("Çalık Enerji", ["çalık enerji", "calik enerji"]),
    ("Limak Enerji", ["limak enerji"]),
    ("TAV Havalimanları / TAV Tech", ["tav havaliman", "tav tech", "tav bilişim"]),
    ("Eczacıbaşı Topluluğu", ["eczacıbaşı", "eczacibasi"]),
    ("P&G Türkiye", ["procter & gamble", "p&g"]),
    ("Unilever Türkiye", ["unilever"]),
    # H. Teknoloji, E-Ticaret & Sistem Entegratörleri (+8 -> 123)
    ("Trendyol", ["trendyol"]),
    ("Hepsiburada", ["hepsiburada"]),
    ("KoçSistem", ["koçsistem", "kocsistem"]),
    ("SabancıDx", ["sabancıdx", "sabancidx"]),
    ("Logo Yazılım", ["logo yazılım", "logo yazilim"]),
    ("İnnova", ["innova bilişim", "İnnova", "innova"]),
    ("Sahibinden", ["sahibinden"]),
    ("Insider", ["useinsider", "insider"]),
    # I. Banka Teknoloji & Fintech (+7 -> 130)
    ("Softtech (İş Bankası)", ["softtech", "iş bankası", "is bankasi"]),
    ("Garanti BBVA Teknoloji", ["garanti bbva teknoloji", "garanti bbva"]),
    ("Yapı Kredi Teknoloji", ["yapı kredi teknoloji", "yapi kredi teknoloji"]),
    ("Akbank Teknoloji", ["akbank"]),
    ("Ziraat Teknoloji", ["ziraat teknoloji"]),
    ("Intertech", ["intertech"]),
    ("IBTech (QNB)", ["ibtech", "qnb teknoloji"]),
    # J. Yarı İletken Ar-Ge, Güç Dağıtım & Kablo Devleri (+5 -> 135)
    ("Analog Devices", ["analog devices"]),
    ("CK Enerji (BEDAŞ / AEDAŞ / ÇEDAŞ)", ["ck enerji", "bedaş", "bedas", "boğaziçi elektrik"]),
    ("Dicle Elektrik", ["dicle elektrik"]),
    ("Sarkuysan", ["sarkuysan"]),
    ("Gersan Elektrik", ["gersan"]),
]

SHORT_ALIASES = {"stm", "tei", "sdt", "mke", "bmc", "avl", "bsh", "abb", "eae", "togg", "sasa", "enka", "p&g", "thy"}


def tr_lower(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


def match_company(company_text: str, title_text: str = "") -> str | None:
    c_norm = tr_lower(company_text)
    t_norm = tr_lower(title_text)
    ordered = sorted(COMPANIES, key=lambda x: max(len(a) for a in x[1]), reverse=True)
    for canonical, aliases in ordered:
        for alias in aliases:
            a = tr_lower(alias)
            if a in SHORT_ALIASES or len(a) <= 4:
                if re.search(rf"(?<![a-zçğıöşü0-9]){re.escape(a)}(?![a-zçğıöşü0-9])", c_norm):
                    return canonical
            else:
                if a in c_norm or (len(a) >= 6 and a in t_norm):
                    return canonical
    return None


def norm_en(s: str) -> str:
    return s.lower()


def is_explicit_eem_posting(title: str, kimler: str) -> bool:
    """Strict Tier-2 catch-all: only match non-priority companies that explicitly ask for EEM or core EEM engineering."""
    tl = tr_lower(title)
    tle = norm_en(title)
    km = tr_lower(kimler)
    dept_match = any(k in km for k in ["elektrik", "elektronik", "haberleşme", "kontrol ve otomasyon"])
    title_match = any(k in tl or k in tle for k in [
        "elektrik", "elektronik", "gömülü", "embedded", "fpga", "asic", "pcb",
        "donanım", "otomasyon", "plc", "scada", "aviyonik", "haberleşme"
    ])
    return dept_match or title_match


def is_excluded_program(title: str, prog_type: str, kimler: str, is_priority: bool) -> bool:
    tl = tr_lower(title)
    tle = norm_en(title)
    pt = tr_lower(prog_type)
    pte = norm_en(prog_type)
    km = tr_lower(kimler)

    short_summer_kws = [
        "yaz staj", "summer intern", "summer school", "kısa dönem", "kisa donem",
        "kampüs elçi", "kampus elci", "career days", "kariyer gün",
        "yarışma", "yarisma", "hackathon", "ideathon"
    ]
    if any(k in tl or k in tle or k in pt or k in pte for k in short_summer_kws):
        return True
    if pt.startswith("etkinlik") or pt.startswith("eğitim programı"):
        return True

    if "a yetenek 3" in tl:
        return True

    non_eem_title_kws = [
        "insan kaynakları", "human resources", "hr ", "marketing", "pazarlama",
        "hukuk", "avukat", "muhasebe", "finans", "accounting", "finance",
        "sales", "satış", "satis", "iletişim", "kurumsal iletişim",
        "hemşire", "doktor", "tıbbi", "eczacı", "mimar", "iç mimar",
        "idari işler", "satın alma", "procurement", "tedarik zinciri",
        "supply chain", "lojistik", "logistics", "grafik tasarım",
        "sosyal medya", "brand ", "marka ", "halkla ilişkiler",
        "müşteri deneyimi", "customer experience", "müşteri danışmanı", "gişe",
        "export", "ihracat", "legal", "audit", "denetim", "vergi", "tax",
        "talent acquisition", "yangın", "itfaiye", "güvenlik görevlisi",
        "şoför", "aşçı", "engelli", "engelsiz", "disabilities", "inclusive",
        "kabin memuru", "pilotaj", "mağaza", "kasiyer", "çağrı merkezi",
        "fraud", "aml", "compliance", "marketplace", "business development",
        "ticari", "commercial", "teknisyen", "operatör", "operator",
        "kredi", "bireysel bankacılık", "kurumsal bankacılık", "şube",
        "kariyere dönüş", "kariyerine ara veren"
    ]
    if any(k in tl or k in tle or k in pt for k in non_eem_title_kws):
        return True

    if is_priority and km:
        # Reject clearly non-EEM department lists (business or pure chemistry/pharma)
        if any(b in km for b in ["işletme", "iktisat", "ekonomi", "hukuk", "uluslararası ilişkiler", "kimya", "biyoloji", "eczacılık"]) and not any(
            e in km for e in ["elektrik", "elektronik", "bilgisayar", "yazılım", "tüm mühendislik", "tüm bölümler", "mühendislik fakülte"]
        ):
            return True
        eem_ok = any(k in km for k in [
            "elektrik", "elektronik", "haberleşme", "kontrol", "mekatronik",
            "tüm mühendislik", "mühendislik fakülte", "tüm bölümler", "bilgisayar", "yazılım"
        ])
        if not eem_ok and "+" not in km:
            return True

    return False


def fetch(url: str) -> str:
    last_err = None
    for _ in range(2):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            )
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception as e:
            last_err = e
    raise last_err


def clean_text(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def scan_proyo() -> list[dict]:
    results = []
    txt = fetch("https://proyo.app/ilanlar")
    cards = re.findall(r'<li[^>]*data-f="[^"]*"[^>]*>(.*?)</li>', txt, re.S)
    for card in cards:
        m_title = re.search(r"<h3>(.*?)</h3>", card, re.S)
        ps = re.findall(r"<p>(.*?)</p>", card, re.S)
        m_href = re.search(r'href="(/ilanlar/[^"]+)"', card)
        if not m_title or len(ps) < 2 or not m_href:
            continue

        title = clean_text(m_title.group(1))
        comp_raw = re.sub(r"<span.*?</span\s*>", "", ps[0], flags=re.S)
        company_raw = clean_text(comp_raw)
        meta_line = clean_text(ps[1]) if len(ps) > 1 else ""
        kimler = ""
        deadline = ""
        for p in ps[2:]:
            ptxt = clean_text(re.sub(r"<a.*?</a>", "", p, flags=re.S))
            if ptxt.startswith("Kimler:"):
                kimler = ptxt.replace("Kimler:", "").strip()
            elif ptxt.startswith("Son başvuru"):
                deadline = ptxt.replace("Son başvuru:", "").replace("Son başvuru", "").strip()

        canonical = match_company(company_raw, title)
        if canonical:
            tier = "priority"
            display_company = canonical
            if is_excluded_program(title, meta_line, kimler, is_priority=True):
                continue
        else:
            # Tier-2 catch-all for non-priority companies explicitly asking for EEM
            if is_excluded_program(title, meta_line, kimler, is_priority=False):
                continue
            if not is_explicit_eem_posting(title, kimler):
                continue
            tier = "other_eem"
            display_company = company_raw

        parts = [x.strip() for x in meta_line.split("·") if x.strip()]
        prog_type = parts[0] if parts else "Program"
        city = ", ".join(parts[1:]) if len(parts) > 1 else "Belirtilmemiş"
        url = "https://proyo.app" + m_href.group(1)

        results.append({
            "id": "proyo:" + m_href.group(1).strip("/"),
            "tier": tier,
            "source": "Proyo",
            "company": display_company,
            "company_raw": company_raw,
            "title": title,
            "type": prog_type,
            "city": city,
            "requirements": kimler or "İlanda belirtilmiş",
            "deadline": deadline or "İlanda belirtilmemiş",
            "url": url,
        })
    return results


def scan_toptalent() -> list[dict]:
    results = []
    seen_urls = set()
    for page_url in ["https://toptalent.co/yetenek-programlari", "https://toptalent.co/is-ilanlari"]:
        try:
            txt = fetch(page_url)
        except Exception:
            continue
        pos = re.findall(r'<a[^>]+href="(/[^"]+)"[^>]*class="[^"]*position[^"]*"[^>]*>(.*?)</a>', txt, re.S | re.I)
        for href, body in pos:
            full_url = "https://toptalent.co" + href
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)
            plain = clean_text(body)
            if "Yayına Alındığında Haber Ver" in plain or "Başvur" not in plain:
                continue
            canonical = match_company(plain, plain)
            if canonical:
                tier = "priority"
                comp_name = canonical
                if is_excluded_program(plain, "Genç Yetenek / Program", "", is_priority=True):
                    continue
            else:
                if is_excluded_program(plain, "Genç Yetenek / Program", "", is_priority=False):
                    continue
                if not is_explicit_eem_posting(plain, ""):
                    continue
                tier = "other_eem"
                comp_name = "Toptalent İlanı"
            m_days = re.search(r"(Son \d+ Gün|Bugün Son Gün|Yarın Son Gün)", plain)
            deadline = m_days.group(1) if m_days else "Açık (İlanda)"
            title_clean = re.sub(r"\s*(Son \d+ Gün|Bugün Son Gün|Yarın Son Gün|Başvur)\s*", " ", plain).strip()
            results.append({
                "id": "toptalent:" + href.strip("/"),
                "tier": tier,
                "source": "Toptalent",
                "company": comp_name,
                "company_raw": comp_name,
                "title": title_clean,
                "type": "Genç Yetenek / Program",
                "city": "İlanda belirtilmiş",
                "requirements": "İlan sayfasında belirtilmiş",
                "deadline": deadline,
                "url": full_url,
            })
    return results


def scan_youthall() -> list[dict]:
    results = []
    seen = set()
    for page in [1, 2, 3]:
        try:
            txt = fetch(f"https://www.youthall.com/tr/is-ilanlari/?page={page}")
        except Exception:
            continue
        jobs = re.findall(r'href="(https://www\.youthall\.com/tr/([^/"\s]+)/([^/"\s]+)_(\d+)/)"', txt)
        for full_url, comp_slug, job_slug, jid in jobs:
            if full_url in seen:
                continue
            seen.add(full_url)
            title_guess = job_slug.replace("-", " ").title()
            canonical = match_company(comp_slug, title_guess)
            if canonical:
                tier = "priority"
                comp_name = canonical
                if is_excluded_program(title_guess, "Staj / Genç Yetenek", "", is_priority=True):
                    continue
            else:
                if is_excluded_program(title_guess, "Staj / Genç Yetenek", "", is_priority=False):
                    continue
                if not is_explicit_eem_posting(title_guess, ""):
                    continue
                tier = "other_eem"
                comp_name = comp_slug
            results.append({
                "id": f"youthall:{comp_slug}/{job_slug}_{jid}",
                "tier": tier,
                "source": "Youthall",
                "company": comp_name,
                "company_raw": comp_slug,
                "title": title_guess,
                "type": "Uzun Dönem Staj / Genç Yetenek",
                "city": "İlanda belirtilmiş",
                "requirements": "İlan sayfasında belirtilmiş",
                "deadline": "Açık (Youthall)",
                "url": full_url,
            })
    return results


def main():
    all_items = []
    errors = []
    for fn, name in [(scan_proyo, "Proyo"), (scan_toptalent, "Toptalent"), (scan_youthall, "Youthall")]:
        try:
            all_items.extend(fn())
        except Exception as e:
            errors.append(f"{name}: {e}")

    dedup = []
    seen_keys = set()
    for item in all_items:
        key = (item["company"], re.sub(r"[^a-z0-9çğıöşü]", "", tr_lower(item["title"]))[:28])
        if key in seen_keys:
            continue
        seen_keys.add(key)
        dedup.append(item)

    payload = {
        "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "priority_count": sum(1 for x in dedup if x.get("tier") == "priority"),
        "other_eem_count": sum(1 for x in dedup if x.get("tier") == "other_eem"),
        "count": len(dedup),
        "errors": errors,
        "items": dedup,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
