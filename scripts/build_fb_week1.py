#!/usr/bin/env python3
"""Build 21 Facebook Single Posters (1080x1350, 4:5) for Sir Dharma Syamim (@dharmasyamim).

Distinct FB-native 1-glance cheat-sheet / editorial infographic designs (5 varied layouts):
  1. fb_editorial_memo    - Off-white editorial memo sheet, pink highlighter, 3 takeaways, margin note
  2. fb_whatsapp_script   - Dark ink canvas, WhatsApp Salah vs Betul speech bubbles + 3 action rules
  3. fb_lime_blueprint    - Textured Acid Lime poster, Hot Pink headline banner, 3 torn-paper step cards
  4. fb_pink_checklist    - Vibrant Hot Pink poster, crisp white clipboard card, 3 checked action items
  5. fb_bold_infographic  - Split dark charcoal + white editorial grid, big 01/02/03 badges, lime callout

Outputs:
  - brands/sir-dharma-syamim/campaigns/2027-01-week1/<post_id>/fb_poster.png (21 files)
  - <ARTIFACT_DIR>/week1_fb_21sheet_preview.png (3x7 contact sheet)
  - <ARTIFACT_DIR>/sample_fb_v2_poster.png (representative FB poster)
"""

from __future__ import annotations

import base64
import html as html_lib
import io
import json
import pathlib
import shutil
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAMPAIGN_DIR = ROOT / "brands" / "sir-dharma-syamim" / "campaigns" / "2027-01-week1"
PLAN_PATH = CAMPAIGN_DIR / "week1_plan.json"
ARTIFACT_DIR = pathlib.Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/170147e6-5b3f-44b7-851e-29c0209e69de"
)
DRIVE_DIR = ARTIFACT_DIR / "scratch" / "drive_assets"
MANIFEST_PATH = DRIVE_DIR / "drive_manifest.json"
FORBIDDEN_ASSETS = {
    "bw_entrepreneur_laptop",
    "bw_founder_phone",
    "bw_team_meeting",
    # Overlapped December IG photos:
    "studio_02_IMG_0240.jpg",
    "studio_04_IMG_0244.jpg",
    "proof_21_whiteboard_27k.jpg",
    "coaching_19_fb_kelas.jpg",
    # Used in IG V5:
    "coaching_17_WA0006.jpg",
    "event_13_IMG_6759.jpg",
    "buku_05_wa2023_04_12.jpg",
    "buku_06_wa2023_04_28.jpg",
}

# 5 distinct FB-native layouts assigned across 21 posts with zero horizontal/vertical duplicates in 3x7 grid:
# Row 1: W, M, L | Row 2: P, B, M | Row 3: L, W, P | Row 4: B, M, W | Row 5: L, P, B | Row 6: M, W, L | Row 7: P, B, M
LAYOUT_MAP: dict[str, str] = {
    "g1-01-day1-am": "fb_whatsapp_script",
    "g1-02-day1-pm1": "fb_editorial_memo",
    "g1-03-day1-pm2": "fb_lime_blueprint",
    "g1-04-day2-am": "fb_pink_checklist",
    "g1-05-day2-pm1": "fb_bold_infographic",
    "g1-06-day2-pm2": "fb_editorial_memo",
    "g1-07-day3-am": "fb_lime_blueprint",
    "g1-08-day3-pm1": "fb_whatsapp_script",
    "g1-09-day3-pm2": "fb_pink_checklist",
    "w1-10-day4-am": "fb_bold_infographic",
    "w1-11-day4-pm1": "fb_editorial_memo",
    "w1-12-day4-pm2": "fb_whatsapp_script",
    "w1-13-day5-am": "fb_lime_blueprint",
    "w1-14-day5-pm1": "fb_pink_checklist",
    "w1-15-day5-pm2": "fb_bold_infographic",
    "w1-16-day6-am": "fb_editorial_memo",
    "w1-17-day6-pm1": "fb_whatsapp_script",
    "w1-18-day6-pm2": "fb_lime_blueprint",
    "w1-19-day7-am": "fb_pink_checklist",
    "w1-20-day7-pm1": "fb_bold_infographic",
    "w1-21-day7-pm2": "fb_editorial_memo",
}

# 3 unique real Sir Dharma portrait/stage stamps from Google Drive (zero AI faces, zero IG V5 overlap, zero Dec overlap; w1-21 is pure non-photo memo)
UNIQUE_PHOTO_STAMPS: dict[str, str] = {
    "g1-02-day1-pm1": "studio_01_IMG_0239.jpg",
    "g1-06-day2-pm2": "event_14_IMG_6892.jpg",
    "w1-11-day4-pm1": "event_12_IMG_6703.jpg",
}

