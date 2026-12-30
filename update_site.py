import html
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

import scan_portals

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
STATE_PATH = DATA_DIR / "gorulen_ilanlar.json"
INDEX_PATH = ROOT / "index.html"

TR_TZ = timezone(timedelta(hours=3))


def load_state() -> dict:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"last_scan": None, "seen": {}}


def save_state(state: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def build_html(scan_time_str: str, items_for_ui: list[dict], counts: dict, errors: list[str]) -> str:
    data_json = json.dumps(items_for_ui, ensure_ascii=False).replace("</", "<\\/")
    warn_html = (
        f'<div class="warn-box"><strong>Tarama Uyarısı:</strong> {html.escape("; ".join(errors))}</div>'
        if errors
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EEM Açık Başvurular | 135 Öncelikli Firma + Diğer EEM</title>
  <style>
    :root {{
      --bg: #f1f5f9;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --primary: #2563eb;
      --primary-dark: #1d4ed8;
      --green-bg: #dcfce7;
      --green-fg: #166534;
      --blue-bg: #dbeafe;
      --blue-fg: #1e40af;
      --purple-bg: #f3e8ff;
      --purple-fg: #6b21a8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }}
    .wrap {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 16px;
    }}
    .hero {{
      background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
      color: #fff;
      border-radius: 14px;
      padding: 20px 22px;
      margin-bottom: 16px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
    }}
    .hero-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .hero h1 {{
      margin: 0 0 6px 0;
      font-size: 1.38rem;
      letter-spacing: -0.02em;
    }}
    .hero .sub {{
      color: #cbd5e1;
      font-size: 0.88rem;
      margin: 0;
    }}
    .kpis {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 14px;
    }}
    .kpi {{
      background: rgba(255, 255, 255, 0.11);
      border: 1px solid rgba(255, 255, 255, 0.18);
      border-radius: 10px;
      padding: 8px 14px;
      min-width: 104px;
    }}
    .kpi.kpi-new {{
      background: rgba(34, 197, 94, 0.22);
      border-color: rgba(134, 239, 172, 0.45);
    }}
    .kpi .val {{ font-size: 1.35rem; font-weight: 700; line-height: 1.1; }}
    .kpi .lbl {{ font-size: 0.74rem; color: #e2e8f0; margin-top: 2px; }}

    .controls {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
    }}
    .search-box {{
      flex: 1 1 240px;
      padding: 9px 12px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-size: 0.92rem;
      outline: none;
    }}
    .search-box:focus {{
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
    }}
    .pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .pill {{
      border: 1px solid #cbd5e1;
      background: #f8fafc;
      color: #334155;
      padding: 7px 12px;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }}
    .pill.active {{
      background: var(--primary);
      color: #fff;
      border-color: var(--primary);
    }}
    .warn-box {{
      background: #fef3c7;
      border-left: 4px solid #d97706;
      padding: 10px 14px;
      border-radius: 8px;
      margin-bottom: 14px;
      font-size: 0.86rem;
      color: #92400e;
    }}
    .section-title {{
      font-size: 1.05rem;
      font-weight: 700;
      margin: 18px 0 10px 0;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .count-chip {{
      background: #e2e8f0;
      color: #334155;
      font-size: 0.78rem;
      padding: 2px 8px;
      border-radius: 999px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
      gap: 12px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 15px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 10px;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
      transition: transform 0.12s ease, box-shadow 0.12s ease;
    }}
    .card:hover {{
      transform: translateY(-1px);
      box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
    }}
    .card.card-new {{
      border-color: #86efac;
      box-shadow: 0 2px 10px rgba(22, 163, 74, 0.08);
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
    }}
    .company {{
      font-weight: 700;
      font-size: 0.96rem;
      color: #0f172a;
    }}
    .badges {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
      margin-top: 4px;
    }}
    .badge {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.73rem;
      font-weight: 600;
    }}
    .b-new {{ background: var(--green-bg); color: var(--green-fg); }}
    .b-priority {{ background: var(--blue-bg); color: var(--blue-fg); }}
    .b-other {{ background: var(--purple-bg); color: var(--purple-fg); }}
    .b-type {{ background: #f1f5f9; color: #334155; }}
    .title {{
      font-size: 0.95rem;
      font-weight: 600;
      color: #1e293b;
      margin: 4px 0 0 0;
    }}
    .meta {{
      font-size: 0.82rem;
      color: #475569;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .meta span strong {{ color: #1e293b; }}
    .card-foot {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid #f1f5f9;
    }}
    .deadline {{
      font-size: 0.78rem;
      color: #64748b;
    }}
    .deadline.urgent {{
      color: #b91c1c;
      font-weight: 700;
    }}
    .btn {{
      display: inline-block;
      background: var(--primary);
      color: #fff;
      text-decoration: none;
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 0.82rem;
      font-weight: 600;
      white-space: nowrap;
    }}
    .btn:hover {{ background: var(--primary-dark); }}
    .empty {{
      background: var(--card);
      border: 1px dashed #cbd5e1;
      border-radius: 12px;
      padding: 20px;
      text-align: center;
      color: var(--muted);
      font-size: 0.9rem;
    }}
    .footer {{
      margin-top: 24px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      font-size: 0.82rem;
      color: #475569;
    }}
    .footer a {{ color: var(--primary); text-decoration: none; font-weight: 600; }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 10px; }}
      .hero {{ padding: 16px; }}
      .hero h1 {{ font-size: 1.15rem; }}
      .grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="hero-top">
        <div>
          <h1>EEM Açık Başvurular Panosu</h1>
          <p class="sub">135 Öncelikli Firma + Diğer EEM İlanları • Aday Mühendislik, Uzun Dönem Staj, Genç Yetenek (MT) &amp; Yeni Mezun</p>
          <p class="sub" style="margin-top:4px; color:#93c5fd;">Son Otomatik Güncelleme: <strong>{html.escape(scan_time_str)} (TR)</strong> • Her sabah 09:00'da yenilenir</p>
        </div>
      </div>
      <div class="kpis">
        <div class="kpi kpi-new"><div class="val">{counts['new']}</div><div class="lbl">Yeni (Son 48 Saat)</div></div>
        <div class="kpi"><div class="val">{counts['priority']}</div><div class="lbl">135 Öncelikli</div></div>
        <div class="kpi"><div class="val">{counts['other']}</div><div class="lbl">Diğer EEM</div></div>
        <div class="kpi"><div class="val">{counts['total']}</div><div class="lbl">Toplam Aktif</div></div>
      </div>
    </header>

    {warn_html}

    <div class="controls">
      <input id="search" class="search-box" type="search" placeholder="Firma, şehir, pozisyon ara (ör. Ankara, RF, Bosch, uzun dönem)..." />
      <div class="pills" id="pills">
        <button class="pill active" data-filter="all">Tümü ({counts['total']})</button>
        <button class="pill" data-filter="new">Yeni ({counts['new']})</button>
        <button class="pill" data-filter="priority">135 Öncelikli ({counts['priority']})</button>
        <button class="pill" data-filter="other_eem">Diğer EEM ({counts['other']})</button>
        <button class="pill" data-filter="intern">Uzun Dönem / Aday Müh.</button>
        <button class="pill" data-filter="grad">Yeni Mezun / MT</button>
      </div>
    </div>

    <main id="app"></main>

    <footer class="footer">
      <strong>Not:</strong> Kısa dönem zorunlu yaz stajları ve EEM dışı alanlar (İK, pazarlama, hukuk vb.) otomatik elenir.
      Giriş gerektiren kapalı savunma/holding portalları için ayrıca
      <a href="https://vizyonergenc.com" target="_blank" rel="noopener">Vizyoner Genç</a>,
      <a href="https://www.savunmakariyer.com" target="_blank" rel="noopener">Savunma Kariyer</a> ve
      <a href="https://www.kockariyerim.com" target="_blank" rel="noopener">Koç Kariyerim</a>
      üzerinden e-posta bildirimlerini açmanız önerilir.
    </footer>
  </div>

  <script>
    const ITEMS = {data_json};
    let activeFilter = "all";
    let query = "";

    const esc = (s) => String(s || "").replace(/[&<>"']/g, (m) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }})[m]);

    function trLower(s) {{
      return String(s || "").replace(/İ/g, "i").replace(/I/g, "ı").toLowerCase();
    }}

    function matches(item) {{
      if (activeFilter === "new" && !item.is_new) return false;
      if (activeFilter === "priority" && item.tier !== "priority") return false;
      if (activeFilter === "other_eem" && item.tier !== "other_eem") return false;
      if (activeFilter === "intern") {{
        const t = trLower(item.type + " " + item.title);
        if (!t.includes("staj") && !t.includes("aday") && !t.includes("intern") && !t.includes("part")) return false;
      }}
      if (activeFilter === "grad") {{
        const t = trLower(item.type + " " + item.title);
        if (!t.includes("yeni mezun") && !t.includes("giriş") && !t.includes("yetenek") && !t.includes("mt") && !t.includes("associate")) return false;
      }}
      if (query) {{
        const hay = trLower([item.company, item.title, item.type, item.city, item.requirements, item.deadline].join(" "));
        if (!hay.includes(trLower(query))) return false;
      }}
      return true;
    }}

    function renderCard(it) {{
      const isUrgent = /son [1-7] gün|yarın|bugün/i.test(it.deadline || "");
      return `
        <article class="card ${{it.is_new ? "card-new" : ""}}">
          <div>
            <div class="card-head">
              <div>
                <div class="company">${{esc(it.company)}}</div>
                <div class="badges">
                  ${{it.is_new ? '<span class="badge b-new">YENİ</span>' : ''}}
                  <span class="badge ${{it.tier === "priority" ? "b-priority" : "b-other"}}">${{it.tier === "priority" ? "135 Öncelikli" : "Diğer EEM"}}</span>
                  <span class="badge b-type">${{esc(it.type)}}</span>
                </div>
              </div>
            </div>
            <h3 class="title">${{esc(it.title)}}</h3>
          </div>
          <div class="meta">
            <span><strong>Konum / Çalışma:</strong> ${{esc(it.city)}}</span>
            <span><strong>Kapsam:</strong> ${{esc(it.requirements)}}</span>
          </div>
          <div class="card-foot">
            <span class="deadline ${{isUrgent ? "urgent" : ""}}">Son başvuru: ${{esc(it.deadline)}}</span>
            <a class="btn" href="${{esc(it.url)}}" target="_blank" rel="noopener noreferrer">Başvur →</a>
          </div>
        </article>
      `;
    }}

    function render() {{
      const app = document.getElementById("app");
      const filtered = ITEMS.filter(matches);
      if (!filtered.length) {{
        app.innerHTML = '<div class="empty">Bu filtreye uyan açık ilan bulunamadı.</div>';
        return;
      }}

      const newItems = filtered.filter((x) => x.is_new);
      const priorityItems = filtered.filter((x) => !x.is_new && x.tier === "priority");
      const otherItems = filtered.filter((x) => !x.is_new && x.tier !== "priority");

      let out = "";
      if (newItems.length) {{
        out += `<div class="section-title">Yeni Açılanlar (Son 48 Saat) <span class="count-chip">${{newItems.length}}</span></div><div class="grid">${{newItems.map(renderCard).join("")}}</div>`;
      }}
      if (priorityItems.length) {{
        out += `<div class="section-title">Öncelikli 135 Firma <span class="count-chip">${{priorityItems.length}}</span></div><div class="grid">${{priorityItems.map(renderCard).join("")}}</div>`;
      }}
      if (otherItems.length) {{
        out += `<div class="section-title">Diğer Firmalardan Doğrudan EEM İlanları <span class="count-chip">${{otherItems.length}}</span></div><div class="grid">${{otherItems.map(renderCard).join("")}}</div>`;
      }}
      app.innerHTML = out;
    }}

    document.getElementById("search").addEventListener("input", (e) => {{
      query = e.target.value.trim();
      render();
    }});
    document.getElementById("pills").addEventListener("click", (e) => {{
      const btn = e.target.closest(".pill");
      if (!btn) return;
      document.querySelectorAll(".pill").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      activeFilter = btn.dataset.filter;
      render();
    }});

    render();
  </script>
</body>
</html>
"""


def main() -> None:
    now_tr = datetime.now(TR_TZ)
    today_iso = now_tr.strftime("%Y-%m-%d")
    scan_time_str = now_tr.strftime("%d.%m.%Y %H:%M")

    all_items = []
    errors = []
    for fn, name in [
        (scan_portals.scan_proyo, "Proyo"),
        (scan_portals.scan_toptalent, "Toptalent"),
        (scan_portals.scan_youthall, "Youthall"),
    ]:
        try:
            all_items.extend(fn())
        except Exception as e:
            errors.append(f"{name}: {e}")

    dedup = []
    seen_keys = set()
    for item in all_items:
        key = (
            item["company"],
            "".join(ch for ch in scan_portals.tr_lower(item["title"]) if ch.isalnum())[:28],
        )
        if key in seen_keys:
            continue
        seen_keys.add(key)
        dedup.append(item)

    state = load_state()
    prev_seen: dict = state.get("seen", {})
    is_first_seed = len(prev_seen) == 0

    current_ids = set()
    ui_items = []

    for it in dedup:
        iid = it["id"]
        current_ids.add(iid)
        if iid not in prev_seen:
            first_seen = today_iso
            prev_seen[iid] = {
                "company": it["company"],
                "tier": it.get("tier", "priority"),
                "title": it["title"],
                "first_seen": first_seen,
                "active": True,
            }
        else:
            first_seen = prev_seen[iid].get("first_seen") or today_iso
            prev_seen[iid]["active"] = True
            prev_seen[iid]["tier"] = it.get("tier", "priority")

        # Mark as "YENİ" if first seen within last 48 hours (and not initial seed of all historic items)
        try:
            days_old = (datetime.strptime(today_iso, "%Y-%m-%d") - datetime.strptime(first_seen, "%Y-%m-%d")).days
        except Exception:
            days_old = 99
        is_new = (not is_first_seed) and (days_old <= 1)

        ui_items.append({
            **it,
            "first_seen": first_seen,
            "is_new": is_new,
        })

    for iid, meta in prev_seen.items():
        if iid not in current_ids:
            meta["active"] = False

    ui_items.sort(key=lambda x: (0 if x["is_new"] else 1, 0 if x["tier"] == "priority" else 1, x["company"]))

    state["last_scan"] = now_tr.strftime("%Y-%m-%d %H:%M")
    state["seen"] = prev_seen
    save_state(state)

    counts = {
        "new": sum(1 for x in ui_items if x["is_new"]),
        "priority": sum(1 for x in ui_items if x["tier"] == "priority"),
        "other": sum(1 for x in ui_items if x["tier"] != "priority"),
        "total": len(ui_items),
    }

    INDEX_PATH.write_text(build_html(scan_time_str, ui_items, counts, errors), encoding="utf-8")
    print(f"SITE_UPDATED | total={counts['total']} new={counts['new']} priority={counts['priority']} other={counts['other']} errors={len(errors)}")


if __name__ == "__main__":
    main()
