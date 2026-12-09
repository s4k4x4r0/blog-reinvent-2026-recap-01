#!/usr/bin/env -S uv --quiet run --script
# /// script
# requires-python = "==3.13.*"
# dependencies = []
# ///
"""
make_eyecatch.py - ブログアイキャッチ画像（1200x630）動的生成スクリプト

HTML/CSS + Chromium/Chrome ヘッドレス描画により、記事ごとに異なるデザインの
アイキャッチ画像を生成する。外部 PyPI パッケージは不要（Python 3.13 標準ライブラリのみ）。

使い方:
  uv run .agents/skills/eyecatch/scripts/make_eyecatch.py \
    "タイトルテキスト" \
    blog/<article-id>/images/eyecatch.png \
    [--category "AWS / Serverless"] \
    [--icon aws:AWSLambda] [--icon aws:AWSStepFunctions] \
    [--layout auto] [--palette auto] [--pattern auto]

オプション一覧:
  uv run .agents/skills/eyecatch/scripts/make_eyecatch.py --list-options
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

# --- Constants ---
WIDTH = 1200
HEIGHT = 630

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
LOGO_DARK_PATH = ASSETS_DIR / "logo-dark.png"
LOGO_WHITE_PATH = ASSETS_DIR / "logo-white.png"

DEFAULT_FONT_URL = (
    "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Japanese/NotoSansCJKjp-Bold.otf"
)
DEFAULT_FONT_CACHE_DIR = Path.home() / ".cache" / "eyecatch-fonts"
DEFAULT_ICON_CACHE_DIR = Path.home() / ".cache" / "eyecatch-icons"

AWS_ICONS_VERSION = "3.3.0"
SIMPLE_ICONS_VERSION = "16.38.1"

# --- Icon Aliases & Brand Colors ---
AWS_ICON_ALIASES: dict[str, str] = {
    "lambda": "AWSLambda",
    "sfn": "AWSStepFunctions",
    "stepfunctions": "AWSStepFunctions",
    "step-functions": "AWSStepFunctions",
    "bedrock": "AmazonBedrock",
    "bedrock-agentcore": "AmazonBedrockAgentCore",
    "agentcore": "AmazonBedrockAgentCore",
    "ecs": "AmazonElasticContainerService",
    "eks": "AmazonElasticKubernetesService",
    "ecr": "AmazonElasticContainerRegistry",
    "ec2": "AmazonEC2",
    "fargate": "AWSFargate",
    "s3": "AmazonSimpleStorageService",
    "rds": "AmazonRDS",
    "aurora": "AmazonAurora",
    "dynamodb": "AmazonDynamoDB",
    "apigateway": "AmazonAPIGateway",
    "api-gateway": "AmazonAPIGateway",
    "cloudfront": "AmazonCloudFront",
    "cloudwatch": "AmazonCloudWatch",
    "iam": "AWSIdentityandAccessManagement",
    "vpc": "AmazonVirtualPrivateCloud",
    "sqs": "AmazonSimpleQueueService",
    "sns": "AmazonSimpleNotificationService",
    "eventbridge": "AmazonEventBridge",
    "cdk": "AWSCloudDevelopmentKit",
    "cloudformation": "AWSCloudFormation",
    "cognito": "AmazonCognito",
    "route53": "AmazonRoute53",
    "waf": "AWSWAF",
    "kms": "AWSKeyManagementService",
    "secretsmanager": "AWSSecretsManager",
    "codepipeline": "AWSCodePipeline",
    "codebuild": "AWSCodeBuild",
    "sagemaker": "AmazonSageMaker",
    "athena": "AmazonAthena",
    "glue": "AWSGlue",
    "kinesis": "AmazonKinesis",
    "opensearch": "AmazonOpenSearchService",
    "redshift": "AmazonRedshift",
    "elb": "ElasticLoadBalancing",
    "alb": "ElasticLoadBalancing",
    "ssm": "AWSSystemsManager",
    "systemsmanager": "AWSSystemsManager",
    "organizations": "AWSOrganizations",
    "controltower": "AWSControlTower",
    "securityhub": "AWSSecurityHub",
    "guardduty": "AmazonGuardDuty",
    "config": "AWSConfig",
    "cloudtrail": "AWSCloudTrail",
    "amplify": "AWSAmplify",
    "appsync": "AWSAppSync",
    "q": "AmazonQ",
}

SIMPLE_ICON_COLORS: dict[str, str] = {
    "terraform": "#7B42BC",
    "githubactions": "#2088FF",
    "github": "#181717",
    "gitlab": "#FC6D26",
    "docker": "#2496ED",
    "kubernetes": "#326CE5",
    "helm": "#0F1689",
    "ansible": "#EE0000",
    "python": "#3776AB",
    "typescript": "#3178C6",
    "javascript": "#D9A404",
    "react": "#087EA4",
    "nextdotjs": "#111827",
    "nodedotjs": "#339933",
    "go": "#00ADD8",
    "rust": "#B7410E",
    "claude": "#D97757",
    "anthropic": "#191919",
    "openai": "#10A37F",
    "googlegemini": "#4285F4",
    "postgresql": "#4169E1",
    "mysql": "#4479A1",
    "redis": "#DC382D",
    "mongodb": "#47A248",
    "git": "#F05032",
    "linux": "#334155",
    "datadog": "#632CA6",
    "prometheus": "#E6522C",
    "grafana": "#F46800",
    "nginx": "#009639",
    "cloudflare": "#F38020",
    "vercel": "#111827",
    "supabase": "#3ECF8E",
    "fastapi": "#009688",
    "tailwindcss": "#06B6D4",
    "pnpm": "#F69220",
    "uv": "#DE5FE9",
    "cursor": "#111827",
    "wordpress": "#21759B",
}

# --- Palettes ---
@dataclass(frozen=True)
class Palette:
    name: str
    mode: str  # "light" | "dark"
    bg: str
    bg_alt: str
    ink: str
    muted: str
    accent: str
    accent2: str
    badge_bg: str
    badge_ink: str
    badge_border: str


PALETTES: dict[str, Palette] = {
    # Light palettes
    "amber-light": Palette(
        name="amber-light",
        mode="light",
        bg="#FFFBF5",
        bg_alt="#FFF3E0",
        ink="#0F172A",
        muted="#9A3412",
        accent="#ED7100",
        accent2="#E7157B",
        badge_bg="#FFF7ED",
        badge_ink="#C2410C",
        badge_border="#FDBA74",
    ),
    "sky-blue": Palette(
        name="sky-blue",
        mode="light",
        bg="#EFF6FF",
        bg_alt="#DBEAFE",
        ink="#0F172A",
        muted="#1E40AF",
        accent="#2563EB",
        accent2="#0EA5E9",
        badge_bg="#DBEAFE",
        badge_ink="#1D4ED8",
        badge_border="#93C5FD",
    ),
    "warm-terracotta": Palette(
        name="warm-terracotta",
        mode="light",
        bg="#FFF1E6",
        bg_alt="#FDE2CF",
        ink="#1C1917",
        muted="#9A3412",
        accent="#D97757",
        accent2="#EA580C",
        badge_bg="#D97757",
        badge_ink="#FFFFFF",
        badge_border="#D97757",
    ),
    "mint-clean": Palette(
        name="mint-clean",
        mode="light",
        bg="#F0FDFA",
        bg_alt="#CCFBF1",
        ink="#0F172A",
        muted="#0F766E",
        accent="#0D9488",
        accent2="#0284C7",
        badge_bg="#CCFBF1",
        badge_ink="#0F766E",
        badge_border="#5EEAD4",
    ),
    "violet-vivid": Palette(
        name="violet-vivid",
        mode="light",
        bg="#F5F3FF",
        bg_alt="#EDE9FE",
        ink="#0F172A",
        muted="#5B21B6",
        accent="#6D28D9",
        accent2="#2563EB",
        badge_bg="#6D28D9",
        badge_ink="#FFFFFF",
        badge_border="#6D28D9",
    ),
    "slate-paper": Palette(
        name="slate-paper",
        mode="light",
        bg="#F8FAFC",
        bg_alt="#E2E8F0",
        ink="#0F172A",
        muted="#475569",
        accent="#334155",
        accent2="#0EA5E9",
        badge_bg="#E2E8F0",
        badge_ink="#1E293B",
        badge_border="#CBD5E1",
    ),
    # Dark palettes
    "emerald-dark": Palette(
        name="emerald-dark",
        mode="dark",
        bg="#071A19",
        bg_alt="#0B2E2B",
        ink="#FFFFFF",
        muted="#5EEAD4",
        accent="#01A88D",
        accent2="#38BDF8",
        badge_bg="rgba(1,168,141,0.22)",
        badge_ink="#5EEAD4",
        badge_border="rgba(45,212,191,0.5)",
    ),
    "deep-teal": Palette(
        name="deep-teal",
        mode="dark",
        bg="#0F172A",
        bg_alt="#115E59",
        ink="#FFFFFF",
        muted="#99F6E4",
        accent="#14B8A6",
        accent2="#38BDF8",
        badge_bg="#14B8A6",
        badge_ink="#042F2E",
        badge_border="#14B8A6",
    ),
    "slate-night": Palette(
        name="slate-night",
        mode="dark",
        bg="#0F172A",
        bg_alt="#1E293B",
        ink="#F8FAFC",
        muted="#94A3B8",
        accent="#38BDF8",
        accent2="#ED7100",
        badge_bg="rgba(56,189,248,0.18)",
        badge_ink="#7DD3FC",
        badge_border="rgba(56,189,248,0.45)",
    ),
    "indigo-dark": Palette(
        name="indigo-dark",
        mode="dark",
        bg="#11102A",
        bg_alt="#231942",
        ink="#FFFFFF",
        muted="#C4B5FD",
        accent="#8B5CF6",
        accent2="#EC4899",
        badge_bg="rgba(139,92,246,0.24)",
        badge_ink="#DDD6FE",
        badge_border="rgba(167,139,250,0.5)",
    ),
}

LIGHT_PALETTES = [k for k, v in PALETTES.items() if v.mode == "light"]
DARK_PALETTES = [k for k, v in PALETTES.items() if v.mode == "dark"]

LAYOUTS: dict[str, dict[str, object]] = {
    "compare-duel": {
        "mode": "light",
        "default_pattern": "dots",
        "text_width_px": 1060,
        "base_size": 56,
        "desc": "中央2アイコン対比（VS/+）＋太タイポ＋2色ボトムバー",
    },
    "dark-glow": {
        "mode": "dark",
        "default_pattern": "aurora",
        "text_width_px": 810,
        "base_size": 52,
        "desc": "ディープダーク＋テーマ色オーロラ発光＋右発光アイコン枠",
    },
    "vivid-frame": {
        "mode": "light",
        "default_pattern": "none",
        "text_width_px": 790,
        "base_size": 50,
        "desc": "鮮やかグラデ額縁＋白キャンバス＋右アイコンカード",
    },
    "light-accent-card": {
        "mode": "light",
        "default_pattern": "grid",
        "text_width_px": 790,
        "base_size": 52,
        "desc": "淡色グリッド背景＋左縦アクセントバー＋右立体アイコンカード",
    },
    "warm-editorial": {
        "mode": "light",
        "default_pattern": "rings",
        "text_width_px": 800,
        "base_size": 52,
        "desc": "暖色ソフトグラデ＋左アイコンカード＋右タイトル",
    },
    "editorial-abstract": {
        "mode": "dark",
        "default_pattern": "rings",
        "text_width_px": 800,
        "base_size": 52,
        "desc": "ディープダーク＋幾何学リング＋抽象/技術アイコンカード",
    },
    "dual-pane": {
        "mode": "light",
        "default_pattern": "rings",
        "text_width_px": 700,
        "base_size": 50,
        "desc": "左35%カラーペイン（ロゴ＆アイコン）＋右65%白キャンバス",
    },
    "dark-terminal": {
        "mode": "dark",
        "default_pattern": "aurora",
        "text_width_px": 790,
        "base_size": 50,
        "desc": "ダークスレート＋ターミナル風ウィンドウカード＋左アイコン",
    },
}

PATTERNS = ("dots", "grid", "aurora", "rings", "diagonal", "none")

ABSTRACT_ICONS: dict[str, str] = {
    "checklist": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <rect x="10" y="10" width="44" height="44" rx="10" stroke="#FFFFFF" stroke-width="3.5" opacity="0.38"/>
      <path d="M20 24L25 29L34 19" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="39" y1="24" x2="46" y2="24" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round"/>
      <path d="M20 39L25 44L34 34" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="39" y1="39" x2="46" y2="39" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round"/>
    </svg>""",
    "architecture": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <rect x="22" y="10" width="20" height="14" rx="4" stroke="#FFFFFF" stroke-width="3.4"/>
      <rect x="8" y="40" width="18" height="14" rx="4" stroke="#FFFFFF" stroke-width="3.4"/>
      <rect x="38" y="40" width="18" height="14" rx="4" stroke="#FFFFFF" stroke-width="3.4"/>
      <path d="M32 24V32M32 32H17V40M32 32H47V40" stroke="#FFFFFF" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "code": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <path d="M22 20L10 32L22 44" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M42 20L54 32L42 44" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="36" y1="16" x2="28" y2="48" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round" opacity="0.85"/>
    </svg>""",
    "spark": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <path d="M32 8L37.5 26.5L56 32L37.5 37.5L32 56L26.5 37.5L8 32L26.5 26.5L32 8Z" stroke="#FFFFFF" stroke-width="3.6" stroke-linejoin="round"/>
      <circle cx="49" cy="15" r="3.5" fill="#FFFFFF" opacity="0.8"/>
    </svg>""",
    "shield": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <path d="M32 9L50 16V31C50 43 42.2 51.5 32 55C21.8 51.5 14 43 14 31V16L32 9Z" stroke="#FFFFFF" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M24 32L29.5 37.5L41 26" stroke="#FFFFFF" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "cloud": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
      <path d="M20 46H45C50.5 46 55 41.8 55 36.5C55 31.6 51.2 27.6 46.3 27.1C44.8 19.6 38.2 14 30.3 14C21.8 14 14.9 20.5 14.3 28.8C10.7 30.2 8 33.7 8 37.8C8 42.3 11.7 46 16.3 46H20Z" stroke="#FFFFFF" stroke-width="3.6" stroke-linejoin="round"/>
    </svg>""",
}


# --- Caching & Download Helpers ---
def fetch_cached(url: str, dest: Path, timeout: int = 30) -> Path | None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    try:
        req = Request(url, headers={"User-Agent": "cb-eyecatch-generator/2.0"})
        with urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as f:
            f.write(resp.read())
        tmp.rename(dest)
        return dest
    except (URLError, OSError) as e:
        tmp.unlink(missing_ok=True)
        print(f"[warn] 取得失敗 ({url}): {e}", file=sys.stderr)
        return None


def get_font(url: str, cache_dir: Path) -> Path | None:
    ext = Path(url.split("?")[0]).suffix or ".otf"
    basename = Path(url.split("?")[0]).stem
    cache_key = hashlib.md5(url.encode()).hexdigest()[:8]
    cached = cache_dir / f"{basename}_{cache_key}{ext}"
    p = fetch_cached(url, cached, timeout=60)
    if p is not None:
        return p
    fallbacks = sorted(list(cache_dir.glob("*.otf")) + list(cache_dir.glob("*.ttf")))
    if fallbacks:
        print(f"[warn] キャッシュ済みフォントにフォールバック: {fallbacks[0].name}", file=sys.stderr)
        return fallbacks[0]
    print("[warn] フォント取得失敗。システムフォントを使用します。", file=sys.stderr)
    return None


def _load_aws_icon_index(cache_dir: Path) -> list[str]:
    idx_path = cache_dir / f"aws-index-{AWS_ICONS_VERSION}.json"
    if not idx_path.exists():
        url = f"https://data.jsdelivr.com/v1/packages/npm/aws-icons@{AWS_ICONS_VERSION}?structure=flat"
        fetched = fetch_cached(url, idx_path, timeout=20)
        if not fetched:
            return []
    try:
        data = json.loads(idx_path.read_text(encoding="utf-8"))
        return [
            Path(f["name"]).stem
            for f in data.get("files", [])
            if f.get("name", "").startswith("/icons/architecture-service/")
            and f.get("name", "").endswith(".svg")
        ]
    except (ValueError, OSError):
        return []


def _normalize_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def resolve_aws_icon_name(raw_name: str, cache_dir: Path) -> str:
    alias = AWS_ICON_ALIASES.get(raw_name.strip().lower())
    if alias:
        return alias
    alias_norm = AWS_ICON_ALIASES.get(_normalize_key(raw_name))
    if alias_norm:
        return alias_norm

    # Try exact name first if it already looks like AWS*/Amazon*
    if raw_name.startswith(("AWS", "Amazon", "Elastic")):
        return raw_name

    # Fallback: search jsDelivr flat index
    index = _load_aws_icon_index(cache_dir)
    target = _normalize_key(raw_name)
    for stem in index:
        if _normalize_key(stem) == target:
            return stem
    for stem in index:
        if target in _normalize_key(stem):
            return stem
    return raw_name


@dataclass
class ResolvedIcon:
    spec: str
    kind: str  # "aws" | "simple" | "abstract"
    label: str
    svg: str
    color: str | None = None


def _extract_svg_hex_color(svg: str) -> str | None:
    # AWS service icons place their official category color on the first background path/rect/stop
    for m in re.finditer(r'(?:fill|stop-color)="(#[0-9a-fA-F]{6})"', svg):
        c = m.group(1).upper()
        if c not in ("#FFFFFF", "#000000"):
            return c
    return None


def _sanitize_svg(svg: str) -> str:
    return re.sub(r"<script\b[^>]*>.*?</script>", "", svg, flags=re.IGNORECASE | re.DOTALL)


def resolve_icon(spec: str, cache_dir: Path, fallback_kind: str = "cloud") -> ResolvedIcon:
    """Resolve `aws:<name>`, `simple:<slug>[:#hex]`, or `abstract:<kind>`."""
    raw = spec.strip()
    parts = raw.split(":")
    prefix = parts[0].lower()

    if prefix == "aws" and len(parts) >= 2:
        name = resolve_aws_icon_name(parts[1], cache_dir)
        url = f"https://cdn.jsdelivr.net/npm/aws-icons@{AWS_ICONS_VERSION}/icons/architecture-service/{name}.svg"
        dest = cache_dir / "aws" / f"{name}.svg"
        p = fetch_cached(url, dest)
        if p:
            svg = _sanitize_svg(p.read_text(encoding="utf-8"))
            return ResolvedIcon(raw, "aws", name, svg, _extract_svg_hex_color(svg))
        # Try index resolution if direct name missed
        resolved = resolve_aws_icon_name(parts[1].lower(), cache_dir)
        if resolved != name:
            url2 = f"https://cdn.jsdelivr.net/npm/aws-icons@{AWS_ICONS_VERSION}/icons/architecture-service/{resolved}.svg"
            dest2 = cache_dir / "aws" / f"{resolved}.svg"
            p2 = fetch_cached(url2, dest2)
            if p2:
                svg = _sanitize_svg(p2.read_text(encoding="utf-8"))
                return ResolvedIcon(raw, "aws", resolved, svg, _extract_svg_hex_color(svg))

    elif prefix == "simple" and len(parts) >= 2:
        slug = parts[1].strip().lower()
        explicit_color = parts[2].strip() if len(parts) >= 3 and parts[2].startswith("#") else None
        url = f"https://cdn.jsdelivr.net/npm/simple-icons@{SIMPLE_ICONS_VERSION}/icons/{slug}.svg"
        dest = cache_dir / "simple" / f"{slug}.svg"
        p = fetch_cached(url, dest)
        if p:
            svg = _sanitize_svg(p.read_text(encoding="utf-8"))
            color = explicit_color or SIMPLE_ICON_COLORS.get(slug)
            return ResolvedIcon(raw, "simple", slug, svg, color)

    elif prefix == "abstract" and len(parts) >= 2:
        kind = parts[1].strip().lower()
        svg = ABSTRACT_ICONS.get(kind, ABSTRACT_ICONS[fallback_kind])
        return ResolvedIcon(raw, "abstract", kind, svg, None)

    print(f"[warn] アイコン解決失敗 ({raw}) -> abstract:{fallback_kind} にフォールバック", file=sys.stderr)
    return ResolvedIcon(
        f"abstract:{fallback_kind}",
        "abstract",
        fallback_kind,
        ABSTRACT_ICONS[fallback_kind],
        None,
    )


def pick_abstract_kind(title: str, category: str) -> str:
    text = f"{title} {category}".lower()
    if any(k in text for k in ("チェック", "checklist", "レビュー", "review", "要件", "一覧", "まとめ")):
        return "checklist"
    if any(k in text for k in ("セキュリティ", "security", "iam", "認証", "waf", "権限", "安全")):
        return "shield"
    if any(k in text for k in ("ai", "llm", "agent", "claude", "bedrock", "生成", "プロンプト")):
        return "spark"
    if any(k in text for k in ("設計", "architecture", "構成", "比較", "移行", "ネットワーク")):
        return "architecture"
    if any(k in text for k in ("コード", "code", "cli", "python", "typescript", "テスト", "スキル", "自動化")):
        return "code"
    return "cloud"


# --- Text Wrapping & Typography Sizing ---
_NO_START = set(
    "\u3001\u3002\uff0c\uff0e\u30fb\uff1a\uff1b\uff1f\uff01\u30fc"
    "\uff09\u300d\u300f\u3011\u3009\u300b\u3015\uff5d\u3017\u3019\u301b"
    "\u2018\u2019\u002d\u301c?!:;,.)]}"
    "\u3041\u3043\u3045\u3047\u3049\u3063\u3083\u3085\u3087\u308e"
    "\u30a1\u30a3\u30a5\u30a7\u30a9\u30c3\u30e3\u30e5\u30e7\u30ee\u30f5\u30f6"
)


def _is_katakana(ch: str) -> bool:
    return ch == "ー" or (unicodedata.category(ch).startswith("Lo") and "\u30A0" <= ch <= "\u30FF")


def _char_units(ch: str) -> float:
    return 0.56 if ord(ch) < 0x100 else 1.0


def _estimate_units(text: str) -> float:
    return sum(_char_units(c) for c in text)


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ord(ch) < 0x100:
            j = i
            while j < len(text) and ord(text[j]) < 0x100:
                j += 1
            parts = text[i:j].split(" ")
            for k, part in enumerate(parts):
                tok = part + (" " if k < len(parts) - 1 else "")
                if tok:
                    tokens.append(tok)
            i = j
        elif _is_katakana(ch):
            j = i
            while j < len(text) and _is_katakana(text[j]):
                j += 1
            tokens.append(text[i:j])
            i = j
        else:
            tokens.append(ch)
            i += 1
    return tokens


def _wrap_units(tokens: list[str], max_units: float) -> list[str]:
    lines: list[str] = []
    cur = ""
    for tok in tokens:
        test = cur + tok
        if cur and _estimate_units(test.rstrip()) > max_units:
            lines.append(cur.rstrip())
            cur = tok.lstrip() if tok.strip() else ""
        else:
            cur = test
    if cur.strip():
        lines.append(cur.rstrip())
    # Apply kinsoku
    if len(lines) <= 1:
        return lines
    out = [lines[0]]
    for ln in lines[1:]:
        while ln and ln[0] in _NO_START and out:
            out[-1] += ln[0]
            ln = ln[1:]
        if ln:
            out.append(ln)
    return out


def prepare_title_lines(title: str, max_units_per_line: float = 15.5) -> list[str]:
    # Support literal "\n" passed from shells as well as real newlines
    normalized = title.replace("\\n", "\n")
    if "\n" in normalized:
        return [seg.strip() for seg in normalized.split("\n") if seg.strip()]
    if _estimate_units(normalized) <= max_units_per_line:
        return [normalized.strip()]
    tokens = _tokenize(normalized.strip())
    greedy = _wrap_units(tokens, max_units_per_line)
    n_lines = len(greedy)
    if n_lines <= 1:
        return greedy
    total = _estimate_units(normalized.strip())
    target = total / n_lines
    lo, hi = target, max_units_per_line
    best = greedy
    for _ in range(16):
        mid = (lo + hi) / 2
        cand = _wrap_units(tokens, mid)
        if len(cand) <= n_lines and all(_estimate_units(l) <= max_units_per_line for l in cand):
            best = cand
            hi = mid
        else:
            lo = mid
    return best


def compute_font_size(
    lines: list[str], text_width_px: int, base_size: int, explicit_size: int | None
) -> int:
    if explicit_size is not None:
        return explicit_size
    max_units = max((_estimate_units(ln) for ln in lines), default=10.0)
    # 0.96 factor fits Noto Sans CJK JP Bold cleanly inside the text column without orphan wrap
    fit_size = int((text_width_px * 0.96) / max(max_units, 1.0))
    size = min(base_size, fit_size)
    if len(lines) >= 4:
        size = min(size, 40)
    elif len(lines) == 3:
        size = min(size, 48)
    return max(34, min(64, size))


# --- Selection Logic (Deterministic Hash Dispersion) ---
def _hash_int(seed: str) -> int:
    return int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16)


def choose_layout(title: str, icons_count: int, requested: str) -> str:
    if requested != "auto":
        return requested
    # 2 icons + comparison cue -> strongly prefer compare-duel
    if icons_count >= 2 and any(k in title.lower() for k in ("比較", "vs", "違い", "使い分け")):
        return "compare-duel"
    if icons_count >= 2:
        pool = ["compare-duel", "vivid-frame", "light-accent-card", "dark-glow", "dual-pane"]
        return pool[_hash_int(title + ":layout2") % len(pool)]
    if icons_count == 0:
        pool = ["editorial-abstract", "dark-glow", "light-accent-card", "warm-editorial", "dual-pane"]
        return pool[_hash_int(title + ":layout0") % len(pool)]
    pool = [
        "dark-glow",
        "light-accent-card",
        "warm-editorial",
        "vivid-frame",
        "dual-pane",
        "dark-terminal",
        "editorial-abstract",
    ]
    return pool[_hash_int(title + ":layout1") % len(pool)]


def choose_palette(title: str, layout: str, requested: str, icon_color: str | None) -> Palette:
    layout_mode = str(LAYOUTS[layout]["mode"])
    if requested != "auto":
        pal = PALETTES[requested]
        # Ensure contrast safety if a light palette is paired with a dark-only layout
        if layout_mode == "dark" and pal.mode == "light":
            fallback_dark = DARK_PALETTES[_hash_int(title + ":darkfix") % len(DARK_PALETTES)]
            base = PALETTES[fallback_dark]
            return Palette(
                name=f"{pal.name}->dark",
                mode="dark",
                bg=base.bg,
                bg_alt=base.bg_alt,
                ink=base.ink,
                muted=base.muted,
                accent=pal.accent,
                accent2=pal.accent2,
                badge_bg=base.badge_bg,
                badge_ink=base.badge_ink,
                badge_border=base.badge_border,
            )
        return pal

    pool = DARK_PALETTES if layout_mode == "dark" else LIGHT_PALETTES
    picked = PALETTES[pool[_hash_int(title + ":palette") % len(pool)]]
    if icon_color:
        return Palette(
            name=picked.name,
            mode=picked.mode,
            bg=picked.bg,
            bg_alt=picked.bg_alt,
            ink=picked.ink,
            muted=picked.muted,
            accent=icon_color,
            accent2=picked.accent2,
            badge_bg=picked.badge_bg,
            badge_ink=picked.badge_ink,
            badge_border=picked.badge_border,
        )
    return picked


def apply_accent_override(pal: Palette, accent: str | None) -> Palette:
    if not accent:
        return pal
    return Palette(
        name=pal.name,
        mode=pal.mode,
        bg=pal.bg,
        bg_alt=pal.bg_alt,
        ink=pal.ink,
        muted=pal.muted,
        accent=accent,
        accent2=pal.accent2,
        badge_bg=pal.badge_bg,
        badge_ink=pal.badge_ink,
        badge_border=pal.badge_border,
    )


# --- HTML Builders ---
def _file_data_uri(path: Path, mime: str) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _svg_data_uri(svg: str) -> str:
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def render_logo(dark_bg: bool, scale: float = 1.0) -> str:
    logo_path = LOGO_WHITE_PATH if dark_bg else LOGO_DARK_PATH
    h = int(38 * scale)
    if logo_path.exists():
        uri = _file_data_uri(logo_path, "image/png")
        return (
            f'<img src="{uri}" alt="CloudBuilders" '
            f'style="height:{h}px;width:auto;display:block;object-fit:contain;">'
        )
    fg = "#FFFFFF" if dark_bg else "#0E3A5D"
    return f'<span style="font-size:{int(24*scale)}px;font-weight:800;color:{fg};">CloudBuilders</span>'


def render_icon_tile(icon: ResolvedIcon, size: int, accent_fallback: str) -> str:
    radius = int(size * 0.20)
    if icon.kind == "aws":
        uri = _svg_data_uri(icon.svg)
        return f"""
        <div style="width:{size}px;height:{size}px;border-radius:{radius}px;overflow:hidden;
             box-shadow:0 16px 36px rgba(15,23,42,0.20);flex-shrink:0;display:flex;">
          <img src="{uri}" alt="{html.escape(icon.label)}" style="width:100%;height:100%;display:block;">
        </div>"""

    bg_color = icon.color or accent_fallback
    if icon.kind == "simple":
        # Tint monochrome simple-icon SVG to crisp white inside a branded tile
        white_svg = re.sub(r"<svg\b", '<svg fill="#FFFFFF"', icon.svg, count=1)
        uri = _svg_data_uri(white_svg)
        inner = int(size * 0.56)
    else:
        uri = _svg_data_uri(icon.svg)
        inner = int(size * 0.64)

    return f"""
    <div style="width:{size}px;height:{size}px;border-radius:{radius}px;
         background:linear-gradient(135deg,{bg_color},color-mix(in srgb,{bg_color} 72%,#000));
         display:flex;align-items:center;justify-content:center;
         box-shadow:0 16px 36px rgba(15,23,42,0.20);flex-shrink:0;">
      <img src="{uri}" alt="{html.escape(icon.label)}" style="width:{inner}px;height:{inner}px;display:block;">
    </div>"""


def render_icon_group(icons: list[ResolvedIcon], size: int, accent: str, gap: int = 16) -> str:
    if len(icons) == 1:
        return render_icon_tile(icons[0], size=size, accent_fallback=accent)
    sub = int(size * 0.82)
    tiles = "".join(render_icon_tile(ic, size=sub, accent_fallback=accent) for ic in icons[:2])
    return f'<div style="display:flex;align-items:center;gap:{gap}px;">{tiles}</div>'


def pattern_css(pattern: str, pal: Palette) -> str:
    if pattern == "dots":
        dot = "rgba(255,255,255,0.10)" if pal.mode == "dark" else f"color-mix(in srgb,{pal.accent} 16%,transparent)"
        return f"background-image:radial-gradient({dot} 1.6px,transparent 1.6px);background-size:26px 26px;"
    if pattern == "grid":
        line = "rgba(255,255,255,0.06)" if pal.mode == "dark" else f"color-mix(in srgb,{pal.accent} 8%,transparent)"
        return (
            f"background-image:linear-gradient({line} 1px,transparent 1px),"
            f"linear-gradient(90deg,{line} 1px,transparent 1px);background-size:36px 36px;"
        )
    if pattern == "aurora":
        return (
            f"background-image:radial-gradient(circle at 82% 48%, color-mix(in srgb,{pal.accent} 38%,transparent), transparent 46%),"
            f"radial-gradient(circle at 12% 16%, color-mix(in srgb,{pal.accent2} 22%,transparent), transparent 42%);"
        )
    if pattern == "diagonal":
        stripe = "rgba(255,255,255,0.04)" if pal.mode == "dark" else "rgba(15,23,42,0.03)"
        return f"background-image:repeating-linear-gradient(-45deg,{stripe} 0,{stripe} 14px,transparent 14px,transparent 28px);"
    return ""


def render_category_badge(category: str, pal: Palette, solid: bool = False) -> str:
    if not category:
        return ""
    if solid:
        return (
            f'<span style="padding:8px 18px;border-radius:999px;'
            f'background:{pal.accent};color:#FFFFFF;font-size:18px;font-weight:700;'
            f'letter-spacing:0.02em;">{html.escape(category)}</span>'
        )
    return (
        f'<span style="padding:8px 18px;border-radius:999px;'
        f'background:{pal.badge_bg};color:{pal.badge_ink};'
        f'border:1.5px solid {pal.badge_border};font-size:18px;font-weight:700;'
        f'letter-spacing:0.02em;">{html.escape(category)}</span>'
    )


def build_html(
    lines: list[str],
    layout: str,
    pal: Palette,
    pattern: str,
    icons: list[ResolvedIcon],
    category: str,
    footer_text: str,
    vs_label: str,
    font_size: int,
    font_path: Path | None,
) -> str:
    title_html = "<br>".join(html.escape(ln) for ln in lines)
    font_css = ""
    if font_path and font_path.exists():
        font_css = f"""
        @font-face {{
          font-family: "NotoSansJP";
          src: url("{font_path.resolve().as_uri()}");
          font-weight: 100 900;
          font-style: normal;
        }}"""

    pat_css = pattern_css(pattern, pal)
    rings_svg = ""
    if pattern == "rings":
        stroke = pal.muted if pal.mode == "dark" else pal.accent
        op = "0.18" if pal.mode == "dark" else "0.14"
        rings_svg = f"""
        <svg style="position:absolute;right:-30px;top:-30px;opacity:{op};pointer-events:none;" width="500" height="500" viewBox="0 0 500 500" fill="none">
          <circle cx="310" cy="220" r="200" stroke="{stroke}" stroke-width="2"/>
          <circle cx="310" cy="220" r="142" stroke="{stroke}" stroke-width="2" stroke-dasharray="10 10"/>
          <circle cx="310" cy="220" r="84" stroke="{stroke}" stroke-width="2"/>
        </svg>"""

    footer_display = html.escape(footer_text)

    if layout == "compare-duel":
        extra_css = f"body {{ background:{pal.bg}; color:{pal.ink}; {pat_css} position:relative; }}"
        c1 = icons[0].color or pal.accent
        c2 = (icons[1].color if len(icons) >= 2 else None) or pal.accent2
        if len(icons) >= 2:
            icon_box = f"""
            <div style="display:flex;align-items:center;gap:26px;background:#FFFFFF;padding:20px 36px;border-radius:28px;border:1.5px solid rgba(15,23,42,0.08);box-shadow:0 16px 40px rgba(15,23,42,0.10);">
              {render_icon_tile(icons[0], 112, c1)}
              <span style="font-size:26px;font-weight:800;color:#94A3B8;padding:0 6px;">{html.escape(vs_label)}</span>
              {render_icon_tile(icons[1], 112, c2)}
            </div>"""
        else:
            icon_box = f"""
            <div style="background:#FFFFFF;padding:20px 28px;border-radius:28px;border:1.5px solid rgba(15,23,42,0.08);box-shadow:0 16px 40px rgba(15,23,42,0.10);">
              {render_icon_tile(icons[0], 116, c1)}
            </div>"""
        body = f"""
        {rings_svg}
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:48px 64px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(False)}
            {render_category_badge(category, pal)}
          </div>
          <div style="display:flex;flex-direction:column;align-items:center;gap:28px;text-align:center;">
            {icon_box}
            <h1 style="font-size:{font_size}px;line-height:1.32;letter-spacing:-0.02em;color:{pal.ink};">{title_html}</h1>
          </div>
          <div style="height:8px;width:100%;border-radius:4px;background:linear-gradient(90deg,{c1} 0%,{c1} 48%,{c2} 52%,{c2} 100%);"></div>
        </div>"""

    elif layout == "dark-glow":
        extra_css = f"body {{ background:{pal.bg}; color:{pal.ink}; {pat_css} position:relative; }}"
        body = f"""
        {rings_svg}
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:54px 66px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(True)}
            {render_category_badge(category, pal)}
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:48px;">
            <h1 style="flex:1;font-size:{font_size}px;line-height:1.34;color:{pal.ink};">{title_html}</h1>
            <div style="padding:26px;border-radius:32px;background:rgba(255,255,255,0.06);border:1.5px solid color-mix(in srgb,{pal.accent} 48%,transparent);box-shadow:0 0 60px color-mix(in srgb,{pal.accent} 34%,transparent);">
              {render_icon_group(icons, size=146, accent=pal.accent)}
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:12px;color:{pal.muted};font-size:17px;letter-spacing:0.06em;">
            <span style="width:36px;height:3px;background:{pal.accent};border-radius:2px;"></span>
            <span>{footer_display}</span>
          </div>
        </div>"""

    elif layout == "vivid-frame":
        extra_css = f"body {{ background:linear-gradient(135deg,{pal.accent} 0%,{pal.accent2} 100%); padding:24px; }}"
        body = f"""
        <div style="width:100%;height:100%;background:#FFFFFF;border-radius:22px;padding:46px 56px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:0 18px 44px rgba(15,23,42,0.22);">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(False)}
            {render_category_badge(category, pal, solid=True)}
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:38px;">
            <h1 style="flex:1;font-size:{font_size}px;line-height:1.34;color:#0F172A;">{title_html}</h1>
            <div style="background:{pal.bg};padding:24px;border-radius:24px;border:1.5px solid {pal.bg_alt};">
              {render_icon_group(icons, size=120, accent=pal.accent, gap=14)}
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;color:#64748B;font-size:17px;letter-spacing:0.05em;">
            <span>{footer_display}</span>
            <span style="width:120px;height:6px;border-radius:3px;background:linear-gradient(90deg,{pal.accent},{pal.accent2});"></span>
          </div>
        </div>"""

    elif layout == "light-accent-card":
        extra_css = f"body {{ background:{pal.bg}; color:{pal.ink}; {pat_css} position:relative; }}"
        body = f"""
        {rings_svg}
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:50px 64px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(False)}
            {render_category_badge(category, pal)}
          </div>
          <div style="display:flex;align-items:center;gap:42px;">
            <div style="width:12px;align-self:stretch;border-radius:6px;background:linear-gradient(180deg,{pal.accent},{pal.accent2});flex-shrink:0;"></div>
            <h1 style="flex:1;font-size:{font_size}px;line-height:1.34;color:{pal.ink};">{title_html}</h1>
            <div style="background:#FFFFFF;padding:26px;border-radius:28px;border:2px solid {pal.bg_alt};box-shadow:0 20px 44px rgba(15,23,42,0.10);">
              {render_icon_group(icons, size=134, accent=pal.accent)}
            </div>
          </div>
          <div style="color:{pal.muted};font-size:17px;font-weight:700;letter-spacing:0.05em;">{footer_display}</div>
        </div>"""

    elif layout == "warm-editorial":
        extra_css = f"body {{ background:linear-gradient(135deg,{pal.bg} 0%,{pal.bg_alt} 100%); color:{pal.ink}; position:relative; }}"
        body = f"""
        <div style="position:absolute;right:-60px;top:-60px;width:360px;height:360px;border-radius:50%;background:color-mix(in srgb,{pal.accent} 18%,transparent);"></div>
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:52px 64px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(False)}
            {render_category_badge(category, pal, solid=True)}
          </div>
          <div style="display:flex;align-items:center;gap:46px;">
            <div style="background:#FFFFFF;padding:24px;border-radius:28px;box-shadow:0 20px 45px rgba(15,23,42,0.13);">
              {render_icon_group(icons, size=138, accent=pal.accent)}
            </div>
            <h1 style="flex:1;font-size:{font_size}px;line-height:1.34;color:{pal.ink};">{title_html}</h1>
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;color:{pal.muted};font-size:17px;font-weight:700;letter-spacing:0.05em;">
            <span>{footer_display}</span>
            <span>CLOUDBUILDERS</span>
          </div>
        </div>"""

    elif layout == "editorial-abstract":
        extra_css = f"body {{ background:linear-gradient(135deg,{pal.bg} 0%,{pal.bg_alt} 100%); color:{pal.ink}; {pat_css} position:relative; }}"
        sub_label = html.escape((category.split("/")[-1].strip() if category else icons[0].label).upper())
        body = f"""
        {rings_svg}
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:54px 66px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            {render_logo(True)}
            {render_category_badge(category, pal)}
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;gap:46px;">
            <h1 style="flex:1;font-size:{font_size}px;line-height:1.34;color:{pal.ink};">{title_html}</h1>
            <div style="display:flex;flex-direction:column;align-items:center;gap:12px;background:rgba(255,255,255,0.08);border:1.5px solid color-mix(in srgb,{pal.accent} 40%,transparent);padding:26px;border-radius:28px;">
              {render_icon_group(icons, size=128, accent=pal.accent)}
              <span style="font-size:15px;color:{pal.muted};font-weight:700;letter-spacing:0.06em;">{sub_label}</span>
            </div>
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <div style="height:5px;width:150px;border-radius:3px;background:{pal.accent};"></div>
            <span style="font-size:16px;color:{pal.muted};letter-spacing:0.05em;">{footer_display}</span>
          </div>
        </div>"""

    elif layout == "dual-pane":
        extra_css = f"body {{ background:#FFFFFF; color:{pal.ink}; }}"
        body = f"""
        <div style="width:100%;height:100%;display:flex;">
          <div style="width:380px;height:100%;background:linear-gradient(160deg,{pal.accent},color-mix(in srgb,{pal.accent} 62%,#0F172A));padding:50px 42px;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden;flex-shrink:0;">
            <div style="position:absolute;width:340px;height:340px;border-radius:50%;border:2px solid rgba(255,255,255,0.15);bottom:-110px;left:-90px;"></div>
            <div style="position:relative;z-index:1;">{render_logo(True, 0.90)}</div>
            <div style="position:relative;z-index:1;display:flex;justify-content:center;">
              <div style="background:rgba(255,255,255,0.16);padding:24px;border-radius:28px;border:1px solid rgba(255,255,255,0.24);">
                {render_icon_group(icons, size=140, accent=pal.accent, gap=14)}
              </div>
            </div>
            <div style="position:relative;z-index:1;color:rgba(255,255,255,0.85);font-size:16px;letter-spacing:0.06em;">{footer_display}</div>
          </div>
          <div style="flex:1;padding:64px 62px;display:flex;flex-direction:column;justify-content:center;gap:26px;background:#FFFFFF;{pat_css}">
            <div>{render_category_badge(category, pal)}</div>
            <h1 style="font-size:{font_size}px;line-height:1.35;letter-spacing:-0.02em;color:{pal.ink};">{title_html}</h1>
            <div style="width:76px;height:5px;border-radius:3px;background:{pal.accent};"></div>
          </div>
        </div>"""

    else:  # dark-terminal
        extra_css = f"body {{ background:{pal.bg}; color:{pal.ink}; {pat_css} position:relative; }}"
        parts = [re.sub(r"[^a-z0-9+]+", "-", p.strip().lower()).strip("-") for p in (category or "tech-blog").split("/")]
        cmd_slug = "/".join(p for p in parts if p) or "tech-blog"
        body = f"""
        {rings_svg}
        <div style="position:relative;z-index:1;width:100%;height:100%;padding:44px 56px;display:flex;flex-direction:column;justify-content:space-between;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            {render_logo(True)}
            <div style="display:flex;gap:10px;align-items:center;">
              <span style="width:13px;height:13px;border-radius:50%;background:#EF4444;"></span>
              <span style="width:13px;height:13px;border-radius:50%;background:#F59E0B;"></span>
              <span style="width:13px;height:13px;border-radius:50%;background:#22C55E;"></span>
            </div>
          </div>
          <div style="background:rgba(30,41,59,0.82);border:1.5px solid rgba(148,163,184,0.24);border-radius:24px;padding:42px 48px;display:flex;align-items:center;gap:42px;box-shadow:0 24px 60px rgba(0,0,0,0.42);">
            {render_icon_group(icons, size=136, accent=pal.accent)}
            <div style="flex:1;display:flex;flex-direction:column;gap:16px;">
              <div><span style="font-size:18px;color:{pal.accent};font-weight:700;letter-spacing:0.05em;">$ {html.escape(cmd_slug)}</span></div>
              <h1 style="font-size:{font_size}px;line-height:1.34;color:{pal.ink};">{title_html}</h1>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;color:{pal.muted};font-size:17px;letter-spacing:0.04em;">
            <span>cloudbuilders.jp</span>
            <span>{footer_display}</span>
          </div>
        </div>"""

    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<style>
{font_css}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{
  width: {WIDTH}px;
  height: {HEIGHT}px;
  overflow: hidden;
  font-family: "NotoSansJP", -apple-system, BlinkMacSystemFont, "Hiragino Sans", sans-serif;
  -webkit-font-smoothing: antialiased;
}}
{extra_css}
</style>
</head>
<body>
{body}
</body>
</html>"""