# Contextual WhatsApp Salah vs Betul script bubbles for the 4 fb_whatsapp_script posters
WHATSAPP_SCRIPTS: dict[str, dict[str, str]] = {
    "g1-01-day1-am": {
        "salah_label": "ELAK BALAS MACAM NI",
        "salah_msg": "RM199 cik. Ini nombor akaun, transfer terus ya.",
        "salah_time": "09:14 ✓✓",
        "betul_label": "GUNA AYAT BERADAB NI",
        "betul_msg": "Waalaikumussalam cik! Untuk kegunaan sendiri atau hadiah ya? Saya bantu cadangkan pakej paling sesuai.",
        "betul_time": "09:14 ✓✓",
    },
    "g1-08-day3-pm1": {
        "salah_label": "ELAK FOLLOW-UP DESAK",
        "salah_msg": "Cik jadi ke nak beli? Promo nak tamat malam ni.",
        "salah_time": "14:22 ✓✓",
        "betul_label": "GUNA SAPAAN BERADAB",
        "betul_msg": "Salam cik, hari tu cik ada tanya pasal masalah ni. Dah selesai ke atau masih cari solusi sesuai?",
        "betul_time": "14:22 ✓✓",
    },
    "w1-12-day4-pm2": {
        "salah_label": "ELAK DINDING TEKS 15 BARIS",
        "salah_msg": "SELAMAT DATANG! [15 baris senarai harga, terma, akaun bank & 4 link panjang yang buat prospek terus lari...]",
        "salah_time": "20:05 ✓✓",
        "betul_label": "GUNA FORMULA 3 BARIS",
        "betul_msg": "Salam cik, terima kasih PM! Cik nak cari pakej untuk kegunaan sendiri atau keluarga ya?",
        "betul_time": "20:05 ✓✓",
    },
    "w1-17-day6-pm1": {
        "salah_label": "ELAK HILANG LEPAS BAYAR",
        "salah_msg": "Ok terima kasih. Tracking: MY882910. (Lepas tu terus senyap sampai bila-bila)",
        "salah_time": "15:40 ✓✓",
        "betul_label": "GUNA SAPAAN HARI KE-3",
        "betul_msg": "Salam cik, barang dah sampai selamat ke? Kalau ada soalan cara guna, beritahu saya ya.",
        "betul_time": "15:40 ✓✓",
    },
}

COMMON_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800;900&family=Kalam:wght@700&family=Playfair+Display:ital,wght@1,700;1,800&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --pink: #EE127B;
  --lime: #CCEB00;
  --paper: #F4F3EE;
  --ink: #0E0E0E;
  --charcoal: #161618;
  --white: #FFFFFF;
}
body {
  width: 1080px;
  height: 1350px;
  overflow: hidden;
  font-family: 'Inter', sans-serif;
  -webkit-font-smoothing: antialiased;
  position: relative;
}
.anton {
  font-family: 'Anton', 'Impact', sans-serif;
  letter-spacing: 0.012em;
  line-height: 0.96;
  text-transform: uppercase;
}
.kalam { font-family: 'Kalam', cursive; font-weight: 700; }
.serif-it { font-family: 'Playfair Display', Georgia, serif; font-style: italic; font-weight: 800; }
.bw-photo { filter: grayscale(100%) contrast(1.22) brightness(0.98); object-fit: cover; }

