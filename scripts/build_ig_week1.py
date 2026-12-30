#!/usr/bin/env python3
"""Build all 21 Instagram 5-slide seamless carousels (105 PNGs) for Sir Dharma Syamim
(@dharmasyamim) Week 1 Campaign (2027-01-week1) — V4 21-Distinct-Visual-Worlds Grid:
  - MAX 2 REAL SIR DHARMA STUDIO PORTRAITS: studio_02 (Row 0) & studio_04 (Row 5) — far apart.
  - 6 DISTINCT NON-STUDIO DRIVE SCENES: event_10 (stage), coaching_15 (podcast),
    coaching_16 (sofa candid), coaching_19 (hijabi roundtable), media_20_utusan
    (ripped Utusan Malaysia newspaper collage), proof_21_whiteboard_27k (RM26,949.35 proof).
  - 6 UNIQUE TACTILE OBJECT PLATES: v2_billboard (ONLY 1 billboard), v2_megaphone,
    v2_folders, v2_typewriter (ONLY 1 typewriter), notebook, phone_coffee.
    (bw_typewriter_paper & bw_billboard_sky REMOVED; ZERO generic AI faces.)
  - 7 UNIQUE PHOTO-FREE EDITORIAL GRAPHICS (1 per row): WhatsApp chat bubble UI,
    thermal sales receipt, 12 vs 2 choice matrix, Kopi RM15 vs Produk RM50 split,
    70% crossed-out data contrast, ripped newspaper quote strips, 10% energy bar sticky wall.
  - STRICT COLOR & CATEGORY BALANCE: Zero horizontal/vertical bg_family collisions,
    7 Dark/B&W (K), 5 Off-White (W), 4 Hot Pink (P), 4 Acid Lime (L), 1 Blue Sky (S).
  - Slide 1 pristine cover (no connecting ribbon across Slide 1).
  - Slides 2-5 seamlessly connected via dual Pink + Lime vector ribbon.
  - Mandatory Slide 5 CTA inviting readers to join Komuniti WhatsApp Sir Dharma.
  - Outputs:
      * brands/sir-dharma-syamim/campaigns/2027-01-week1/<post_id>/ig_slide_01..05.png
      * ARTIFACT_DIR/week1_ig_21grid_v4.png (+ week1_ig_21grid_preview.png)
      * ARTIFACT_DIR/sample_ig_cta_slide5.png
"""

import base64
import html as html_lib
import io
import json
import pathlib
import re
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "brands" / "sir-dharma-syamim" / "campaigns" / "2027-01-week1"
PLAN_PATH = OUT_DIR / "week1_plan.json"
ARTIFACT_DIR = pathlib.Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/170147e6-5b3f-44b7-851e-29c0209e69de"
)
DRIVE_DIR = ARTIFACT_DIR / "scratch" / "drive_assets"
MANIFEST_PATH = DRIVE_DIR / "drive_manifest.json"
V5_MANIFEST_PATH = DRIVE_DIR / "v5_replacements.json"

# 6 Unique Non-Human Tactile Object Plates (MAX 1 typewriter, MAX 1 billboard; NO AI faces!)
TACTILE_FILES = {
    "v2_billboard": ARTIFACT_DIR / "v2_t1_billboard_pink_1798630299063.jpg",
    "v2_megaphone": ARTIFACT_DIR / "v2_t2_lime_megaphone_1798630301475.jpg",
    "v2_folders": ARTIFACT_DIR / "v2_t4_lime_folders_1798630302338.jpg",
    "v2_typewriter": ARTIFACT_DIR / "v2_t5_pink_typewriter_1798630302864.jpg",
    "notebook": ARTIFACT_DIR / "bw_notebook_pen_1798629583803.jpg",
    "phone_coffee": ARTIFACT_DIR / "bw_smartphone_coffee_1798629587386.jpg",
}

# 2 Fresh Anchor Editorial Portraits (Row 0 & Row 5 — far apart, zero December IG overlap!)
STUDIO_FILES = {
    "sd_coaching_17": DRIVE_DIR / "coaching_17_WA0006.jpg",
    "sd_event_13": DRIVE_DIR / "event_13_IMG_6759.jpg",
}

# 6 Distinct Non-Studio Real Sir Dharma Drive Scenes (zero repetition, zero December IG overlap, visually vetted)
REAL_SCENE_FILES = {
    "sd_event_10": DRIVE_DIR / "event_10_IMG_6651.jpg",
    "sd_coaching_15": DRIVE_DIR / "coaching_15_WA0025.jpg",
    "sd_coaching_16": DRIVE_DIR / "coaching_16_WA0005.jpg",
    "sd_buku_06": DRIVE_DIR / "v5_fresh" / "buku_06_wa2023_04_28.jpg",
    "sd_media_utusan": DRIVE_DIR / "media_20_utusan.jpg",
    "sd_buku_05": DRIVE_DIR / "v5_fresh" / "buku_05_wa2023_04_12.jpg",
}

SIR_DHARMA_FILES = {**STUDIO_FILES, **REAL_SCENE_FILES}
PHOTO_FILES = {**TACTILE_FILES, **SIR_DHARMA_FILES}

FORBIDDEN_ASSETS = {
    "bw_entrepreneur_laptop",
    "bw_founder_phone",
    "bw_team_meeting",
    "bw_typewriter_paper",
    "bw_billboard_sky",
    # Overlapped December live @dharmasyamim photos banned in V5:
    "studio_02_IMG_0240.jpg",
    "studio_04_IMG_0244.jpg",
    "proof_21_whiteboard_27k.jpg",
    "coaching_19_fb_kelas.jpg",
}

# V5 21-Distinct-Visual-Worlds 3x7 IG Grid (newest top-left -> oldest bottom-right):
# Categories: S = Anchor Portrait (2), R = Real Scene/Proof (6),
#             T = Tactile Object Plate (6), G = Photo-Free Graphic (7)
# Color counts: 7 K, 5 W, 4 P, 4 L, 1 S (zero horizontal/vertical collisions!)
#   R0 (Day 7): w1-21 S(K) | w1-20 G(P) | w1-19 R(W)
#   R1 (Day 6): w1-18 T(S) | w1-17 R(K) | w1-16 G(L)
#   R2 (Day 5): w1-15 G(W) | w1-14 T(P) | w1-13 R(K)
#   R3 (Day 4): w1-12 T(K) | w1-11 G(L) | w1-10 R(W)
#   R4 (Day 3): g1-09 G(P) | g1-08 R(W) | g1-07 T(K)
#   R5 (Day 2): g1-06 T(L) | g1-05 S(K) | g1-04 G(W)
#   R6 (Day 1): g1-03 R(P) | g1-02 T(L) | g1-01 G(K)
COVER_ASSIGNMENTS = {
    # Day 1 (Row 6 - Bottom of Grid)
    "g1-01-day1-am": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_thermal_receipt",
        "bg_family": "K",
    },
    "g1-02-day1-pm1": {
        "tile_type": "T",
        "asset": "v2_megaphone",
        "layout": "lime_megaphone",
        "bg_family": "L",
    },
    "g1-03-day1-pm2": {
        "tile_type": "R",
        "asset": "sd_buku_06",
        "layout": "sd_roundtable_pink_frame",
        "bg_family": "P",
        "obj_pos": "42% 35%",
    },
    # Day 2 (Row 5)
    "g1-04-day2-am": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_wa_chat_paper",
        "bg_family": "W",
    },
    "g1-05-day2-pm1": {
        "tile_type": "S",
        "asset": "sd_event_13",
        "layout": "sd_bw_bottom_lime",
        "bg_family": "K",
        "obj_pos": "38% 18%",
    },
    "g1-06-day2-pm2": {
        "tile_type": "T",
        "asset": "v2_folders",
        "layout": "lime_folders",
        "bg_family": "L",
    },
    # Day 3 (Row 4)
    "g1-07-day3-am": {
        "tile_type": "T",
        "asset": "notebook",
        "layout": "notebook_sticky",
        "bg_family": "K",
    },
    "g1-08-day3-pm1": {
        "tile_type": "R",
        "asset": "sd_event_10",
        "layout": "sd_stage_polaroid_paper",
        "bg_family": "W",
        "obj_pos": "center 22%",
    },
    "g1-09-day3-pm2": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_ripped_quotes_pink",
        "bg_family": "P",
    },
    # Day 4 (Row 3)
    "w1-10-day4-am": {
        "tile_type": "R",
        "asset": "sd_coaching_16",
        "layout": "sd_editorial_fade_top",
        "bg_family": "W",
        "obj_pos": "38% 15%",
    },
    "w1-11-day4-pm1": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_before_after_lime",
        "bg_family": "L",
    },
    "w1-12-day4-pm2": {
        "tile_type": "T",
        "asset": "phone_coffee",
        "layout": "bw_phone_coffee",
        "bg_family": "K",
    },
    # Day 5 (Row 2)
    "w1-13-day5-am": {
        "tile_type": "R",
        "asset": "sd_coaching_15",
        "layout": "sd_podcast_cinema_dark",
        "bg_family": "K",
        "obj_pos": "center 20%",
    },
    "w1-14-day5-pm1": {
        "tile_type": "T",
        "asset": "v2_typewriter",
        "layout": "pink_typewriter",
        "bg_family": "P",
    },
    "w1-15-day5-pm2": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_sticky_wall_paper",
        "bg_family": "W",
    },
    # Day 6 (Row 1)
    "w1-16-day6-am": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_choice_matrix_lime",
        "bg_family": "L",
    },
    "w1-17-day6-pm1": {
        "tile_type": "R",
        "asset": "sd_buku_05",
        "layout": "sd_whiteboard_proof_dark",
        "bg_family": "K",
        "obj_pos": "72% 30%",
    },
    "w1-18-day6-pm2": {
        "tile_type": "T",
        "asset": "v2_billboard",
        "layout": "billboard_blue_sky",
        "bg_family": "S",
    },
    # Day 7 (Row 0 - Top of Grid)
    "w1-19-day7-am": {
        "tile_type": "R",
        "asset": "sd_media_utusan",
        "layout": "sd_utusan_newspaper_collage",
        "bg_family": "W",
    },
    "w1-20-day7-pm1": {
        "tile_type": "G",
        "asset": None,
        "layout": "pf_editorial_chart_pink",
        "bg_family": "P",
    },
    "w1-21-day7-pm2": {
        "tile_type": "S",
        "asset": "sd_coaching_17",
        "layout": "sd_bw_bottom_pink",
        "bg_family": "K",
        "obj_pos": "54% 25%",
    },
}