# --- Browser Rendering (Chrome/Chromium Direct -> agent-browser Fallback) ---
def find_browser_binary() -> str | None:
    candidates = [
        os.environ.get("EYECATCH_BROWSER_PATH"),
        os.environ.get("AGENT_BROWSER_EXECUTABLE_PATH"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("google-chrome"),
        shutil.which("google-chrome-stable"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    return None


def read_png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
            w, h = struct.unpack(">II", head[16:24])
            return (w, h)
    except OSError:
        return None
    return None


def render_with_chrome(binary: str, html_str: str, output_path: Path) -> None:
    with tempfile.TemporaryDirectory() as td:
        html_path = Path(td) / "eyecatch.html"
        html_path.write_text(html_str, encoding="utf-8")
        cmd = [
            binary,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={WIDTH},{HEIGHT}",
            f"--screenshot={output_path.resolve()}",
        ]
        if platform.system() == "Linux":
            cmd.extend(["--no-sandbox", "--disable-dev-shm-usage"])
        cmd.append(html_path.as_uri())
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not output_path.exists() or output_path.stat().st_size == 0:
            raise RuntimeError(f"Chromium 描画に失敗しました: {res.stderr.strip()}")


def render_with_agent_browser(html_str: str, output_path: Path) -> None:
    ab = shutil.which("agent-browser")
    if not ab:
        raise RuntimeError(
            "Chrome/Chromium および agent-browser が見つかりません。\n"
            "Dev Container を使うか、Google Chrome / Chromium をインストールし "
            "AGENT_BROWSER_EXECUTABLE_PATH を設定してください。"
        )
    with tempfile.TemporaryDirectory() as td:
        html_path = Path(td) / "eyecatch.html"
        html_path.write_text(html_str, encoding="utf-8")
        try:
            subprocess.run([ab, "set", "viewport", str(WIDTH), str(HEIGHT)], check=True, capture_output=True, timeout=20)
            subprocess.run([ab, "open", html_path.as_uri()], check=True, capture_output=True, timeout=30)
            subprocess.run([ab, "screenshot", str(output_path.resolve())], check=True, capture_output=True, timeout=30)
        finally:
            subprocess.run([ab, "close"], capture_output=True, timeout=10)


def render_html(html_str: str, output_path: Path) -> str:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    binary = find_browser_binary()
    if binary:
        render_with_chrome(binary, html_str, output_path)
        return f"chromium ({Path(binary).name})"
    render_with_agent_browser(html_str, output_path)
    return "agent-browser"


# --- CLI ---
def print_options() -> None:
    print("=== Layouts ===")
    for name, info in LAYOUTS.items():
        print(f"  {name:<20} [{info['mode']:<5}] {info['desc']}")
    print("\n=== Palettes ===")
    for name, p in PALETTES.items():
        print(f"  {name:<20} [{p.mode:<5}] bg={p.bg} accent={p.accent}")
    print("\n=== Patterns ===")
    print("  " + ", ".join(PATTERNS))
    print("\n=== Abstract Icons (abstract:<kind>) ===")
    print("  " + ", ".join(ABSTRACT_ICONS.keys()))
    print("\n=== Common AWS Icon Aliases (aws:<alias> or aws:<ExactServiceName>) ===")
    print("  " + ", ".join(sorted(AWS_ICON_ALIASES.keys())))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ブログアイキャッチ画像（1200x630）を動的HTML/CSS+Chromiumで生成する"
    )
    parser.add_argument("title", nargs="?", help="タイトルテキスト（\\n で改行位置を明示可能）")
    parser.add_argument("output", nargs="?", help="出力PNGファイルパス")
    parser.add_argument(
        "--layout",
        default="auto",
        choices=["auto", *LAYOUTS.keys()],
        help="レイアウト型 (default: auto)",
    )
    parser.add_argument(
        "--palette",
        default="auto",
        choices=["auto", *PALETTES.keys()],
        help="カラーパレット (default: auto)",
    )
    parser.add_argument(
        "--pattern",
        default="auto",
        choices=["auto", *PATTERNS],
        help="背景パターン (default: auto)",
    )
    parser.add_argument("--category", default="", help="カテゴリ/タグバッジ（例: 'AWS / Serverless'）")
    parser.add_argument(
        "--icon",
        action="append",
        default=[],
        help="アイコン指定（最大2個）: aws:<Service>, simple:<slug>[:#hex], abstract:<kind>",
    )
    parser.add_argument("--accent", default=None, help="アクセント色を上書き（例: '#ED7100'）")
    parser.add_argument("--footer", default="CLOUDBUILDERS TECH BLOG", help="下部サブテキスト")
    parser.add_argument("--vs-label", default=None, help="compare-duel の2アイコン間ラベル（未指定時は自動判定）")
    parser.add_argument("--size", type=int, default=None, help="タイトルフォントサイズ(px)を明示指定")
    parser.add_argument("--font-url", default=None, help="フォントURL (TTF/OTF)")
    parser.add_argument("--font-file", default=None, help="ローカルフォントファイルパス")
    parser.add_argument("--dump-html", default=None, help="生成HTMLを指定パスに保存（ブラウザ描画をスキップ）")
    parser.add_argument("--list-options", action="store_true", help="利用可能なレイアウト・パレット・アイコン一覧を表示")

    args = parser.parse_args()

    if args.list_options:
        print_options()
        return

    if not args.title or (not args.output and not args.dump_html):
        parser.error("title と output（または --dump-html）を指定してください。")

    icon_cache = Path(os.environ.get("EYECATCH_ICON_CACHE", str(DEFAULT_ICON_CACHE_DIR)))
    fallback_abstract = pick_abstract_kind(args.title, args.category)

    raw_icons = args.icon[:2]
    if raw_icons:
        resolved_icons = [resolve_icon(spec, icon_cache, fallback_abstract) for spec in raw_icons]
    else:
        resolved_icons = [
            ResolvedIcon(
                f"abstract:{fallback_abstract}",
                "abstract",
                fallback_abstract,
                ABSTRACT_ICONS[fallback_abstract],
                None,
            )
        ]

    layout = choose_layout(args.title, len(raw_icons), args.layout)
    first_icon_color = resolved_icons[0].color if raw_icons else None
    palette = choose_palette(args.title, layout, args.palette, first_icon_color)
    palette = apply_accent_override(palette, args.accent)

    pattern = str(LAYOUTS[layout]["default_pattern"]) if args.pattern == "auto" else args.pattern

    # Auto-choose VS vs + label for 2-icon compare-duel
    if args.vs_label is not None:
        vs_label = args.vs_label
    elif any(k in args.title.lower() for k in ("比較", "vs", "違い", "使い分け")):
        vs_label = "VS"
    else:
        vs_label = "+"

    # Font resolution
    font_path: Path | None
    if args.font_file:
        font_path = Path(args.font_file)
        if not font_path.exists():
            print(f"フォントファイルが見つかりません: {font_path}", file=sys.stderr)
            sys.exit(1)
    else:
        font_url = args.font_url or os.environ.get("EYECATCH_FONT_URL", DEFAULT_FONT_URL)
        font_cache = Path(os.environ.get("EYECATCH_FONT_CACHE", str(DEFAULT_FONT_CACHE_DIR)))
        font_path = get_font(font_url, font_cache)

    layout_info = LAYOUTS[layout]
    text_width_px = int(layout_info["text_width_px"])
    if len(resolved_icons) >= 2 and layout != "compare-duel":
        text_width_px = int(text_width_px * 0.88)
    base_size = int(layout_info["base_size"])

    max_units = max(12.0, (text_width_px * 0.94) / base_size)
    lines = prepare_title_lines(args.title, max_units_per_line=max_units)
    font_size = compute_font_size(lines, text_width_px, base_size, args.size)

    html_str = build_html(
        lines=lines,
        layout=layout,
        pal=palette,
        pattern=pattern,
        icons=resolved_icons,
        category=args.category,
        footer_text=args.footer,
        vs_label=vs_label,
        font_size=font_size,
        font_path=font_path,
    )

    if args.dump_html:
        dump_path = Path(args.dump_html)
        dump_path.parent.mkdir(parents=True, exist_ok=True)
        dump_path.write_text(html_str, encoding="utf-8")
        print(
            f"HTML出力完了: {dump_path} "
            f"(layout={layout}, palette={palette.name}, pattern={pattern}, "
            f"icons={[i.label for i in resolved_icons]}, size={font_size}px)"
        )
        return

    out_path = Path(args.output)
    engine = render_html(html_str, out_path)
    dims = read_png_dimensions(out_path)
    dim_str = f"{dims[0]}x{dims[1]}" if dims else "unknown"
    print(
        f"生成完了: {out_path} ({dim_str}, engine={engine})\n"
        f"  layout={layout} | palette={palette.name} | pattern={pattern} | "
        f"icons={[i.label for i in resolved_icons]} | size={font_size}px"
    )
    if dims and dims != (WIDTH, HEIGHT):
        print(f"[warn] 出力サイズが想定({WIDTH}x{HEIGHT})と異なります: {dim_str}", file=sys.stderr)


if __name__ == "__main__":
    main()