.paper-grid {
  background-color: #F4F3EE;
  background-image:
    linear-gradient(rgba(14,14,14,0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(14,14,14,0.045) 1px, transparent 1px);
  background-size: 36px 36px;
}
.lime-dots {
  background-color: #CCEB00;
  background-image: radial-gradient(rgba(14,14,14,0.13) 1.6px, transparent 1.6px);
  background-size: 24px 24px;
}
.pink-dots {
  background-color: #EE127B;
  background-image: radial-gradient(rgba(255,255,255,0.16) 1.6px, transparent 1.6px);
  background-size: 24px 24px;
}
.torn-card {
  background: #F4F3EE;
  color: #0E0E0E;
  clip-path: polygon(
    0% 2%, 7% 0%, 16% 2.5%, 27% 0.5%, 39% 2.5%, 52% 0%, 64% 2.5%, 76% 0.5%, 88% 2.5%, 96% 0.5%, 100% 2%,
    100% 98%, 92% 100%, 81% 97.5%, 69% 99.5%, 56% 97.5%, 44% 100%, 31% 97.5%, 19% 99.5%, 8% 97.5%, 0% 99%
  );
}
"""

SQUIGGLE_INK = (
    '<svg width="128" height="58" viewBox="0 0 128 58" fill="none">'
    '<path d="M6 46 L28 12 L46 44 L76 10 L90 46 L120 18" stroke="#0E0E0E" '
    'stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
SQUIGGLE_PINK = (
    '<svg width="118" height="48" viewBox="0 0 118 48" fill="none">'
    '<path d="M6 38 L26 10 L44 36 L70 8 L86 38 L112 14" stroke="#EE127B" '
    'stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
WA_ICON_DARK = (
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" style="flex-shrink:0;">'
    '<circle cx="12" cy="12" r="11" fill="#0E0E0E"/>'
    '<path d="M8.5 8.2c.3-.5.6-.5.9-.5h.7c.2 0 .5.1.6.4l.9 2.1c.1.3.1.5-.1.7l-.6.7c-.1.2-.2.3-.1.5.5 1 1.4 1.9 2.4 2.4.2.1.4 0 .5-.1l.7-.6c.2-.2.5-.2.7-.1l2.1.9c.3.1.4.4.4.6v.7c0 .3 0 .6-.5.9-.6.4-1.7.7-3.1.2-1.8-.6-3.7-2.2-4.8-4.1-.9-1.5-.9-2.8-.7-3.7z" fill="#CCEB00"/>'
    '</svg>'
)
WA_ICON_LIGHT = (
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" style="flex-shrink:0;">'
    '<circle cx="12" cy="12" r="11" fill="#CCEB00"/>'
    '<path d="M8.5 8.2c.3-.5.6-.5.9-.5h.7c.2 0 .5.1.6.4l.9 2.1c.1.3.1.5-.1.7l-.6.7c-.1.2-.2.3-.1.5.5 1 1.4 1.9 2.4 2.4.2.1.4 0 .5-.1l.7-.6c.2-.2.5-.2.7-.1l2.1.9c.3.1.4.4.4.6v.7c0 .3 0 .6-.5.9-.6.4-1.7.7-3.1.2-1.8-.6-3.7-2.2-4.8-4.1-.9-1.5-.9-2.8-.7-3.7z" fill="#0E0E0E"/>'
    '</svg>'
)
CHECK_SVG = (
    '<svg width="30" height="30" viewBox="0 0 30 30" fill="none">'
    '<path d="M6 15.5 L12.5 22 L24 8.5" stroke="#0E0E0E" stroke-width="5" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


def esc(text: str) -> str:
    return html_lib.escape(text, quote=True)


def photo_to_data_uri(filename: str) -> str:
    for bad in FORBIDDEN_ASSETS:
        assert bad not in filename, f"Forbidden or colliding photo asset: {filename}"
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    approved = {a["filename"] for a in manifest["assets"]}
    assert filename in approved, f"Photo {filename} is not in approved drive_manifest.json!"
    path = DRIVE_DIR / filename
    img = Image.open(path)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.thumbnail((800, 800), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def footer_bar(theme: str = "dark") -> str:
    """Clean, consistent footer bar with @dharmasyamim and Komuniti WhatsApp CTA."""
    if theme == "dark":
        bg = "#0E0E0E"
        fg = "#FFFFFF"
        pill_bg = "#CCEB00"
        pill_fg = "#0E0E0E"
        icon = WA_ICON_DARK
        border = "3px solid #0E0E0E"
    elif theme == "lime":
        bg = "#0E0E0E"
        fg = "#FFFFFF"
        pill_bg = "#EE127B"
        pill_fg = "#FFFFFF"
        icon = WA_ICON_LIGHT
        border = "3px solid #0E0E0E"
    elif theme == "white_on_dark":
        bg = "#1A1B1F"
        fg = "#FFFFFF"
        pill_bg = "#CCEB00"
        pill_fg = "#0E0E0E"
        icon = WA_ICON_DARK
        border = "2px solid rgba(255,255,255,0.16)"
    else:  # pink_light
        bg = "#FFFFFF"
        fg = "#0E0E0E"
        pill_bg = "#0E0E0E"
        pill_fg = "#CCEB00"
        icon = WA_ICON_LIGHT
        border = "3.5px solid #0E0E0E"

    return f"""
    <div style="display:flex; justify-content:space-between; align-items:center;
                background:{bg}; color:{fg}; padding:16px 24px; border:{border};
                border-radius:10px; gap:16px;">
      <div style="display:flex; align-items:center; gap:12px;">
        <span style="display:inline-block; width:12px; height:12px; border-radius:50%; background:#EE127B;"></span>
        <span style="font-size:21px; font-weight:900; letter-spacing:0.06em;">@DHARMASYAMIM</span>
      </div>
      <div style="display:flex; align-items:center; gap:10px; background:{pill_bg}; color:{pill_fg};
                  padding:9px 18px; border-radius:999px; font-size:19px; font-weight:900; letter-spacing:0.01em;">
        {icon}
        <span>Sertai Komuniti WhatsApp &bull; DM &lsquo;KOMUNITI&rsquo;</span>
      </div>
    </div>
    """


def get_margin_note(post: dict) -> str:
    """Extract a crisp handwritten margin note from the post's slides or sub_tag."""
    for sl in post.get("slides", []):
        if sl.get("type") == "point" and sl.get("note"):
            pass
    # Prefer the 3rd slide's crisp note or fallback to sub_tag
    notes = [sl.get("note", "") for sl in post.get("slides", []) if sl.get("type") == "point" and sl.get("note")]
    if notes:
        return notes[-1]
    return post.get("sub_tag", "Adab dulu, baru duit.")


def render_fb_editorial_memo(post: dict, post_num: int, photo_uri: str | None) -> str:
    """Layout 1: Off-white editorial newspaper/memo sheet with pink highlighter, 3 takeaways & margin note."""
    pts_html = ""
    for num, title, desc in post["fb_points"]:
        pts_html += f"""
        <div style="display:flex; gap:24px; align-items:flex-start; padding:28px 0; border-bottom:2.5px solid #0E0E0E;">
          <div class="anton" style="font-size:60px; color:#EE127B; line-height:0.9; min-width:72px; padding-top:4px;">{esc(num)}</div>
          <div style="flex:1;">
            <div style="font-size:32px; font-weight:900; color:#0E0E0E; line-height:1.15; letter-spacing:-0.01em;">{esc(title)}</div>
            <div style="font-size:23px; font-weight:600; color:#2B2B2B; line-height:1.42; margin-top:8px;">{esc(desc)}</div>
          </div>
        </div>
        """

    stamp_html = ""
    if photo_uri:
        stamp_html = f"""
        <div style="position:relative; width:162px; height:162px; flex-shrink:0; background:#FFFFFF;
                    padding:8px 8px 22px 8px; border:3px solid #0E0E0E; box-shadow:6px 6px 0 #0E0E0E;
                    transform:rotate(3deg); margin-left:18px;">
          <img src="{photo_uri}" class="bw-photo" style="width:100%; height:100%; object-position:center 20%; display:block;"/>
          <div style="position:absolute; top:-11px; left:50%; transform:translateX(-50%) rotate(-4deg);
                      width:58px; height:18px; background:rgba(204,235,0,0.92); border:1.5px solid #0E0E0E;"></div>
        </div>
        """

    margin_note = get_margin_note(post)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body class="paper-grid" style="padding:46px 56px 42px; display:flex; flex-direction:column; justify-content:space-between;">
      <!-- Top Editorial Masthead -->
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center; border-top:6px solid #0E0E0E; border-bottom:2.5px solid #0E0E0E; padding:12px 0;">
          <div style="font-size:19px; font-weight:900; letter-spacing:0.14em; color:#0E0E0E;">MEMO BISNES &bull; EDISI #{post_num:02d}</div>
          <div style="background:#0E0E0E; color:#CCEB00; font-size:18px; font-weight:900; letter-spacing:0.1em; padding:6px 14px;">{esc(post['kicker'])}</div>
        </div>

        <!-- Headline + Optional Unique Editorial Stamp -->
        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-top:26px;">
          <div style="flex:1;">
            <div class="anton" style="font-size:76px; color:#0E0E0E; line-height:0.97;">{esc(post['hook_top'])}</div>
            <div style="margin-top:12px; display:inline-block; background:#EE127B; color:#FFFFFF;
                        padding:10px 22px 8px; transform:rotate(-1.2deg); box-shadow:7px 7px 0 #0E0E0E;">
              <span class="anton" style="font-size:72px; line-height:0.96;">{esc(post['hook_highlight'])}</span>
            </div>
          </div>
          {stamp_html}
        </div>
      </div>

      <!-- 3 Crisp Numbered Takeaways -->
      <div style="border-top:4px solid #0E0E0E; margin-top:14px;">
        {pts_html}
      </div>

      <!-- Handwritten Margin Note + Key Strip -->
      <div style="display:flex; justify-content:space-between; align-items:center; gap:24px; margin:12px 0 8px;">
        <div style="flex:1; background:#CCEB00; border:3px solid #0E0E0E; padding:16px 22px; box-shadow:5px 5px 0 #0E0E0E;">
          <div style="font-size:15px; font-weight:900; letter-spacing:0.12em; color:#0E0E0E; opacity:0.75;">NOTA RINGKAS</div>
          <div style="font-size:21px; font-weight:900; color:#0E0E0E; margin-top:3px; line-height:1.25;">{esc(post['sub_tag'].upper())}</div>
        </div>
        <div style="background:#FFFFFF; border:2.5px dashed #EE127B; padding:16px 22px; transform:rotate(-2deg); max-width:350px;">
          <div class="kalam" style="font-size:29px; color:#EE127B; line-height:1.15;">&ldquo;{esc(margin_note)}&rdquo;</div>
        </div>
      </div>

      {footer_bar("dark")}
    </body></html>"""


def render_fb_whatsapp_script(post: dict, post_num: int) -> str:
    """Layout 2: Dark ink canvas with realistic WhatsApp Salah vs Betul speech bubbles + 3 Lime/White rules."""
    script = WHATSAPP_SCRIPTS[post["id"]]
    rules_html = ""
    for num, title, desc in post["fb_points"]:
        rules_html += f"""
        <div style="display:flex; gap:18px; align-items:flex-start; background:#18191D;
                    border-left:6px solid #CCEB00; padding:16px 20px; border-radius:0 10px 10px 0;">
          <div class="anton" style="font-size:38px; color:#CCEB00; line-height:1; min-width:46px;">{esc(num)}</div>
          <div>
            <div style="font-size:24px; font-weight:900; color:#FFFFFF; line-height:1.18;">{esc(title)}</div>
            <div style="font-size:19px; font-weight:500; color:#D1D5DB; line-height:1.35; margin-top:4px;">{esc(desc)}</div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body style="background:#0E0E0E; color:#FFFFFF; padding:46px 54px 42px; display:flex; flex-direction:column; justify-content:space-between;">
      <!-- Top Header -->
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="background:#CCEB00; color:#0E0E0E; font-size:18px; font-weight:900; letter-spacing:0.12em; padding:7px 16px; border-radius:4px;">SKRIP WHATSAPP &bull; #{post_num:02d}</span>
          <span style="font-size:19px; font-weight:800; color:#EE127B; letter-spacing:0.08em;">{esc(post['kicker'])}</span>
        </div>

        <div style="margin-top:20px;">
          <div class="anton" style="font-size:68px; color:#FFFFFF; line-height:0.96;">{esc(post['hook_top'])}</div>
          <div style="margin-top:8px; display:inline-block; background:#EE127B; color:#FFFFFF; padding:6px 18px 4px; transform:rotate(-1deg);">
            <span class="anton" style="font-size:64px; line-height:0.96;">{esc(post['hook_highlight'])}</span>
          </div>
        </div>
      </div>

      <!-- WhatsApp Chat Window Comparison (Salah vs Betul) -->
      <div style="background:#111B21; border:2.5px solid #2A3942; border-radius:18px; padding:22px 24px; margin:16px 0;">
        <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom:14px; margin-bottom:16px; border-bottom:1.5px solid #2A3942;">
          <div style="display:flex; align-items:center; gap:12px;">
            <div style="width:14px; height:14px; border-radius:50%; background:#25D366;"></div>
            <span style="font-size:18px; font-weight:800; color:#E9EDEF; letter-spacing:0.04em;">PERBANDINGAN SKRIP BALASAN</span>
          </div>
          <span style="font-size:16px; font-weight:700; color:#8696A0;">SALAH vs BETUL</span>
        </div>

        <!-- Salah Bubble -->
        <div style="display:flex; flex-direction:column; align-items:flex-start; margin-bottom:16px;">
          <span style="font-size:15px; font-weight:900; color:#FF5C8D; letter-spacing:0.08em; margin-bottom:6px;">&#10007; {esc(script['salah_label'])}</span>
          <div style="background:#202C33; border:2px solid #EE127B; color:#E9EDEF; padding:14px 20px; border-radius:4px 16px 16px 16px; max-width:88%;">
            <div style="font-size:21px; font-weight:600; line-height:1.35;">&ldquo;{esc(script['salah_msg'])}&rdquo;</div>
            <div style="text-align:right; font-size:14px; color:#8696A0; margin-top:4px;">{esc(script['salah_time'])}</div>
          </div>
        </div>

        <!-- Betul Bubble -->
        <div style="display:flex; flex-direction:column; align-items:flex-end;">
          <span style="font-size:15px; font-weight:900; color:#CCEB00; letter-spacing:0.08em; margin-bottom:6px;">&#10003; {esc(script['betul_label'])}</span>
          <div style="background:#005C4B; border:2px solid #CCEB00; color:#FFFFFF; padding:14px 20px; border-radius:16px 4px 16px 16px; max-width:90%;">
            <div style="font-size:21px; font-weight:700; line-height:1.35;">&ldquo;{esc(script['betul_msg'])}&rdquo;</div>
            <div style="text-align:right; font-size:14px; color:#CCEB00; margin-top:4px;">{esc(script['betul_time'])}</div>
          </div>
        </div>
      </div>

      <!-- 3 Quick Action Rules -->
      <div style="display:flex; flex-direction:column; gap:12px; margin-bottom:14px;">
        {rules_html}
      </div>

      {footer_bar("white_on_dark")}
    </body></html>"""


def render_fb_lime_blueprint(post: dict, post_num: int) -> str:
    """Layout 3: Textured Acid Lime poster with bold Hot Pink headline banner, 3 torn-paper step cards & squiggles."""
    cards_html = ""
    rotations = ["-0.8deg", "0.7deg", "-0.5deg"]
    for idx, (num, title, desc) in enumerate(post["fb_points"]):
        rot = rotations[idx % len(rotations)]
        cards_html += f"""
        <div style="filter:drop-shadow(7px 7px 0 #0E0E0E); transform:rotate({rot});">
          <div class="torn-card" style="padding:32px 30px; display:flex; gap:24px; align-items:center;">
            <div style="background:#0E0E0E; color:#CCEB00; width:82px; height:82px; flex-shrink:0;
                        display:flex; align-items:center; justify-content:center; border-radius:8px;">
              <span class="anton" style="font-size:48px; line-height:1;">{esc(num)}</span>
            </div>
            <div style="flex:1;">
              <div style="font-size:30px; font-weight:900; color:#0E0E0E; line-height:1.15;">{esc(title)}</div>
              <div style="font-size:22px; font-weight:600; color:#262626; line-height:1.4; margin-top:6px;">{esc(desc)}</div>
            </div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body class="lime-dots" style="padding:46px 54px 42px; display:flex; flex-direction:column; justify-content:space-between;">
      <!-- Top Bar + Hot Pink Headline Banner -->
      <div style="position:relative;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
          <span style="background:#0E0E0E; color:#FFFFFF; font-size:18px; font-weight:900; letter-spacing:0.12em; padding:8px 16px;">PELAN TINDAKAN &bull; #{post_num:02d}</span>
          <span style="font-size:19px; font-weight:900; color:#0E0E0E; letter-spacing:0.08em; border-bottom:3px solid #0E0E0E; padding-bottom:2px;">{esc(post['kicker'])}</span>
        </div>

        <div style="background:#EE127B; color:#FFFFFF; border:4px solid #0E0E0E; box-shadow:10px 10px 0 #0E0E0E;
                    padding:30px 34px; transform:rotate(-1deg); position:relative;">
          <div class="anton" style="font-size:70px; color:#FFFFFF; line-height:0.96;">{esc(post['hook_top'])}</div>
          <div class="anton" style="font-size:70px; color:#CCEB00; line-height:0.96; margin-top:6px;">{esc(post['hook_highlight'])}</div>
          <div style="position:absolute; right:22px; bottom:-34px; transform:rotate(-6deg);">{SQUIGGLE_INK}</div>
        </div>
      </div>

      <!-- 3 Stacked Torn-Paper Step Cards -->
      <div style="display:flex; flex-direction:column; gap:24px; margin:22px 0 10px;">
        {cards_html}
      </div>

      <!-- Bottom Sub-tag Note -->
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
        <div class="kalam" style="font-size:31px; color:#0E0E0E; line-height:1.2;">&#9733; {esc(post['sub_tag'])}</div>
        <div style="transform:scale(0.86);">{SQUIGGLE_PINK}</div>
      </div>

      {footer_bar("lime")}
    </body></html>"""


def render_fb_pink_checklist(post: dict, post_num: int) -> str:
    """Layout 4: Vibrant Hot Pink poster with a crisp white clipboard/checklist card & 3 checked items."""
    items_html = ""
    for idx, (num, title, desc) in enumerate(post["fb_points"]):
        border_b = "border-bottom:2.5px dashed #D4D4D8;" if idx < 2 else ""
        items_html += f"""
        <div style="display:flex; gap:22px; align-items:flex-start; padding:28px 0; {border_b}">
          <div style="width:56px; height:56px; background:#CCEB00; border:3.5px solid #0E0E0E;
                      border-radius:8px; display:flex; align-items:center; justify-content:center;
                      flex-shrink:0; box-shadow:4px 4px 0 #0E0E0E; margin-top:2px;">
            {CHECK_SVG}
          </div>
          <div style="flex:1;">
            <div style="display:flex; align-items:center; gap:10px;">
              <span style="background:#0E0E0E; color:#FFFFFF; font-size:15px; font-weight:900; padding:3px 9px; border-radius:4px;">LANGKAH {esc(num)}</span>
            </div>
            <div style="font-size:30px; font-weight:900; color:#0E0E0E; line-height:1.15; margin-top:7px;">{esc(title)}</div>
            <div style="font-size:22px; font-weight:600; color:#333333; line-height:1.4; margin-top:6px;">{esc(desc)}</div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body class="pink-dots" style="padding:44px 54px 40px; display:flex; flex-direction:column; justify-content:space-between;">
      <!-- Top Header -->
      <div>
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="background:#CCEB00; color:#0E0E0E; font-size:18px; font-weight:900; letter-spacing:0.12em; padding:7px 16px; border:3px solid #0E0E0E;">SENARAI SEMAK &bull; #{post_num:02d}</span>
          <span style="font-size:19px; font-weight:900; color:#FFFFFF; letter-spacing:0.08em;">{esc(post['kicker'])}</span>
        </div>

        <div style="margin-top:22px;">
          <div class="anton" style="font-size:74px; color:#FFFFFF; line-height:0.95; text-shadow:4px 4px 0 #0E0E0E;">{esc(post['hook_top'])}</div>
          <div style="margin-top:10px; display:inline-block; background:#0E0E0E; color:#CCEB00; padding:8px 22px 6px; transform:rotate(-1deg);">
            <span class="anton" style="font-size:70px; line-height:0.95;">{esc(post['hook_highlight'])}</span>
          </div>
        </div>
      </div>

      <!-- Crisp White Clipboard Checklist Card -->
      <div style="position:relative; margin:24px 0 12px;">
        <!-- Clipboard Metallic/Ink Clip -->
        <div style="position:absolute; top:-22px; left:50%; transform:translateX(-50%);
                    width:228px; height:42px; background:#0E0E0E; border:3.5px solid #FFFFFF;
                    border-radius:10px; display:flex; align-items:center; justify-content:center; z-index:3;">
          <span style="font-size:15px; font-weight:900; color:#CCEB00; letter-spacing:0.14em;">CHECKLIST HARI INI</span>
        </div>

        <div style="background:#FFFFFF; border:4px solid #0E0E0E; border-radius:14px;
                    box-shadow:12px 12px 0 #0E0E0E; padding:36px 36px 26px;">
          {items_html}
          <div style="margin-top:14px; background:#F4F3EE; border-left:6px solid #EE127B; padding:14px 18px;">
            <span style="font-size:19px; font-weight:900; color:#0E0E0E;">FOKUS: </span>
            <span style="font-size:19px; font-weight:700; color:#2B2B2B;">{esc(post['sub_tag'])}</span>
          </div>
        </div>
      </div>

      {footer_bar("pink_light")}
    </body></html>"""


def render_fb_bold_infographic(post: dict, post_num: int) -> str:
    """Layout 5: High-contrast dark charcoal top + crisp white editorial split grid with big 01/02/03 badges & Lime callout."""
    rows_html = ""
    badge_colors = [("#EE127B", "#FFFFFF"), ("#0E0E0E", "#CCEB00"), ("#CCEB00", "#0E0E0E")]
    for idx, (num, title, desc) in enumerate(post["fb_points"]):
        bg_c, fg_c = badge_colors[idx % len(badge_colors)]
        border_b = "border-bottom:3.5px solid #0E0E0E;" if idx < 2 else ""
        rows_html += f"""
        <div style="display:grid; grid-template-columns:148px 1fr; {border_b} flex:1;">
          <div style="background:{bg_c}; color:{fg_c}; display:flex; align-items:center; justify-content:center;
                      border-right:3.5px solid #0E0E0E; padding:28px 10px;">
            <span class="anton" style="font-size:84px; line-height:0.9;">{esc(num)}</span>
          </div>
          <div style="background:#FFFFFF; padding:32px 34px; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size:32px; font-weight:900; color:#0E0E0E; line-height:1.15;">{esc(title)}</div>
            <div style="font-size:23px; font-weight:600; color:#2E2E2E; line-height:1.42; margin-top:8px;">{esc(desc)}</div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body style="background:#FFFFFF; display:flex; flex-direction:column; justify-content:space-between;">
      <!-- Dark Charcoal Top Header Block -->
      <div style="background:#161618; color:#FFFFFF; padding:44px 54px 36px; border-bottom:6px solid #0E0E0E;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="background:#EE127B; color:#FFFFFF; font-size:18px; font-weight:900; letter-spacing:0.12em; padding:7px 16px;">INFOGRAFIK &bull; #{post_num:02d}</span>
          <span style="font-size:19px; font-weight:800; color:#CCEB00; letter-spacing:0.1em;">{esc(post['kicker'])}</span>
        </div>
        <div style="margin-top:22px;">
          <div class="anton" style="font-size:74px; color:#FFFFFF; line-height:0.96;">{esc(post['hook_top'])}</div>
          <div class="anton" style="font-size:74px; color:#CCEB00; line-height:0.96; margin-top:6px;">{esc(post['hook_highlight'])}</div>
        </div>
      </div>

      <!-- White Editorial Split Grid -->
      <div style="padding:32px 54px 34px; flex:1; display:flex; flex-direction:column; justify-content:space-between; gap:24px;">
        <div style="border:3.5px solid #0E0E0E; box-shadow:10px 10px 0 #0E0E0E; overflow:hidden; flex:1; display:flex; flex-direction:column;">
          {rows_html}
        </div>

        <!-- Acid Lime Callout Strip -->
        <div style="background:#CCEB00; border:3.5px solid #0E0E0E; padding:20px 26px;
                    display:flex; justify-content:space-between; align-items:center; gap:18px; box-shadow:6px 6px 0 #0E0E0E;">
          <div>
            <div style="font-size:15px; font-weight:900; letter-spacing:0.12em; color:#0E0E0E;">PRINSIP UTAMA</div>
            <div style="font-size:23px; font-weight:900; color:#0E0E0E; line-height:1.22; margin-top:2px;">{esc(post['sub_tag'].upper())}</div>
          </div>
          <div class="anton" style="font-size:40px; color:#EE127B; flex-shrink:0;">SAVE &rarr;</div>
        </div>

        <div>
          {footer_bar("dark")}
        </div>
      </div>
    </body></html>"""


def build_fb_html(post: dict, post_num: int) -> tuple[str, str, str | None]:
    pid = post["id"]
    layout = LAYOUT_MAP[pid]
    photo_file = UNIQUE_PHOTO_STAMPS.get(pid)
    photo_uri = photo_to_data_uri(photo_file) if photo_file else None

    if layout == "fb_editorial_memo":
        html = render_fb_editorial_memo(post, post_num, photo_uri)
    elif layout == "fb_whatsapp_script":
        html = render_fb_whatsapp_script(post, post_num)
    elif layout == "fb_lime_blueprint":
        html = render_fb_lime_blueprint(post, post_num)
    elif layout == "fb_pink_checklist":
        html = render_fb_pink_checklist(post, post_num)
    elif layout == "fb_bold_infographic":
        html = render_fb_bold_infographic(post, post_num)
    else:
        raise ValueError(f"Unknown layout: {layout}")

    if "korang" in html.lower():
        raise ValueError(f"Forbidden word 'korang' detected in {pid}")

    return html, layout, photo_file


def main() -> None:
    posts = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    assert len(posts) == 21, f"Expected 21 posts, got {len(posts)}"

    # Verify zero photo repetition
    used_photos = list(UNIQUE_PHOTO_STAMPS.values())
    assert len(used_photos) == len(set(used_photos)), "Duplicate photo detected in UNIQUE_PHOTO_STAMPS!"
    assert len(used_photos) <= 4, "Too many photos used on FB posters!"

    poster_paths: list[pathlib.Path] = []
    layout_counts: dict[str, int] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1080, "height": 1350})

        for idx, post in enumerate(posts, start=1):
            pid = post["id"]
            pdir = CAMPAIGN_DIR / pid
            pdir.mkdir(parents=True, exist_ok=True)

            html_str, layout, photo_file = build_fb_html(post, idx)
            layout_counts[layout] = layout_counts.get(layout, 0) + 1

            page.set_content(html_str, wait_until="networkidle")
            # Ensure fonts are loaded
            page.evaluate("() => document.fonts.ready")

            out_path = pdir / "fb_poster.png"
            page.screenshot(path=str(out_path))
            poster_paths.append(out_path)
            photo_note = f" [photo={photo_file}]" if photo_file else ""
            print(f"[OK {idx:02d}/21] {pid} -> {layout}{photo_note}")

        browser.close()

    # Assemble 3x7 Contact Sheet Preview (Day 1 top-left -> Day 7 bottom-right)
    cell_w, cell_h, gap = 360, 450, 10
    sheet = Image.new("RGB", (cell_w * 3 + gap * 4, cell_h * 7 + gap * 8), (235, 235, 235))
    for i, path in enumerate(poster_paths):
        r, c = divmod(i, 3)
        tile = Image.open(path).resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(tile, (gap + c * (cell_w + gap), gap + r * (cell_h + gap)))

    v5_sheet_path = ARTIFACT_DIR / "week1_fb_21sheet_v5.png"
    sheet.save(v5_sheet_path, format="PNG")
    sheet_path = ARTIFACT_DIR / "week1_fb_21sheet_preview.png"
    sheet.save(sheet_path, format="PNG")

    # Copy 1 representative FB poster (Editorial Memo with real Sir Dharma stamp: g1-06-day2-pm2)
    sample_src = CAMPAIGN_DIR / "g1-06-day2-pm2" / "fb_poster.png"
    sample_dst = ARTIFACT_DIR / "sample_fb_v2_poster.png"
    shutil.copy2(sample_src, sample_dst)

    print("\n=== FB WEEK 1 V5 BUILD COMPLETE ===")
    print("Layout distribution:", json.dumps(layout_counts, indent=2))
    print(f"Unique real Sir Dharma photos used ({len(used_photos)}/21): {used_photos}")
    print(f"V5 Contact sheet: {v5_sheet_path}")
    print(f"Sample poster: {sample_dst}")


if __name__ == "__main__":
    main()