def to_data_uri(path: pathlib.Path, max_dim: int = 1600) -> str:
    """Load image, downscale oversized DSLR photos for fast crisp rendering, return JPEG data URI."""
    img = Image.open(path)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    if max(img.size) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def load_assets() -> dict[str, str]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    approved_names = {a["filename"] for a in manifest["assets"]}
    if V5_MANIFEST_PATH.exists():
        v5_manifest = json.loads(V5_MANIFEST_PATH.read_text(encoding="utf-8"))
        for entry in v5_manifest.get("replacements", {}).values():
            approved_names.add(entry["filename"])
    loaded = {}
    for key, p in PHOTO_FILES.items():
        if not p.exists():
            raise FileNotFoundError(f"Missing photo asset: {p}")
        for bad in FORBIDDEN_ASSETS:
            assert bad not in p.name, f"Forbidden asset detected: {p.name}"
        if key in SIR_DHARMA_FILES:
            assert p.name in approved_names, f"Drive photo {p.name} not in approved manifests!"
        loaded[key] = to_data_uri(p)
    return loaded


COMMON_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800;900&family=Kalam:wght@700&family=Playfair+Display:ital,wght@1,700;1,800&family=Space+Mono:wght@700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --pink: #EE127B;
  --lime: #CCEB00;
  --paper: #F4F3EE;
  --ink: #0E0E0E;
  --white: #FFFFFF;
}
body {
  font-family: 'Inter', sans-serif;
  background: #111;
  -webkit-font-smoothing: antialiased;
}
.anton { font-family: 'Anton', 'Impact', sans-serif; letter-spacing: 0.015em; line-height: 0.94; text-transform: uppercase; }
.kalam { font-family: 'Kalam', cursive; }
.serif-it { font-family: 'Playfair Display', Georgia, serif; font-style: italic; font-weight: 800; }
.mono { font-family: 'Space Mono', 'Courier New', monospace; font-weight: 700; }
.bw-photo { filter: grayscale(100%) contrast(1.22) brightness(0.95); object-fit: cover; }

.highlight-pink {
  display: inline-block;
  background: var(--pink);
  color: var(--white);
  padding: 8px 22px 6px;
  transform: rotate(-1.5deg);
  box-shadow: 0 10px 24px rgba(0,0,0,0.28);
}
.highlight-lime {
  display: inline-block;
  background: var(--lime);
  color: var(--ink);
  padding: 8px 22px 6px;
  transform: rotate(-1.3deg);
  box-shadow: 0 10px 24px rgba(0,0,0,0.22);
}
.highlight-black {
  display: inline-block;
  background: var(--ink);
  color: var(--white);
  padding: 8px 22px 6px;
  transform: rotate(-1.2deg);
  box-shadow: 0 10px 24px rgba(0,0,0,0.26);
}
.torn-paper {
  background: var(--paper);
  color: var(--ink);
  padding: 22px 30px;
  box-shadow: 0 14px 30px rgba(0,0,0,0.26);
  clip-path: polygon(0% 3%, 8% 0%, 19% 4%, 31% 1%, 45% 4%, 58% 0%, 72% 3%, 85% 1%, 94% 4%, 100% 1%, 99% 96%, 89% 100%, 76% 96%, 63% 99%, 49% 96%, 35% 100%, 21% 96%, 9% 99%, 1% 96%);
}
.ripped-clip {
  clip-path: polygon(1% 2%, 11% 0%, 24% 2%, 38% 0%, 52% 2%, 67% 0%, 82% 2%, 94% 0%, 100% 2%, 99% 98%, 88% 100%, 74% 97%, 59% 100%, 44% 97%, 29% 100%, 14% 98%, 0% 100%);
}
.receipt-edge {
  clip-path: polygon(
    0% 1.5%, 4% 0%, 8% 1.5%, 12% 0%, 16% 1.5%, 20% 0%, 24% 1.5%, 28% 0%, 32% 1.5%, 36% 0%, 40% 1.5%, 44% 0%, 48% 1.5%, 52% 0%, 56% 1.5%, 60% 0%, 64% 1.5%, 68% 0%, 72% 1.5%, 76% 0%, 80% 1.5%, 84% 0%, 88% 1.5%, 92% 0%, 96% 1.5%, 100% 0%,
    100% 98.5%, 96% 100%, 92% 98.5%, 88% 100%, 84% 98.5%, 80% 100%, 76% 98.5%, 72% 100%, 68% 98.5%, 64% 100%, 60% 98.5%, 56% 100%, 52% 98.5%, 48% 100%, 44% 98.5%, 40% 100%, 36% 98.5%, 32% 100%, 28% 98.5%, 24% 100%, 20% 98.5%, 16% 100%, 12% 98.5%, 8% 100%, 4% 98.5%, 0% 100%
  );
}
.kicker-pill {
  display: inline-block;
  font-size: 20px;
  font-weight: 900;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  padding: 9px 20px;
  border-radius: 4px;
}
.handle-tag {
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  opacity: 0.88;
}
.paper-grid {
  background-image:
    linear-gradient(rgba(14,14,14,0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(14,14,14,0.055) 1px, transparent 1px);
  background-size: 42px 42px;
}
.dark-grid {
  background-image:
    linear-gradient(rgba(255,255,255,0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.06) 1px, transparent 1px);
  background-size: 44px 44px;
}
.halftone-dots {
  background-image: radial-gradient(rgba(14,14,14,0.12) 2px, transparent 2px);
  background-size: 22px 22px;
}
.halftone-white {
  background-image: radial-gradient(rgba(255,255,255,0.14) 2px, transparent 2px);
  background-size: 24px 24px;
}
"""

SQUIGGLE_BLACK = """<svg width="130" height="72" viewBox="0 0 130 72" fill="none"><path d="M8 58 L36 14 L52 54 L88 12 L96 58 L122 26" stroke="#0E0E0E" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
SQUIGGLE_WHITE = """<svg width="130" height="72" viewBox="0 0 130 72" fill="none"><path d="M8 58 L36 14 L52 54 L88 12 L96 58 L122 26" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/></svg>"""
SQUIGGLE_LIME = """<svg width="140" height="76" viewBox="0 0 140 76" fill="none"><path d="M8 62 L38 14 L56 58 L92 10 L102 62 L132 24" stroke="#CCEB00" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
SQUIGGLE_PINK = """<svg width="136" height="74" viewBox="0 0 136 74" fill="none"><path d="M8 60 L38 14 L54 56 L90 12 L100 60 L128 24" stroke="#EE127B" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

STARBURST_LIME = """<svg width="116" height="116" viewBox="0 0 120 120" fill="none"><path d="M60 6 L70 42 L106 24 L82 54 L114 70 L76 74 L86 112 L58 84 L32 110 L42 74 L6 66 L38 52 L18 20 L50 42 Z" fill="#CCEB00" stroke="#0E0E0E" stroke-width="4"/></svg>"""

WA_ICON_SVG = """<svg width="52" height="52" viewBox="0 0 48 48" fill="none">
  <circle cx="24" cy="24" r="22" fill="#25D366" stroke="#0E0E0E" stroke-width="3.5"/>
  <path d="M16.5 31.5 L18.2 26.8 C17.1 25.1 16.6 23.1 16.9 21 C17.5 17.3 20.6 14.5 24.4 14.5 C28.6 14.5 32 17.9 32 22.1 C32 26.3 28.6 29.7 24.4 29.7 C22.9 29.7 21.5 29.3 20.3 28.5 L16.5 31.5 Z" fill="#FFFFFF"/>
  <path d="M21.4 19.2 C21.1 18.6 20.8 18.6 20.5 18.6 C20.2 18.6 19.7 18.8 19.5 19.2 C19.2 19.6 18.7 20.3 18.7 21.4 C18.7 22.5 19.5 23.7 19.6 23.9 C19.8 24.1 21.2 26.3 23.5 27.2 C25.4 28 25.8 27.8 26.3 27.7 C26.8 27.6 27.8 27 28 26.4 C28.2 25.8 28.2 25.3 28.1 25.2 C28 25.1 27.8 25 27.4 24.8 C27 24.6 25.9 24.1 25.6 24 C25.3 23.9 25.1 23.9 24.9 24.2 C24.7 24.5 24.2 25.1 24 25.3 C23.8 25.5 23.6 25.5 23.3 25.3 C22.9 25.1 22 24.8 21 23.9 C20.2 23.2 19.7 22.3 19.5 22 C19.4 21.7 19.5 21.5 19.7 21.3 C19.9 21.1 20.1 20.8 20.3 20.6 C20.4 20.4 20.5 20.2 20.6 20 C20.7 19.8 20.6 19.6 20.5 19.4 L21.4 19.2 Z" fill="#25D366"/>
</svg>"""


def esc(text: str) -> str:
    return html_lib.escape(str(text))


def build_cover_html(post: dict, cfg: dict, assets: dict[str, str], x_offset: int = 0) -> str:
    layout = cfg["layout"]
    asset_key = cfg["asset"]
    img = assets[asset_key] if asset_key else ""
    obj_pos = cfg.get("obj_pos", "center 20%")
    top = esc(post["hook_top"])
    hl = esc(post["hook_highlight"])
    sub = esc(post["sub_tag"])
    kicker = esc(post["kicker"])

    # =========================================================================
    # A. MAX 2 SIR DHARMA STUDIO SUIT PORTRAITS (Row 0 & Row 5 — Far Apart)
    # =========================================================================

    if layout == "sd_bw_bottom_pink":
        # Row 0 (w1-21): Full-bleed B&W standing studio suit portrait, Hot Pink highlight
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#0E0E0E;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.20) brightness(0.90);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, rgba(14,14,14,0.42) 0%, rgba(14,14,14,0.04) 24%, rgba(14,14,14,0.12) 52%, rgba(14,14,14,0.92) 82%, rgba(14,14,14,0.98) 100%);"></div>
          <div style="position:absolute; top:62px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#CCEB00; color:#0E0E0E;">{kicker}</span>
            <span class="handle-tag" style="color:#FFFFFF; text-shadow:0 2px 8px rgba(0,0,0,0.6);">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:140px; right:58px; transform:rotate(-8deg);">{SQUIGGLE_LIME}</div>
          <div style="position:absolute; left:64px; right:64px; bottom:74px;">
            <div class="anton" style="font-size:88px; color:#FFFFFF; line-height:0.94; text-shadow:0 8px 26px rgba(0,0,0,0.65);">{top}</div>
            <div class="anton highlight-pink" style="font-size:86px; margin-top:14px;">{hl}</div>
            <div style="margin-top:24px;">
              <span class="torn-paper" style="display:inline-block; border-left:14px solid #CCEB00; padding:16px 28px; font-size:27px; font-weight:900; color:#0E0E0E; max-width:860px;">{sub}</span>
            </div>
          </div>
        </div>
        """

    if layout == "sd_bw_bottom_lime":
        # Row 5 (g1-05): Full-bleed B&W seated pointing studio portrait, Acid Lime highlight
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#0E0E0E;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.22) brightness(0.90);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, rgba(14,14,14,0.42) 0%, rgba(14,14,14,0.04) 24%, rgba(14,14,14,0.12) 52%, rgba(14,14,14,0.92) 82%, rgba(14,14,14,0.98) 100%);"></div>
          <div style="position:absolute; top:62px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#EE127B; color:#FFFFFF;">{kicker}</span>
            <span class="handle-tag" style="color:#FFFFFF; text-shadow:0 2px 8px rgba(0,0,0,0.6);">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:140px; right:58px; transform:rotate(8deg);">{SQUIGGLE_PINK}</div>
          <div style="position:absolute; left:64px; right:64px; bottom:74px;">
            <div class="anton" style="font-size:88px; color:#FFFFFF; line-height:0.94; text-shadow:0 8px 26px rgba(0,0,0,0.65);">{top}</div>
            <div class="anton highlight-lime" style="font-size:86px; margin-top:14px;">{hl}</div>
            <div style="margin-top:24px;">
              <span class="torn-paper" style="display:inline-block; border-left:14px solid #EE127B; padding:16px 28px; font-size:27px; font-weight:900; color:#0E0E0E; max-width:860px;">{sub}</span>
            </div>
          </div>
        </div>
        """

    # =========================================================================
    # B. 6 DISTINCT NON-STUDIO REAL SIR DHARMA DRIVE SCENES (6 Unique Worlds!)
    # =========================================================================

    if layout == "sd_utusan_newspaper_collage":
        # Row 0 (w1-19): Ripped Utusan Malaysia Newspaper Editorial Collage on Off-White Paper
        return f"""
        <div class="slide paper-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#F4F3EE; color:#0E0E0E;">
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">LIPUTAN UTUSAN • @DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:132px; left:64px; right:64px;">
            <div class="anton" style="font-size:86px; color:#0E0E0E; line-height:0.93;">{top}</div>
            <div class="anton highlight-pink" style="font-size:84px; margin-top:12px;">{hl}</div>
          </div>
          <!-- Ripped Newspaper Clipping zoomed cleanly onto 'mode / Pelopor produk pati lidah buaya' -->
          <div style="position:absolute; top:458px; left:72px; right:72px; height:610px; transform:rotate(-1.8deg); filter:drop-shadow(0 18px 28px rgba(0,0,0,0.28));">
            <div class="ripped-clip" style="width:100%; height:100%; overflow:hidden; background:#DDDAD0; border:5px solid #0E0E0E; position:relative;">
              <img src="{img}" style="position:absolute; top:-225px; left:-245px; width:1260px; height:1260px; object-fit:cover; filter:contrast(1.12) saturate(0.82);"/>
              <div style="position:absolute; bottom:0; left:0; right:0; height:90px; background:linear-gradient(180deg, transparent, rgba(14,14,14,0.55));"></div>
              <div style="position:absolute; bottom:20px; left:24px; background:#CCEB00; color:#0E0E0E; border:3px solid #0E0E0E; padding:8px 18px; font-size:21px; font-weight:900; letter-spacing:0.06em;">
                KERATAN AKHBAR SEBENAR • UTUSAN MALAYSIA
              </div>
            </div>
          </div>
          <!-- Masking tape strips -->
          <div style="position:absolute; top:436px; left:118px; width:180px; height:42px; background:rgba(204,235,0,0.92); border:3px solid #0E0E0E; transform:rotate(-11deg); box-shadow:4px 4px 0 rgba(0,0,0,0.2);"></div>
          <div style="position:absolute; top:444px; right:102px; width:170px; height:42px; background:rgba(238,18,123,0.92); border:3px solid #0E0E0E; transform:rotate(9deg); box-shadow:4px 4px 0 rgba(0,0,0,0.2);"></div>
          <div style="position:absolute; bottom:188px; right:56px; transform:rotate(-12deg);">{SQUIGGLE_BLACK}</div>
          <div style="position:absolute; bottom:58px; left:64px; right:64px; background:#0E0E0E; color:#FFFFFF; padding:24px 32px; border-left:14px solid #CCEB00; box-shadow:10px 10px 0 #EE127B;">
            <div class="anton" style="font-size:38px; color:#FFFFFF; letter-spacing:0.03em; line-height:1.1;">{sub}</div>
          </div>
        </div>
        """

    if layout == "sd_whiteboard_proof_dark":
        # Row 1 (w1-17): Real Training Room Whiteboard Sales Framework framed on Dark Ink Canvas
        return f"""
        <div class="slide dark-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#0E0E0E; color:#FFFFFF;">
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#EE127B; color:#FFFFFF;">{kicker}</span>
            <span class="handle-tag" style="color:#CCEB00;">BENGKEL REAL • @DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:130px; left:64px; right:64px;">
            <div class="anton" style="font-size:86px; color:#FFFFFF; line-height:0.93;">{top}</div>
            <div class="anton highlight-lime" style="font-size:84px; margin-top:12px;">{hl}</div>
          </div>
          <!-- Real Whiteboard Framework Window -->
          <div style="position:absolute; top:458px; left:58px; right:58px; height:610px; background:#FFFFFF; border:6px solid #CCEB00; box-shadow:16px 16px 0 #EE127B; transform:rotate(1.1deg); overflow:hidden;">
            <img src="{img}" style="width:100%; height:100%; object-fit:cover; object-position:{obj_pos}; filter:contrast(1.10) saturate(1.08);"/>
            <div style="position:absolute; bottom:18px; left:18px; background:#0E0E0E; color:#CCEB00; border:3px solid #CCEB00; padding:10px 20px; transform:rotate(-1.5deg); box-shadow:6px 6px 0 #EE127B;">
              <div style="font-size:17px; font-weight:900; letter-spacing:0.1em; color:#FFFFFF;">SESI BENGKEL SEBENAR</div>
              <div class="anton" style="font-size:38px; color:#CCEB00; line-height:1;">FRAMEWORK CLOSING</div>
            </div>
          </div>
          <div style="position:absolute; bottom:180px; right:54px; transform:rotate(-8deg);">{SQUIGGLE_LIME}</div>
          <div class="torn-paper" style="position:absolute; bottom:58px; left:64px; right:64px; border-left:14px solid #EE127B; padding:22px 30px;">
            <div style="font-size:29px; font-weight:900; color:#0E0E0E; line-height:1.2;">{sub}</div>
          </div>
        </div>
        """

    if layout == "sd_podcast_cinema_dark":
        # Row 2 (w1-13): Two-Man Podcast Studio Cinematic B&W Cover
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#0E0E0E;">
          <img src="{img}" style="position:absolute; top:120px; left:0; width:100%; height:760px; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.24) brightness(0.95);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, #0E0E0E 0%, #0E0E0E 12%, rgba(14,14,14,0.12) 24%, rgba(14,14,14,0.08) 54%, rgba(14,14,14,0.92) 70%, #0E0E0E 80%, #0E0E0E 100%);"></div>
          <!-- Broadcast ON AIR Header -->
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <div style="display:flex; align-items:center; gap:14px; background:#1A1A1A; border:3px solid #EE127B; padding:8px 20px;">
              <span style="width:16px; height:16px; border-radius:50%; background:#EE127B; display:inline-block;"></span>
              <span class="mono" style="font-size:20px; color:#FFFFFF; letter-spacing:0.1em;">PODCAST • {kicker}</span>
            </div>
            <span class="handle-tag" style="color:#CCEB00;">@DHARMASYAMIM</span>
          </div>
          <!-- Soundwave bar accent -->
          <div style="position:absolute; top:760px; right:64px; display:flex; align-items:flex-end; gap:8px;">
            <div style="width:10px; height:32px; background:#CCEB00;"></div>
            <div style="width:10px; height:58px; background:#EE127B;"></div>
            <div style="width:10px; height:42px; background:#CCEB00;"></div>
            <div style="width:10px; height:74px; background:#EE127B;"></div>
            <div style="width:10px; height:38px; background:#CCEB00;"></div>
            <div style="width:10px; height:52px; background:#FFFFFF;"></div>
          </div>
          <div style="position:absolute; left:64px; right:64px; bottom:74px;">
            <div class="anton" style="font-size:80px; color:#FFFFFF; line-height:0.94;">{top}</div>
            <div class="anton highlight-pink" style="font-size:82px; margin-top:14px;">{hl}</div>
            <div style="margin-top:24px; background:#181818; border-left:12px solid #CCEB00; padding:18px 26px;">
              <div style="font-size:27px; font-weight:800; color:#F4F3EE; line-height:1.25;">{sub}</div>
            </div>
          </div>
        </div>
        """

    if layout == "sd_editorial_fade_top":
        # Row 3 (w1-10): Off-White Paper top editorial fading into candid sofa gesturing B&W photo
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#F4F3EE;">
          <img src="{img}" style="position:absolute; left:0; right:0; bottom:0; width:100%; height:62%; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.22) brightness(0.96);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, #F4F3EE 0%, #F4F3EE 36%, rgba(244,243,238,0.85) 40%, rgba(244,243,238,0.0) 48%);"></div>
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:136px; left:64px; right:64px; text-align:center;">
            <div class="anton" style="font-size:88px; color:#0E0E0E; line-height:0.94;">{top}</div>
            <div class="anton highlight-pink" style="font-size:86px; margin-top:12px;">{hl}</div>
            <div style="margin-top:20px;">
              <span class="serif-it highlight-lime" style="font-size:34px; padding:8px 28px; transform:rotate(-1.8deg);">{sub}</span>
            </div>
          </div>
          <div style="position:absolute; top:525px; right:62px; transform:rotate(-10deg);">{SQUIGGLE_BLACK}</div>
        </div>
        """

    if layout == "sd_stage_polaroid_paper":
        # Row 4 (g1-08): Off-White Paper Grid with Tilted B&W DSLR Stage Polaroid Print
        return f"""
        <div class="slide paper-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#F4F3EE; color:#0E0E0E;">
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#EE127B; color:#FFFFFF;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">LIVE STAGE • @DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:132px; left:64px; right:64px;">
            <div class="anton" style="font-size:90px; color:#0E0E0E; line-height:0.93;">{top}</div>
            <div class="anton highlight-lime" style="font-size:88px; margin-top:12px; border:4px solid #0E0E0E;">{hl}</div>
          </div>
          <!-- Tilted Polaroid Stage Print -->
          <div style="position:absolute; top:458px; left:74px; right:74px; background:#FFFFFF; border:5px solid #0E0E0E; padding:20px 20px 66px 20px; box-shadow:16px 16px 0 #0E0E0E; transform:rotate(1.6deg);">
            <img src="{img}" style="width:100%; height:520px; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.20); border:3px solid #0E0E0E;"/>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-top:14px; padding:0 8px;">
              <div class="kalam" style="font-size:32px; color:#0E0E0E;">Pentas Influence Closing • Kuala Lumpur</div>
              <div class="mono" style="font-size:20px; color:#EE127B;">LIVE</div>
            </div>
          </div>
          <!-- Lime tape corner -->
          <div style="position:absolute; top:434px; left:445px; width:190px; height:42px; background:rgba(204,235,0,0.92); border:3px solid #0E0E0E; transform:rotate(-4deg);"></div>
          <div style="position:absolute; bottom:62px; left:64px; right:64px; background:#EE127B; color:#FFFFFF; border:4px solid #0E0E0E; padding:22px 32px; box-shadow:10px 10px 0 #0E0E0E; display:flex; justify-content:space-between; align-items:center;">
            <div class="anton" style="font-size:44px; letter-spacing:0.04em;">{sub}</div>
            <div>{SQUIGGLE_WHITE}</div>
          </div>
        </div>
        """

    if layout == "sd_roundtable_pink_frame":
        # Row 6 (g1-03): Hot Pink Halftone Editorial Poster with Framed Hijabi Corporate Roundtable Photo
        return f"""
        <div class="slide halftone-white" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#EE127B; color:#FFFFFF;">
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#FFFFFF;">COACHING • @DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:130px; left:64px; right:64px;">
            <div class="anton" style="font-size:86px; color:#FFFFFF; line-height:0.93; text-shadow:7px 7px 0 #0E0E0E;">{top}</div>
            <div class="anton highlight-lime" style="font-size:84px; margin-top:12px; border:4px solid #0E0E0E;">{hl}</div>
          </div>
          <!-- Framed Roundtable Photo Window -->
          <div style="position:absolute; top:458px; left:64px; right:64px; height:570px; background:#0E0E0E; border:6px solid #0E0E0E; box-shadow:16px 16px 0 #0E0E0E; transform:rotate(-1.3deg); overflow:hidden;">
            <img src="{img}" style="width:100%; height:100%; object-fit:cover; object-position:{obj_pos}; filter:grayscale(100%) contrast(1.18) brightness(0.96);"/>
            <div style="position:absolute; bottom:18px; left:18px; background:#CCEB00; color:#0E0E0E; border:3px solid #0E0E0E; padding:8px 18px; font-size:21px; font-weight:900;">
              SESI COACHING TEAM USAHAWAN
            </div>
          </div>
          <div style="position:absolute; bottom:198px; right:58px; transform:rotate(12deg);">{STARBURST_LIME}</div>
          <div class="torn-paper" style="position:absolute; bottom:62px; left:64px; right:64px; padding:24px 36px; display:flex; justify-content:space-between; align-items:center;">
            <div class="anton" style="font-size:48px; color:#0E0E0E;">{sub}</div>
            <div class="serif-it" style="font-size:36px; color:#EE127B;">jaga hati</div>
          </div>
        </div>
        """

    # =========================================================================
    # C. 6 UNIQUE TACTILE OBJECT MIXED-MEDIA COVERS (MAX 1 typewriter, MAX 1 billboard)
    # =========================================================================

    if layout == "billboard_blue_sky":
        # Row 1 (w1-18): Blue Sky Pink Billboard (ONLY billboard in the 21-Grid!)
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#4A8CCB;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;"/>
          <div style="position:absolute; left:192px; top:385px; width:690px; height:325px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; transform: perspective(900px) rotateY(8deg) rotateZ(4.2deg) skewY(2.2deg);">
            <div class="anton" style="font-size:80px; color:#FFFFFF; line-height:0.96; text-shadow:0 4px 14px rgba(0,0,0,0.18);">{top}</div>
            <div class="anton" style="font-size:62px; color:#CCEB00; margin-top:12px;">{hl}</div>
          </div>
          <div style="position:absolute; left:305px; top:842px; width:495px; height:145px; display:flex; align-items:center; justify-content:center; text-align:center; padding:0 24px; transform: perspective(900px) rotateY(7deg) rotateZ(3.2deg) skewY(1.8deg);">
            <div style="font-size:27px; font-weight:800; color:#111111; line-height:1.25;">{sub}</div>
          </div>
        </div>
        """

    if layout == "lime_megaphone":
        # Row 6 (g1-02): Acid Lime Megaphone + Paper Airplanes Mixed-Media Collage
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#CCEB00;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;"/>
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:140px; left:64px; right:64px;">
            <div class="anton" style="font-size:104px; color:#0E0E0E; line-height:0.92;">{top}</div>
            <div class="anton highlight-pink" style="font-size:98px; margin-top:14px; border:4px solid #0E0E0E; box-shadow:12px 12px 0 #0E0E0E;">{hl}</div>
          </div>
          <div style="position:absolute; top:458px; right:70px; transform:rotate(-8deg);">{SQUIGGLE_BLACK}</div>
          <div style="position:absolute; bottom:86px; right:64px; max-width:560px; background:#0E0E0E; color:#FFFFFF; border:4px solid #0E0E0E; padding:26px 34px; box-shadow:12px 12px 0 #EE127B; transform:rotate(-1.6deg);">
            <div style="font-size:20px; font-weight:900; color:#CCEB00; letter-spacing:0.1em;">RAHSIA PROMPT BERJIWA</div>
            <div class="serif-it" style="font-size:48px; color:#FFFFFF; margin-top:4px; line-height:1.1;">{sub}</div>
          </div>
        </div>
        """

    if layout == "lime_folders":
        # Row 5 (g1-06): Acid Lime Tabbed Folders Mixed-Media Collage
        parts = [esc(p.strip()) for p in post["sub_tag"].split("•")]
        t1 = parts[0] if len(parts) > 0 else "Tiada skrip"
        t2 = parts[1] if len(parts) > 1 else "takut salah"
        t3 = parts[2] if len(parts) > 2 else "kena bluetick"
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#CCEB00;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;"/>
          <div style="position:absolute; top:78px; left:60px; right:60px; text-align:center;">
            <div class="anton highlight-pink" style="font-size:72px; padding:12px 28px; transform:rotate(-1.2deg);">{top}</div>
            <div class="anton" style="font-size:66px; color:#0E0E0E; margin-top:18px;">{hl}</div>
          </div>
          <div style="position:absolute; top:365px; right:88px; transform:rotate(-8deg);">{SQUIGGLE_BLACK}</div>
          <div class="serif-it" style="position:absolute; top:538px; left:118px; font-size:42px; color:#FFFFFF; text-shadow:0 2px 6px rgba(0,0,0,0.18);">{t1}</div>
          <div class="serif-it" style="position:absolute; top:704px; left:356px; font-size:40px; color:#EE127B;">{t2}</div>
          <div class="serif-it" style="position:absolute; top:882px; left:598px; font-size:38px; color:#111111;">{t3}</div>
          <div style="position:absolute; bottom:110px; left:92px; right:92px; display:flex; align-items:center; justify-content:space-between;">
            <div style="font-size:36px; font-weight:800; color:#111111; line-height:1.25;">Bina bank jawapan.<br/>Team terus yakin.</div>
            <div style="position:relative; padding:22px 44px;">
              <svg width="290" height="110" viewBox="0 0 290 110" style="position:absolute; inset:0;">
                <ellipse cx="145" cy="55" rx="134" ry="44" fill="none" stroke="#0E0E0E" stroke-width="5" transform="rotate(-4 145 55)"/>
              </svg>
              <span class="serif-it" style="font-size:42px; color:#EE127B; position:relative;">jelas arah</span>
            </div>
          </div>
        </div>
        """

    if layout == "pink_typewriter":
        # Row 2 (w1-14): Hot Pink Vintage Typewriter (ONLY typewriter in the 21-Grid!)
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#EE127B;">
          <img src="{img}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover;"/>
          <div style="position:absolute; top:380px; left:58px; transform:rotate(-18deg);">{SQUIGGLE_WHITE}</div>
          <div style="position:absolute; top:340px; right:54px; transform:rotate(14deg);">{SQUIGGLE_WHITE}</div>
          <div style="position:absolute; top:275px; left:285px; width:510px; text-align:center;">
            <div class="anton" style="font-size:86px; color:#0E0E0E; line-height:0.95;">{top}</div>
            <div class="anton" style="font-size:86px; color:#EE127B; line-height:0.98;">{hl}</div>
            <div style="font-size:26px; font-weight:700; color:#222222; line-height:1.4; margin-top:24px; padding:0 14px;">
              {esc(post['fb_points'][0][2])}
            </div>
          </div>
          <div style="position:absolute; bottom:118px; left:50%; transform:translateX(-50%); background:#0E0E0E; padding:16px 44px; box-shadow:0 12px 26px rgba(0,0,0,0.38);">
            <div class="anton" style="font-size:48px; color:#FFFFFF; letter-spacing:0.05em; white-space:nowrap;">{sub}</div>
          </div>
        </div>
        """

    if layout == "notebook_sticky":
        # Row 4 (g1-07): B&W Notebook & Pen + Sticky Note Overlay
        pts = [esc(p[1]) for p in post["fb_points"]]
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#141414;">
          <img src="{img}" class="bw-photo" style="position:absolute; inset:-40px; width:calc(100% + 80px); height:calc(100% + 80px); object-fit:cover; filter:grayscale(100%) contrast(1.18) brightness(0.84);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0.14) 45%, rgba(0,0,0,0.62) 100%);"></div>
          <div style="position:absolute; top:68px; left:68px; right:68px; background:rgba(244,243,238,0.97); padding:40px 44px; transform:rotate(-1.2deg); box-shadow:0 20px 44px rgba(0,0,0,0.45);">
            <div class="anton" style="font-size:66px; color:#0E0E0E; line-height:0.96;">{top} <span style="color:#EE127B;">{hl}</span></div>
            <div class="kalam" style="font-size:38px; color:#1A1A1A; line-height:1.35; margin-top:20px;">
              ✓ {pts[0]}<br/>
              ✓ {pts[1]}<br/>
              ✓ {pts[2]}
            </div>
          </div>
          <div style="position:absolute; bottom:96px; right:76px; width:620px; background:#EE127B; padding:36px 38px; transform:rotate(2.6deg); box-shadow:0 22px 46px rgba(0,0,0,0.45);">
            <div class="anton" style="font-size:58px; color:#FFFFFF; line-height:0.98;">{sub}</div>
          </div>
        </div>
        """

    if layout == "bw_phone_coffee":
        # Row 3 (w1-12): B&W Smartphone & Coffee Desk
        return f"""
        <div class="slide" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background:#0E0E0E;">
          <img src="{img}" class="bw-photo" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; filter:grayscale(100%) contrast(1.22) brightness(0.68);"/>
          <div style="position:absolute; inset:0; background:linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0.14) 48%, rgba(0,0,0,0.88) 100%);"></div>
          <div style="position:absolute; top:78px; left:68px;">
            <span class="highlight-lime" style="font-size:28px; font-weight:900; padding:10px 22px; transform:rotate(-2deg);">{kicker}</span>
          </div>
          <div style="position:absolute; left:68px; right:68px; bottom:94px;">
            <div class="anton" style="font-size:86px; color:#FFFFFF; text-shadow:0 8px 26px rgba(0,0,0,0.55);">{top}</div>
            <div class="anton highlight-pink" style="font-size:84px; margin-top:14px;">{hl}</div>
            <div class="torn-paper" style="margin-top:28px; border-left:14px solid #CCEB00; max-width:860px;">
              <div style="font-size:26px; font-weight:900; color:#0E0E0E;">{sub}</div>
            </div>
          </div>
        </div>
        """

    # =========================================================================
    # D. 7 UNIQUE PHOTO-FREE EDITORIAL GRAPHIC COVERS (1 PER ROW!)
    # =========================================================================

    if layout == "pf_thermal_receipt":
        # Row 6 (g1-01, K): Dark Ink Canvas + Serrated White Thermal Sales Receipt
        return f"""
        <div class="slide dark-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#0E0E0E; color:#FFFFFF;">
          <div style="position:absolute; top:56px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#CCEB00; color:#0E0E0E;">{kicker}</span>
            <span class="handle-tag" style="color:#FFFFFF;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:130px; left:64px; right:64px;">
            <div class="anton" style="font-size:84px; color:#FFFFFF; line-height:0.93;">{top}</div>
            <div class="anton highlight-pink" style="font-size:86px; margin-top:12px;">{hl}</div>
          </div>
          <!-- Serrated Thermal Receipt -->
          <div class="receipt-edge" style="position:absolute; top:445px; left:140px; right:140px; background:#F4F3EE; color:#0E0E0E; padding:44px 48px 46px; transform:rotate(-1.4deg); box-shadow:0 24px 50px rgba(0,0,0,0.65);">
            <div style="text-align:center; border-bottom:3px dashed #0E0E0E; padding-bottom:18px;">
              <div class="anton" style="font-size:44px; letter-spacing:0.06em;">RESIT ADAB CLOSING</div>
              <div class="mono" style="font-size:19px; color:#555; margin-top:4px;">WHATSAPP COUNTER • #001 • 09:00 AM</div>
            </div>
            <div class="mono" style="margin-top:24px; font-size:23px; line-height:1.85; border-bottom:3px dashed #0E0E0E; padding-bottom:20px;">
              <div style="display:flex; justify-content:space-between;"><span>01. BAGI HARGA TERUS</span><span style="color:#EE127B;">✗ BLUETICK</span></div>
              <div style="display:flex; justify-content:space-between;"><span>02. BAGI DISKAUN AWAL</span><span style="color:#EE127B;">✗ RUGI NILAI</span></div>
              <div style="display:flex; justify-content:space-between;"><span>03. TANYA 1 SOALAN DULU</span><span style="background:#CCEB00; padding:0 8px;">✓ PROSPEK BALAS</span></div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-top:24px;">
              <div class="mono" style="font-size:24px;">STATUS JUALAN:</div>
              <div class="anton" style="font-size:52px; color:#EE127B;">NILAI &gt; HARGA</div>
            </div>
            <!-- Faux barcode -->
            <div style="margin-top:24px; height:46px; background:repeating-linear-gradient(90deg, #0E0E0E 0px, #0E0E0E 4px, transparent 4px, transparent 7px, #0E0E0E 7px, #0E0E0E 9px, transparent 9px, transparent 14px, #0E0E0E 14px, #0E0E0E 20px, transparent 20px, transparent 24px);"></div>
          </div>
          <div style="position:absolute; top:480px; right:82px; background:#CCEB00; color:#0E0E0E; border:4px solid #0E0E0E; padding:10px 22px; transform:rotate(8deg); box-shadow:6px 6px 0 #EE127B;">
            <div class="anton" style="font-size:32px;">TAHAN 30 SAAT!</div>
          </div>
          <div style="position:absolute; bottom:56px; left:64px; right:64px; text-align:center;">
            <span class="anton highlight-lime" style="font-size:44px; padding:12px 36px;">{sub}</span>
          </div>
        </div>
        """

    if layout == "pf_wa_chat_paper":
        # Row 5 (g1-04, W): Off-White Paper — WhatsApp Chat-Bubble UI Collage
        return f"""
        <div class="slide paper-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#F4F3EE; color:#0E0E0E;">
          <div style="position:absolute; top:68px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:160px; left:68px; right:68px;">
            <div class="anton" style="font-size:92px; color:#0E0E0E; line-height:0.94;">{top}</div>
            <div class="anton highlight-pink" style="font-size:90px; margin-top:14px;">{hl}</div>
          </div>
          <div style="position:absolute; top:485px; left:68px; right:68px;">
            <div style="max-width:640px; background:#FFFFFF; border:4px solid #0E0E0E; border-radius:26px 26px 26px 6px; padding:26px 32px; box-shadow:10px 10px 0 #0E0E0E; transform:rotate(-1.2deg);">
              <div style="font-size:20px; font-weight:800; color:#666; letter-spacing:0.06em;">PROSPEK • 09:14 AM</div>
              <div style="font-size:32px; font-weight:700; color:#0E0E0E; margin-top:6px;">"Cik, nanti saya bincang dengan suami dulu ya."</div>
            </div>
            <div style="margin-top:34px; margin-left:auto; max-width:340px; position:relative; background:#0E0E0E; color:#FFFFFF; border:4px solid #0E0E0E; border-radius:26px 26px 6px 26px; padding:24px 36px; box-shadow:10px 10px 0 #EE127B; transform:rotate(2deg);">
              <div style="font-size:18px; font-weight:800; color:#EE127B;">✗ ELAK BALAS BEGINI</div>
              <div class="anton" style="font-size:66px; color:#FFFFFF; margin-top:4px; line-height:1;">Ok.</div>
              <div style="text-align:right; font-size:20px; color:#68B8FF; font-weight:800;">09:15 ✓✓</div>
            </div>
            <div style="margin-top:36px; margin-left:auto; max-width:740px; position:relative; background:#CCEB00; color:#0E0E0E; border:4px solid #0E0E0E; border-radius:26px 26px 6px 26px; padding:28px 34px; box-shadow:12px 12px 0 #0E0E0E; transform:rotate(-1deg);">
              <div style="font-size:19px; font-weight:900; letter-spacing:0.08em; color:#0E0E0E;">✓ TUKAR KEPADA NADA MESRA</div>
              <div style="font-size:31px; font-weight:800; line-height:1.3; margin-top:8px;">"Baik cik, noted ya! Kalau ada apa-apa nak tanya nanti, beritahu saja."</div>
              <div style="text-align:right; font-size:20px; color:#0E0E0E; font-weight:900; margin-top:6px;">09:15 ✓✓</div>
            </div>
          </div>
          <div style="position:absolute; bottom:185px; left:72px; transform:rotate(-12deg);">{SQUIGGLE_PINK}</div>
          <div style="position:absolute; bottom:62px; left:68px; right:68px; background:#0E0E0E; color:#FFFFFF; padding:22px 32px; display:flex; justify-content:space-between; align-items:center;">
            <div class="anton" style="font-size:38px; color:#CCEB00; letter-spacing:0.04em;">{sub}</div>
            <div class="serif-it" style="font-size:32px; color:#FFFFFF;">jaga nada</div>
          </div>
        </div>
        """

    if layout == "pf_ripped_quotes_pink":
        # Row 4 (g1-09, P): Hot Pink Canvas with Ripped Newspaper Quote Strips Collage
        return f"""
        <div class="slide halftone-white" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#EE127B; color:#FFFFFF;">
          <div style="position:absolute; top:60px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#FFFFFF;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:146px; right:66px; transform:rotate(12deg);">{STARBURST_LIME}</div>
          <!-- Ripped Paper Quote Strips Stacked like Editorial Zine -->
          <div style="position:absolute; top:195px; left:58px; right:58px; display:flex; flex-direction:column; gap:26px;">
            <div class="torn-paper" style="background:#F4F3EE; padding:28px 36px; transform:rotate(-2deg); border-left:16px solid #0E0E0E;">
              <div class="mono" style="font-size:19px; color:#EE127B;">FAKTA PASARAN #01</div>
              <div class="anton" style="font-size:88px; color:#0E0E0E; line-height:0.94; margin-top:6px;">{top}</div>
            </div>
            <div class="torn-paper" style="background:#CCEB00; padding:28px 36px; transform:rotate(1.6deg); border-right:16px solid #0E0E0E;">
              <div class="mono" style="font-size:19px; color:#0E0E0E;">PRINSIP KONSISTENSI</div>
              <div class="anton" style="font-size:88px; color:#0E0E0E; line-height:0.94; margin-top:6px;">{hl}</div>
            </div>
            <div class="torn-paper" style="background:#0E0E0E; color:#FFFFFF; padding:34px 40px; transform:rotate(-1.2deg); border-left:16px solid #CCEB00;">
              <div class="kalam" style="font-size:40px; color:#F4F3EE; line-height:1.3;">
                "{sub}"
              </div>
            </div>
          </div>
          <div style="position:absolute; bottom:156px; left:64px; right:64px; display:flex; gap:18px;">
            <div style="flex:1; background:#FFFFFF; color:#0E0E0E; border:4px solid #0E0E0E; padding:18px; text-align:center; box-shadow:8px 8px 0 #0E0E0E;">
              <div class="anton" style="font-size:42px;">01. HADIR</div>
            </div>
            <div style="flex:1; background:#CCEB00; color:#0E0E0E; border:4px solid #0E0E0E; padding:18px; text-align:center; box-shadow:8px 8px 0 #0E0E0E;">
              <div class="anton" style="font-size:42px;">02. BANTU</div>
            </div>
            <div style="flex:1; background:#0E0E0E; color:#FFFFFF; border:4px solid #FFFFFF; padding:18px; text-align:center; box-shadow:8px 8px 0 #CCEB00;">
              <div class="anton" style="font-size:42px; color:#CCEB00;">03. DIINGATI</div>
            </div>
          </div>
          <div style="position:absolute; bottom:58px; left:64px; right:64px; display:flex; justify-content:space-between; align-items:center;">
            <div class="serif-it" style="font-size:38px; color:#FFFFFF;">Sir Dharma Syamim</div>
            <div>{SQUIGGLE_WHITE}</div>
          </div>
        </div>
        """

    if layout == "pf_before_after_lime":
        # Row 3 (w1-11, L): Acid Lime — Kopi RM15 vs Produk RM50 Split Versus Cards
        return f"""
        <div class="slide halftone-dots" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#CCEB00; color:#0E0E0E;">
          <div style="position:absolute; top:66px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#FFFFFF;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:160px; left:68px; right:68px;">
            <div class="anton" style="font-size:94px; color:#0E0E0E; line-height:0.93;">{top}</div>
            <div class="anton highlight-pink" style="font-size:92px; margin-top:16px; padding:10px 26px;">{hl}</div>
          </div>
          <div style="position:absolute; top:510px; left:64px; right:64px; display:flex; gap:28px; align-items:stretch;">
            <div style="flex:1; background:#F4F3EE; color:#0E0E0E; border:5px solid #0E0E0E; padding:34px 30px; box-shadow:12px 12px 0 #0E0E0E; transform:rotate(-2deg);">
              <div style="background:#EE127B; color:#FFFFFF; display:inline-block; padding:6px 16px; font-weight:900; font-size:20px;">✓ BERATUR PANJANG</div>
              <div class="anton" style="font-size:74px; margin-top:18px; line-height:0.95;">KOPI<br/>RM15</div>
              <div style="margin-top:26px; font-size:26px; font-weight:800; line-height:1.45;">
                • Nampak suasana kedai<br/>
                • Nampak orang lain beli<br/>
                • Rasa selamat serta-merta
              </div>
            </div>
            <div style="flex:1; background:#0E0E0E; color:#FFFFFF; border:5px solid #0E0E0E; padding:34px 30px; box-shadow:12px 12px 0 #EE127B; transform:rotate(2deg); margin-top:34px;">
              <div style="background:#CCEB00; color:#0E0E0E; display:inline-block; padding:6px 16px; font-weight:900; font-size:20px;">✗ SENYAP BLUETICK</div>
              <div class="anton" style="font-size:74px; color:#CCEB00; margin-top:18px; line-height:0.95;">PRODUK<br/>RM50</div>
              <div style="margin-top:26px; font-size:26px; font-weight:700; line-height:1.45; color:#F4F3EE;">
                • Teks panjang 10 baris<br/>
                • Tiada gambar sebenar<br/>
                • Tiada bukti testimoni
              </div>
            </div>
          </div>
          <div style="position:absolute; bottom:196px; right:74px; transform:rotate(-8deg);">{SQUIGGLE_BLACK}</div>
          <div style="position:absolute; bottom:66px; left:68px; right:68px; text-align:center;">
            <span class="serif-it highlight-black" style="font-size:48px; color:#CCEB00; padding:14px 44px; transform:rotate(-1.2deg);">{sub}</span>
          </div>
        </div>
        """

    if layout == "pf_sticky_wall_paper":
        # Row 2 (w1-15, W): Off-White Paper — 10% Energy Bar + 3 Sticky Notes
        return f"""
        <div class="slide paper-grid" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#F4F3EE; color:#0E0E0E;">
          <div style="position:absolute; top:66px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:152px; left:68px; right:68px;">
            <div class="anton" style="font-size:78px; color:#0E0E0E; line-height:0.94;">{top}</div>
            <div class="anton highlight-pink" style="font-size:88px; margin-top:14px;">{hl}</div>
          </div>
          <div style="position:absolute; top:485px; left:68px; right:68px; background:#FFFFFF; border:5px solid #0E0E0E; padding:32px 36px; box-shadow:12px 12px 0 #0E0E0E;">
            <div style="display:flex; justify-content:space-between; align-items:baseline; margin-bottom:16px;">
              <div style="font-size:24px; font-weight:900; letter-spacing:0.08em;">TENAGA HARI INI</div>
              <div class="anton" style="font-size:52px; color:#EE127B;">10% PUN CUKUP!</div>
            </div>
            <div style="width:100%; height:56px; background:#E2E1DC; border:4px solid #0E0E0E; padding:5px; display:flex; gap:6px;">
              <div style="width:16%; height:100%; background:#EE127B;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
              <div style="width:12%; height:100%; background:#0E0E0E; opacity:0.12;"></div>
            </div>
          </div>
          <div style="position:absolute; top:735px; left:64px; right:64px; display:flex; gap:24px;">
            <div style="flex:1; background:#CCEB00; border:4px solid #0E0E0E; padding:30px 24px; box-shadow:10px 10px 0 #0E0E0E; transform:rotate(-2.5deg);">
              <div class="anton" style="font-size:48px; color:#0E0E0E;">01</div>
              <div class="kalam" style="font-size:36px; line-height:1.25; margin-top:10px;">Sapa 5 pelanggan lama</div>
            </div>
            <div style="flex:1; background:#0E0E0E; color:#FFFFFF; border:4px solid #0E0E0E; padding:30px 24px; box-shadow:10px 10px 0 #EE127B; transform:rotate(1.8deg); margin-top:18px;">
              <div class="anton" style="font-size:48px; color:#CCEB00;">02</div>
              <div class="kalam" style="font-size:36px; line-height:1.25; margin-top:10px;">Follow-up 3 chat semalam</div>
            </div>
            <div style="flex:1; background:#EE127B; color:#FFFFFF; border:4px solid #0E0E0E; padding:30px 24px; box-shadow:10px 10px 0 #0E0E0E; transform:rotate(-1.5deg);">
              <div class="anton" style="font-size:48px; color:#CCEB00;">03</div>
              <div class="kalam" style="font-size:36px; line-height:1.25; margin-top:10px;">Kemas 1 skrip ringkas</div>
            </div>
          </div>
          <div style="position:absolute; bottom:68px; left:68px; right:68px; background:#0E0E0E; color:#FFFFFF; padding:24px 36px; display:flex; justify-content:space-between; align-items:center;">
            <div class="anton" style="font-size:46px; color:#CCEB00;">{sub}</div>
            <div>{SQUIGGLE_LIME}</div>
          </div>
        </div>
        """

    if layout == "pf_choice_matrix_lime":
        # Row 1 (w1-16, L): Acid Lime — 12 vs 2 Choice Matrix
        chaos_tags = "".join(
            f'<div style="background:#FFFFFF; border:2.5px solid #0E0E0E; padding:8px 14px; font-size:20px; font-weight:800; opacity:0.6; text-decoration:line-through; text-decoration-color:#EE127B;">PAKEJ {i}</div>'
            for i in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]
        )
        return f"""
        <div class="slide halftone-dots" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#CCEB00; color:#0E0E0E;">
          <div style="position:absolute; top:66px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center;">
            <span class="kicker-pill" style="background:#EE127B; color:#FFFFFF;">{kicker}</span>
            <span class="handle-tag" style="color:#0E0E0E;">@DHARMASYAMIM</span>
          </div>
          <div style="position:absolute; top:154px; left:68px; right:68px;">
            <div class="anton" style="font-size:88px; color:#0E0E0E; line-height:0.93;">{top}</div>
            <div class="anton highlight-black" style="font-size:90px; color:#CCEB00; margin-top:14px;">{hl}</div>
          </div>
          <div style="position:absolute; top:478px; left:68px; right:68px; background:#F4F3EE; border:4px solid #0E0E0E; padding:26px 28px;">
            <div style="font-size:21px; font-weight:900; color:#EE127B; margin-bottom:14px;">✗ LAMBAK 12 VARIASI = OTAK PROSPEK PENAT</div>
            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px;">
              {chaos_tags}
            </div>
          </div>
          <div style="position:absolute; top:795px; left:68px; right:68px; display:flex; gap:26px;">
            <div style="flex:1; background:#0E0E0E; color:#FFFFFF; border:5px solid #0E0E0E; padding:34px 32px; box-shadow:12px 12px 0 #EE127B; transform:rotate(-1.2deg);">
              <div style="font-size:20px; font-weight:900; color:#CCEB00;">PILIHAN 01</div>
              <div class="anton" style="font-size:66px; margin-top:8px;">PAKEJ MULA</div>
              <div style="font-size:24px; font-weight:600; margin-top:10px; opacity:0.88;">Ringkas untuk baru cuba</div>
            </div>
            <div style="flex:1; background:#EE127B; color:#FFFFFF; border:5px solid #0E0E0E; padding:34px 32px; box-shadow:12px 12px 0 #0E0E0E; transform:rotate(1.4deg);">
              <div style="font-size:20px; font-weight:900; color:#CCEB00;">★ PALING RAMAI PILIH</div>
              <div class="anton" style="font-size:66px; margin-top:8px;">PAKEJ JIMAT</div>
              <div style="font-size:24px; font-weight:700; margin-top:10px;">Nilai paling berbaloi</div>
            </div>
          </div>
          <div class="torn-paper" style="position:absolute; bottom:66px; left:68px; right:68px; padding:26px 34px; display:flex; justify-content:space-between; align-items:center;">
            <div class="anton" style="font-size:48px; color:#0E0E0E;">{sub}</div>
            <div class="serif-it" style="font-size:38px; color:#EE127B;">3x lebih laju</div>
          </div>
        </div>
        """

    # Row 0 (w1-20, P): pf_editorial_chart_pink — 70% Crossed-Out Data Contrast Poster
    return f"""
    <div class="slide halftone-white" style="left:{x_offset}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#EE127B; color:#FFFFFF;">
      <div style="position:absolute; top:66px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center;">
        <span class="kicker-pill" style="background:#0E0E0E; color:#CCEB00;">{kicker}</span>
        <span class="handle-tag" style="color:#FFFFFF;">@DHARMASYAMIM</span>
      </div>
      <div style="position:absolute; top:160px; left:68px; right:68px;">
        <div class="anton" style="font-size:94px; color:#FFFFFF; line-height:0.93; text-shadow:6px 6px 0 #0E0E0E;">{top}</div>
        <div class="anton highlight-lime" style="font-size:94px; margin-top:14px; border:4px solid #0E0E0E;">{hl}</div>
      </div>
      <div style="position:absolute; top:505px; left:68px; right:68px; display:flex; gap:28px; align-items:center;">
        <div style="flex:1; background:#F4F3EE; color:#0E0E0E; border:5px solid #0E0E0E; padding:36px 30px; box-shadow:12px 12px 0 #0E0E0E; text-align:center; transform:rotate(-2deg);">
          <div style="font-size:21px; font-weight:900; letter-spacing:0.08em;">FAKTA &amp; ANGKA</div>
          <div class="anton" style="font-size:138px; color:#0E0E0E; line-height:0.95; margin-top:10px; text-decoration:line-through; text-decoration-color:#EE127B; text-decoration-thickness:12px;">70%</div>
          <div style="font-size:26px; font-weight:800; color:#EE127B; margin-top:8px;">CEPAT DILUPA</div>
        </div>
        <div style="flex:1.15; background:#0E0E0E; color:#FFFFFF; border:5px solid #FFFFFF; padding:42px 34px; box-shadow:14px 14px 0 #CCEB00; transform:rotate(1.8deg);">
          <div style="background:#CCEB00; color:#0E0E0E; display:inline-block; padding:6px 14px; font-size:20px; font-weight:900;">KUASA CERITA</div>
          <div class="anton" style="font-size:64px; color:#FFFFFF; line-height:0.98; margin-top:16px;">SITUASI →<br/>PELAJARAN →<br/><span style="color:#CCEB00;">1 TIP PRAKTIKAL</span></div>
        </div>
      </div>
      <div style="position:absolute; bottom:230px; left:72px;">{SQUIGGLE_WHITE}</div>
      <div class="torn-paper" style="position:absolute; bottom:74px; left:68px; right:68px; padding:28px 36px; display:flex; justify-content:space-between; align-items:center;">
        <div style="font-size:30px; font-weight:900; color:#0E0E0E;">Fakta buat faham.<br/>Cerita buat percaya.</div>
        <div class="serif-it" style="font-size:40px; color:#EE127B;">{sub}</div>
      </div>
    </div>
    """


def build_ig_carousel_html(post: dict, cfg: dict, assets: dict[str, str]) -> tuple[str, int]:
    slides = post["slides"]
    n = len(slides)
    total_w = n * 1080
    slides_html = build_cover_html(post, cfg, assets, x_offset=0)

    for idx, sl in enumerate(slides[1:], start=1):
        x = idx * 1080
        is_alt = idx % 2 == 1
        bg = "#F4F3EE" if is_alt else "#0E0E0E"
        fg = "#0E0E0E" if is_alt else "#FFFFFF"
        card_bg = "#FFFFFF" if is_alt else "#181818"
        accent = "#EE127B" if is_alt else "#CCEB00"
        accent_fg = "#FFFFFF" if is_alt else "#0E0E0E"
        grid_cls = "paper-grid" if is_alt else "dark-grid"

        if sl["type"] == "point":
            slides_html += f"""
            <div class="slide {grid_cls}" style="left:{x}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:{bg}; color:{fg};">
              <div style="padding:72px 68px; height:100%; display:flex; flex-direction:column; justify-content:space-between; position:relative; z-index:2;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <span class="kicker-pill" style="background:{accent}; color:{accent_fg};">{esc(sl['badge'])}</span>
                  <span class="anton" style="font-size:52px; color:{accent};">{esc(sl['num'])} / 0{n-1}</span>
                </div>
                <div style="background:{card_bg}; border:4px solid {fg}; padding:54px 48px; box-shadow:14px 14px 0 {accent};">
                  <div class="anton" style="font-size:80px; color:{fg}; line-height:0.98;">{esc(sl['title'])}</div>
                  <div style="font-size:35px; font-weight:600; line-height:1.45; margin-top:32px; opacity:0.94;">{esc(sl['body'])}</div>
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <div class="kalam" style="font-size:38px; color:{accent}; transform:rotate(-1.5deg);">{esc(sl['note'])}</div>
                  <div style="font-size:24px; font-weight:800; opacity:0.75;">SWIPE →</div>
                </div>
              </div>
            </div>
            """
        else:
            # MANDATORY SLIDE 5 CTA: Komuniti WhatsApp Sir Dharma
            slides_html += f"""
            <div class="slide dark-grid" style="left:{x}px; width:1080px; height:1350px; position:absolute; top:0; overflow:hidden; background-color:#0E0E0E; color:#FFFFFF;">
              <div style="padding:70px 68px; height:100%; display:flex; flex-direction:column; justify-content:space-between; position:relative; z-index:2;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <span class="kicker-pill" style="background:#CCEB00; color:#0E0E0E;">{esc(post['kicker'])}</span>
                  <span class="handle-tag" style="color:#FFFFFF;">@DHARMASYAMIM</span>
                </div>

                <div>
                  <div class="anton" style="font-size:66px; color:#FFFFFF; line-height:1.0;">{esc(sl['title'])}</div>
                  <div style="margin-top:20px; height:6px; width:160px; background:#EE127B;"></div>
                </div>

                <div style="background:#F4F3EE; color:#0E0E0E; border:5px solid #CCEB00; padding:42px 42px; box-shadow:16px 16px 0 #EE127B; transform:rotate(-0.8deg);">
                  <div style="display:flex; align-items:center; gap:18px; margin-bottom:20px;">
                    {WA_ICON_SVG}
                    <div>
                      <div style="font-size:19px; font-weight:900; letter-spacing:0.12em; color:#EE127B;">JEMPUTAN KHAS USAHAWAN</div>
                      <div class="anton" style="font-size:48px; color:#0E0E0E; line-height:1.0;">KOMUNITI WHATSAPP SIR DHARMA</div>
                    </div>
                  </div>
                  <div style="font-size:31px; font-weight:700; line-height:1.4; color:#1A1A1A;">
                    Sertai Komuniti WhatsApp Sir Dharma — tempat berkongsi skrip &amp; Adab Closing setiap minggu secara percuma.
                  </div>
                  <div style="margin-top:28px; background:#0E0E0E; color:#CCEB00; padding:20px 28px; display:flex; justify-content:space-between; align-items:center;">
                    <div class="anton" style="font-size:38px; letter-spacing:0.04em;">KLIK LINK DI BIO ATAU DM 'KOMUNITI'</div>
                    <div class="anton" style="font-size:42px; color:#EE127B;">→</div>
                  </div>
                </div>

                <div style="display:flex; justify-content:space-between; align-items:center; border-top:2px solid rgba(255,255,255,0.22); padding-top:24px;">
                  <div style="font-size:26px; font-weight:900; color:#CCEB00;">✓ SAVE • SHARE • FOLLOW</div>
                  <div style="font-size:24px; font-weight:800; color:#FFFFFF;">SIR DHARMA SYAMIM</div>
                </div>
              </div>
            </div>
            """

    # Seamless ribbon connects ONLY Slides 2-5 (x=1080..total_w); Slide 1 (0..1080) stays 100% pristine
    svg_points = " ".join(
        f"Q {k*1080 - 540} {1075 if k%2 else 1155}, {k*1080} 1115" for k in range(2, n + 1)
    )
    svg_ribbon = f"""
    <svg width="{total_w}" height="1350" viewBox="0 0 {total_w} 1350"
         style="position:absolute; top:0; left:0; pointer-events:none; z-index:1; clip-path:inset(0 0 0 1080px);">
      <path d="M 1080 1115 {svg_points}" fill="none" stroke="#EE127B" stroke-width="12" stroke-linecap="round" opacity="0.62"/>
      <path d="M 1080 1131 {svg_points}" fill="none" stroke="#CCEB00" stroke-width="6" stroke-linecap="round" stroke-dasharray="18 14" opacity="0.78"/>
    </svg>
    """
    full_html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}</style></head>
    <body style="width:{total_w}px; height:1350px; position:relative; overflow:hidden;">
      {slides_html}
      {svg_ribbon}
    </body></html>"""

    visible_html = re.sub(r"data:image/[^;]+;base64,[A-Za-z0-9+/=]+", "", full_html)
    assert "korang" not in visible_html.lower(), f"Forbidden word 'korang' found in {post['id']}"
    return full_html, n


def validate_assignments(posts: list[dict]) -> None:
    assert len(posts) == 21, f"Expected 21 posts, got {len(posts)}"
    used_photos = []
    used_layouts = []
    type_counts = {"S": 0, "R": 0, "T": 0, "G": 0}
    color_counts = {"K": 0, "W": 0, "P": 0, "L": 0, "S": 0}
    studio_rows = []

    for p in posts:
        pid = p["id"]
        assert pid in COVER_ASSIGNMENTS, f"Missing cover assignment for {pid}"
        cfg = COVER_ASSIGNMENTS[pid]
        type_counts[cfg["tile_type"]] += 1
        color_counts[cfg["bg_family"]] += 1
        used_layouts.append(cfg["layout"])
        if cfg["asset"] is not None:
            used_photos.append(cfg["asset"])

    # Strict V4 Composition Budget Assertions
    assert type_counts == {"S": 2, "R": 6, "T": 6, "G": 7}, f"V4 composition mismatch: {type_counts}"
    assert len(used_photos) == len(set(used_photos)) == 14, f"Duplicate photo asset detected: {used_photos}"
    assert len(used_layouts) == len(set(used_layouts)) == 21, f"Duplicate cover layout detected: {used_layouts}"
    assert color_counts["L"] <= 4, f"Acid Lime overload! Got {color_counts['L']} (max 4)."

    # Verify 3x7 row balance (3 distinct categories per row, 1 G per row) & zero color collisions
    grid_posts = list(reversed(posts))
    for r in range(7):
        row_posts = grid_posts[r * 3 : (r + 1) * 3]
        row_types = [COVER_ASSIGNMENTS[p["id"]]["tile_type"] for p in row_posts]
        assert len(set(row_types)) == 3, f"Row {r} must have 3 distinct categories; got {row_types}"
        assert row_types.count("G") == 1, f"Row {r} must have exactly 1 photo-free graphic (G); got {row_types}"
        if "S" in row_types:
            studio_rows.append(r)

    assert len(studio_rows) == 2 and abs(studio_rows[0] - studio_rows[1]) >= 3, (
        f"Studio portraits must be far apart! Found in rows: {studio_rows}"
    )

    for i, p in enumerate(grid_posts):
        r, c = divmod(i, 3)
        fam = COVER_ASSIGNMENTS[p["id"]]["bg_family"]
        if c > 0:
            left_fam = COVER_ASSIGNMENTS[grid_posts[i - 1]["id"]]["bg_family"]
            assert fam != left_fam, f"Horizontal color collision at ({r},{c}): {p['id']} ({fam})"
        if r > 0:
            up_fam = COVER_ASSIGNMENTS[grid_posts[i - 3]["id"]]["bg_family"]
            assert fam != up_fam, f"Vertical color collision at ({r},{c}): {p['id']} ({fam})"


def main() -> None:
    posts = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    validate_assignments(posts)
    assets = load_assets()

    covers_in_publish_order = []
    sample_slide5_src = None

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for idx, post in enumerate(posts, 1):
            pid = post["id"]
            cfg = COVER_ASSIGNMENTS[pid]
            pdir = OUT_DIR / pid
            pdir.mkdir(parents=True, exist_ok=True)

            ig_html, n_slides = build_ig_carousel_html(post, cfg, assets)
            assert n_slides == 5, f"Expected 5 slides for {pid}, got {n_slides}"

            page = browser.new_page(viewport={"width": n_slides * 1080, "height": 1350})
            page.set_content(ig_html, wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            strip_path = pdir / "_ig_strip.png"
            page.screenshot(path=str(strip_path))
            page.close()

            strip_img = Image.open(strip_path)
            for s_idx in range(n_slides):
                crop = strip_img.crop((s_idx * 1080, 0, (s_idx + 1) * 1080, 1350))
                out_slide = pdir / f"ig_slide_{s_idx+1:02d}.png"
                crop.save(out_slide, format="PNG")
                if s_idx == 0:
                    covers_in_publish_order.append(out_slide)
                if s_idx == 4 and pid == "w1-21-day7-pm2":
                    sample_slide5_src = out_slide
            strip_path.unlink(missing_ok=True)

            asset_label = PHOTO_FILES[cfg["asset"]].name if cfg["asset"] else f"PHOTO-FREE:{cfg['layout']}"
            print(f"[OK {idx:02d}/21] {pid} | {cfg['tile_type']} | {cfg['bg_family']} | {asset_label}")
        browser.close()

    # Assemble 3x7 IG Grid Preview (newest top-left -> oldest bottom-right)
    ig_order = list(reversed(covers_in_publish_order))
    cell_w, cell_h, gap = 360, 450, 8
    grid_img = Image.new("RGB", (cell_w * 3 + gap * 4, cell_h * 7 + gap * 8), (245, 245, 245))
    for i, slide_path in enumerate(ig_order):
        r, c = divmod(i, 3)
        tile = Image.open(slide_path).resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        grid_img.paste(tile, (gap + c * (cell_w + gap), gap + r * (cell_h + gap)))

    v5_path = ARTIFACT_DIR / "week1_ig_21grid_v5.png"
    grid_img.save(v5_path, format="PNG")
    preview_path = ARTIFACT_DIR / "week1_ig_21grid_preview.png"
    grid_img.save(preview_path, format="PNG")

    sample_cta_path = ARTIFACT_DIR / "sample_ig_cta_slide5.png"
    if sample_slide5_src and sample_slide5_src.exists():
        sample_cta_path.write_bytes(sample_slide5_src.read_bytes())

    print("\nDONE! 21 V5 carousels (105 PNGs) rendered.")
    print(f"V5 Grid Preview: {v5_path}")
    print(f"Sample Slide 5 CTA: {sample_cta_path}")


if __name__ == "__main__":
    main()
