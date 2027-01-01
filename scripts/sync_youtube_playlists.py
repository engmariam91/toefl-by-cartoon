#!/usr/bin/env python3
"""Create a dedicated learning hub and one lesson page for every video in every public channel playlist."""
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import urlencode
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from sync_youtube_videos import editorial_article

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://toefl-by-cartoon.pages.dev"
CHANNEL_ID = "UCmrglCywdwGV5xMyDAjrtzg"
OUT = ROOT / "playlists"
OUT.mkdir(exist_ok=True)

def api(endpoint, params, key):
    params = dict(params)
    params["key"] = key
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}?{urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "TOEFLbyCartoonSiteBot/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        data = json.loads(response.read().decode("utf-8"))
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "YouTube Data API request failed"))
    return data

def clean(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value or "")).strip()

def lesson_text(value):
    """Keep the educational content, removing channel promotions and hashtag footers."""
    value = (value or "").replace("\r", " ").replace("\n", " ")
    value = re.split(r"\s*\.{8,}\s*", value, maxsplit=1)[0]
    for marker in ("✅ تابعنا", "تابعنا علشان", "لايك ومشاركة", "📚 TOEFL by Cartoon:", "Subscribe and turn on notifications", "New videos every week"):
        if marker in value:
            value = value.split(marker, 1)[0]
    value = value.replace("**", "").replace("__", "")
    value = re.sub(r"(?:\s+#[\w\u0600-\u06FF]+){1,}\s*$", "", value)
    return re.sub(r"\s+", " ", value).strip()


def shorten(value, limit):
    value = re.sub(r"\s+", " ", value or "").strip()
    if len(value) <= limit:
        return value
    clipped = value[:limit].rsplit(" ", 1)[0].rstrip(" ،؛:.-")
    return (clipped or value[:limit].rstrip()) + "…"


def channel_playlists(key):
    found, token = [], None
    while True:
        args = {"part": "snippet,contentDetails", "channelId": CHANNEL_ID, "maxResults": 50}
        if token:
            args["pageToken"] = token
        data = api("playlists", args, key)
        found.extend(data.get("items", []))
        token = data.get("nextPageToken")
        if not token:
            return found

def playlist_videos(pid, key):
    items, token = [], None
    while True:
        args = {"part": "snippet,contentDetails", "playlistId": pid, "maxResults": 50}
        if token:
            args["pageToken"] = token
        data = api("playlistItems", args, key)
        items.extend(data.get("items", []))
        token = data.get("nextPageToken")
        if not token:
            break
    ids = [x.get("contentDetails", {}).get("videoId") for x in items]
    ids = [x for x in ids if x]
    details = {}
    for start in range(0, len(ids), 50):
        batch = api("videos", {"part": "snippet,contentDetails", "id": ",".join(ids[start:start+50]), "maxResults": 50}, key)
        details.update({x["id"]: x for x in batch.get("items", [])})
    result = []
    for item in items:
        vid = item.get("contentDetails", {}).get("videoId")
        detail = details.get(vid)
        if not detail:
            continue
        sn = detail.get("snippet", {})
        result.append({
            "id": vid,
            "title": sn.get("title") or "TOEFL by Cartoon video",
            "description": clean(sn.get("description", "")),
            "published": sn.get("publishedAt") or datetime.now(timezone.utc).date().isoformat() + "T00:00:00Z",
            "duration": detail.get("contentDetails", {}).get("duration", ""),
        })
    return result


def known_playlist_feed(pid):
    url = f"https://www.youtube.com/feeds/videos.xml?playlist_id={pid}"
    req = urllib.request.Request(url, headers={"User-Agent":"TOEFLbyCartoonSiteBot/1.0"})
    with urllib.request.urlopen(req, timeout=35) as response:
        root = ET.fromstring(response.read())
    ns = {"atom":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015","media":"http://search.yahoo.com/mrss/"}
    videos = []
    for entry in root.findall("atom:entry", ns):
        node = entry.find("yt:videoId", ns)
        if node is None or not node.text:
            continue
        desc = entry.find("media:group/media:description", ns)
        pub = entry.find("atom:published", ns)
        title = entry.find("atom:title", ns)
        videos.append({
            "id":node.text.strip(),
            "title":(title.text or "TOEFL by Cartoon video").strip() if title is not None else "TOEFL by Cartoon video",
            "description":clean(desc.text if desc is not None else ""),
            "published":(pub.text or datetime.now(timezone.utc).date().isoformat()+"T00:00:00Z") if pub is not None else datetime.now(timezone.utc).date().isoformat()+"T00:00:00Z",
        })
    return videos


def seo_title(value, suffix=" | TOEFL"):
    value = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "", value or "")
    value = re.sub(r"\s+#\w+", "", value)
    value = re.sub(r"\s*[|•·].*$", "", value)
    value = re.sub(r"\s+", " ", value).strip(" -|")
    limit = max(24, 58 - len(suffix))
    if len(value) > limit:
        value = value[:limit].rsplit(" ", 1)[0] or value[:limit]
    return (value + suffix).strip()

def lesson_html(pl, video, pos, videos):
    pid = pl["id"]
    vid = escape(video["id"], quote=True)
    title = escape(video["title"])
    ptitle = escape(pl["title"])
    playlist_name = re.sub(r"^(?:قائمة\s+)+", "", pl["title"]).strip() or "قائمة تشغيل"
    search_title = escape(seo_title(video["title"], suffix=f" | Lesson {pos + 1} | TOEFL"))
    lesson_summary = lesson_text(video["description"]) or "شاهد الفيديو، ودوّن الأمثلة والكلمات الجديدة، ثم اختبر فهمك قبل الانتقال إلى الدرس التالي."
    desc = escape(lesson_summary)
    article = editorial_article(video)
    meta_description = escape(shorten(f"الدرس {pos+1} من سلسلة {playlist_name}: {video['title']}. شاهد الشرح والأمثلة وتدرّب على التطبيق.", 155), quote=True)
    url = f"{SITE}/playlists/{pid}/{vid}"
    prev = videos[pos-1] if pos else None
    nxt = videos[pos+1] if pos+1 < len(videos) else None
    prev_html = f'<a href="/playlists/{pid}/{escape(prev["id"], quote=True)}">← الدرس السابق</a>' if prev else ""
    next_html = f'<a class="next" href="/playlists/{pid}/{escape(nxt["id"], quote=True)}">الدرس التالي ←</a>' if nxt else ""
    video_object = {
        "@type":"VideoObject","@id":url + "#video","name":video["title"],
        "description":lesson_summary,
        "thumbnailUrl":[f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
        "uploadDate":video["published"],
        "embedUrl":f"https://www.youtube.com/embed/{vid}",
        "url":f"https://www.youtube.com/watch?v={vid}"
    }
    if video.get("duration"):
        video_object["duration"] = video["duration"]
    data = {
        "@context":"https://schema.org",
        "@graph":[
            {
                "@type":"WebPage","@id":url + "#webpage","url":url,
                "name":video["title"],"inLanguage":"ar",
                "mainEntity":{"@id":url + "#video"}
            },
            {
                "@type":"LearningResource","@id":url + "#learning-resource",
                "name":video["title"],"description":lesson_summary,
                "learningResourceType":"Video lesson","inLanguage":["ar","en"],"url":url,
                "isPartOf":{"@type":"CreativeWorkSeries","name":pl["title"],"url":f"{SITE}/playlists/{pid}"},
                "mainEntityOfPage":{"@id":url + "#webpage"}
            },
            video_object
        ]
    }
    schema = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large"><meta name="description" content="{meta_description}">
<link rel="canonical" href="{url}"><meta property="og:type" content="video.other"><meta property="og:title" content="{search_title}"><meta property="og:url" content="{url}">
<meta property="og:image" content="https://i.ytimg.com/vi/{vid}/hqdefault.jpg"><meta name="twitter:card" content="summary_large_image">
<title>{search_title}</title><script type="application/ld+json">{schema}</script>
<style>
:root{{--n:#101d3a;--g:#ffc928;--c:#fffdf7;--m:#68738a;--l:#e8ebf2}}*{{box-sizing:border-box}}body{{margin:0;background:var(--c);color:#18233b;font:16px/1.8 Arial,Tahoma,sans-serif}}
header{{background:var(--n);padding:18px 5%}}header a{{color:white;text-decoration:none;font-weight:900;display:flex;align-items:center;gap:10px}}header a::before{{content:"";width:46px;height:46px;display:inline-block;background:url('/assets/toefl-by-cartoon-logo.svg') center/contain no-repeat;border-radius:50%}}header b{{color:var(--g)}}
.lesson-article{{background:#fff;border:1px solid var(--l);border-radius:18px;padding:clamp(20px,4vw,34px);margin:24px 0}}
.lesson-article h2{{color:var(--n);font-size:21px;margin:25px 0 8px}}.lesson-article p{{color:#526078}}.lesson-article .article-lead{{font-size:18px;color:#18233b;font-weight:700}}.lesson-takeaway{{background:#fff7d8;border-right:4px solid var(--g);padding:16px;border-radius:10px;margin:22px 0}}.article-keywords{{font-size:13px;color:var(--m)!important}}.video-description-note{{color:#a0a7b4;font-size:12px;line-height:1.6;margin:26px 0 8px}}
main{{width:min(920px,92%);margin:35px auto 60px}}.crumb,.back{{color:#986900;font-weight:900;text-decoration:none}}h1{{font-size:clamp(26px,5vw,42px);line-height:1.3;color:var(--n)}}
.meta{{color:var(--m);font-size:13px}}.player{{aspect-ratio:16/9;background:#081020;border-radius:17px;overflow:hidden;margin:22px 0}}iframe{{width:100%;height:100%;border:0}}
.player-facade{{position:relative;display:block;width:100%;height:100%;padding:0;border:0;background:#081020;cursor:pointer;color:#fff;text-align:center}}
.player-facade img{{display:block;width:100%;height:100%;object-fit:cover}}
.player-facade:focus-visible{{outline:4px solid var(--g);outline-offset:-5px}}
.play-icon{{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);display:grid;place-items:center;width:76px;height:54px;border-radius:16px;background:#e62117;color:#fff;font-size:25px;box-shadow:0 4px 18px #0008}}
.play-label{{position:absolute;right:12px;bottom:12px;padding:4px 10px;border-radius:8px;background:#101d3aeb;color:#fff;font-size:13px;font-weight:700}}
.study{{background:white;border:1px solid var(--l);border-radius:16px;padding:22px;margin:22px 0}}.study h2{{color:var(--n);font-size:20px}}
.study p{{color:#526078}}.nav{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:22px 0}}.nav a{{padding:11px 15px;border:1px solid var(--l);border-radius:10px;text-decoration:none;color:var(--n);font-weight:900}}.nav .next{{background:var(--g);border-color:var(--g)}}
</style></head><body><header><a href="/">TOEFL <b>by Cartoon</b></a></header><main>
<a class="crumb" href="/playlists/index">قوائم التشغيل</a> ← <a class="crumb" href="/playlists/{pid}">{ptitle}</a>
<h1>{title}</h1><p class="meta">الدرس {pos+1} من {len(videos)} · {ptitle}</p>
<div class="player">
<button class="player-facade" type="button" data-video-id="{vid}" data-video-title="{title}" aria-label="تشغيل الفيديو: {title}">
<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" fetchpriority="high" decoding="async">
<span class="play-icon" aria-hidden="true">▶</span><span class="play-label">تشغيل الفيديو</span>
</button></div>
{article}
<a class="back" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">فتح الفيديو الأصلي على YouTube ↗</a>
<div class="nav">{prev_html}{next_html}</div><a class="back" href="/playlists/{pid}">العودة إلى جميع دروس القائمة ←</a>
<p class="video-description-note">{desc}</p>
</main><script>
document.querySelectorAll(".player-facade").forEach((button) => {{
  button.addEventListener("click", () => {{
    const iframe = document.createElement("iframe");
    iframe.src = "https://www.youtube-nocookie.com/embed/" +
      encodeURIComponent(button.getAttribute("data-video-id")) + "?autoplay=1";
    iframe.title = button.getAttribute("data-video-title") || "YouTube video";
    iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    iframe.referrerPolicy = "strict-origin-when-cross-origin";
    iframe.allowFullscreen = true;
    button.replaceWith(iframe);
  }});
}});
</script></body></html>"""

def playlist_html(pl, videos):
    pid = pl["id"]
    title = escape(pl["title"])
    desc_text = shorten(lesson_text(pl.get("description", "")) or "سلسلة دروس فيديو من قناة TOEFL by Cartoon.", 420)
    desc = escape(desc_text)
    cards = []
    for i, v in enumerate(videos):
        vid, vtitle = escape(v["id"], quote=True), escape(v["title"])
        vdesc = escape(shorten(lesson_text(v["description"]) or "افتح صفحة الدرس لمشاهدة الفيديو ومراجعته.", 180))
        cards.append(f'<article><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="{vtitle}" loading="lazy"><div><span>الدرس {i+1}</span><h2>{vtitle}</h2><p>{vdesc}</p><a href="/playlists/{pid}/{vid}">افتح صفحة الدرس ←</a></div></article>')
    schema = {"@context":"https://schema.org","@type":"ItemList","name":pl["title"],"description":desc_text,
              "numberOfItems":len(videos),"itemListElement":[{"@type":"ListItem","position":i+1,"url":f"{SITE}/playlists/{pid}/{v['id']}","name":v["title"]} for i,v in enumerate(videos)]}
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow"><meta name="description" content="{escape(shorten(lesson_text(pl.get("description", "")) or pl["title"], 155), quote=True)}">
<link rel="canonical" href="{SITE}/playlists/{pid}"><title>{title} | دروس TOEFL by Cartoon</title><script type="application/ld+json">{schema_json}</script>
<style>
:root{{--n:#101d3a;--g:#ffc928;--c:#fffdf7;--m:#68738a;--l:#e8ebf2}}*{{box-sizing:border-box}}body{{margin:0;background:var(--c);color:#18233b;font:16px/1.7 Arial,Tahoma,sans-serif}}
header{{background:var(--n);padding:18px 5%}}header a{{color:white;text-decoration:none;font-weight:900}}header b{{color:var(--g)}}main{{width:min(1050px,92%);margin:38px auto 65px}}
a{{color:#916500;text-decoration:none;font-weight:900}}h1{{color:var(--n);font-size:clamp(30px,5vw,46px)}}.intro{{color:var(--m);max-width:800px}}
.count{{display:inline-block;background:#fff1bd;color:#725100;border-radius:25px;padding:5px 12px;font-weight:900;font-size:13px}}
.list{{display:grid;gap:14px;margin-top:25px}}article{{display:grid;grid-template-columns:230px 1fr;gap:18px;background:white;border:1px solid var(--l);border-radius:16px;padding:13px;align-items:center}}
article img{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px}}article span{{color:#a67500;font-size:12px;font-weight:900}}h2{{color:var(--n);font-size:19px;margin:4px 0}}article p{{color:var(--m);font-size:13px;margin:5px 0 9px}}
@media(max-width:650px){{article{{grid-template-columns:1fr}}}}
</style></head><body><header><a href="/">TOEFL <b>by Cartoon</b></a></header><main>
<a href="/playlists/index">← جميع قوائم التشغيل</a><h1>{title}</h1><p class="intro">{desc}</p><span class="count">{len(videos)} درسًا في هذه القائمة</span>
<p><a href="https://www.youtube.com/playlist?list={pid}" target="_blank" rel="noopener">مشاهدة القائمة على YouTube ↗</a></p>
<div class="list">{''.join(cards) if cards else '<p>لا توجد فيديوهات متاحة في هذه القائمة.</p>'}</div></main></body></html>"""

def index_html(collection):
    cards = []
    schema_items = []
    for position, (pl, videos) in enumerate(collection, start=1):
        pid, title = escape(pl["id"], quote=True), escape(pl["title"])
        desc = escape(shorten(lesson_text(pl.get("description", "")) or "سلسلة دروس تعليمية.", 220))
        cards.append(f'<article class="playlist-card"><div class="icon">▶</div><span class="tag">قائمة تشغيل · {len(videos)} درسًا</span><h2>{title}</h2><p>{desc}</p><a href="/playlists/{pid}">استكشف الدروس ←</a></article>')
        schema_items.append({
            "@type": "ListItem",
            "position": position,
            "name": pl["title"],
            "url": f"{SITE}/playlists/{pl['id']}",
        })
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE},
                    {"@type": "ListItem", "position": 2, "name": "قوائم التشغيل والدروس", "item": f"{SITE}/playlists/index"},
                ],
            },
            {
                "@type": "ItemList",
                "name": "قوائم تشغيل TOEFL by Cartoon",
                "description": "قوائم تعليمية مرتبة لتعلم الإنجليزية والاستعداد لاختبار TOEFL.",
                "numberOfItems": len(collection),
                "itemListElement": schema_items,
            },
        ],
    }
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow"><meta name="description" content="قوائم تشغيل TOEFL by Cartoon مرتبة حسب الموضوع، مع صفحات مستقلة للدروس وروابط إلى دليل اختبار TOEFL 2027 والتدريبات المجانية.">
<link rel="canonical" href="{SITE}/playlists/index"><title>قوائم تشغيل TOEFL والدروس المجانية | TOEFL by Cartoon</title>
<script type="application/ld+json">{schema_json}</script>
<style>:root{{--n:#101d3a;--g:#ffc928;--c:#fffdf7;--m:#68738a;--l:#e8ebf2;--soft:#fff8df}}*{{box-sizing:border-box}}body{{margin:0;background:var(--c);color:#18233b;font:16px/1.7 Arial,Tahoma,sans-serif}}header{{background:var(--n);padding:18px 5%}}header a{{color:white;text-decoration:none;font-weight:900}}header b{{color:var(--g)}}main{{width:min(1100px,92%);margin:42px auto 70px}}h1{{color:var(--n);font-size:clamp(32px,5vw,48px);line-height:1.2}}h2{{color:var(--n);font-size:21px;line-height:1.35}}h3{{color:var(--n);font-size:18px;line-height:1.35;margin:8px 0}}.intro{{color:var(--m);max-width:780px}}.start-panel{{background:var(--soft);border:1px solid #f0dfaa;border-radius:20px;padding:22px;margin:26px 0 34px}}.start-panel>p{{color:var(--m);max-width:800px}}.start-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:18px}}.start-card{{background:white;border:1px solid var(--l);border-radius:15px;padding:18px}}.step{{font-size:12px;color:#8a6500;font-weight:900;letter-spacing:.04em}}.start-card p{{color:var(--m);font-size:14px;min-height:48px}}.start-card a{{color:#805800;font-weight:900;text-decoration:none}}.start-card a:focus-visible,.playlist-card a:focus-visible{{outline:3px solid var(--n);outline-offset:4px;border-radius:4px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin-top:22px}}article.playlist-card{{background:white;border:1px solid var(--l);border-radius:17px;padding:22px}}.icon{{width:48px;height:48px;display:grid;place-items:center;border-radius:14px;background:#fff1bd;font-size:23px}}.tag{{display:inline-block;margin-top:15px;padding:4px 10px;border-radius:20px;background:#f0f2f7;color:#43506a;font-size:11px;font-weight:900}}article p{{color:var(--m);font-size:14px}}article a{{color:#916500;font-weight:900;text-decoration:none}}@media(max-width:520px){{main{{margin-top:28px}}.start-panel{{padding:16px}}.start-card p{{min-height:0}}}}</style>
</head><body><header><a href="/">TOEFL <b>by Cartoon</b></a></header><main><h1>قوائم التشغيل والدروس</h1>
<p class="intro">اختر مسارًا تعليميًا، ثم افتح صفحة كل درس لمشاهدة الفيديو ومراجعته. ستجد ترتيب الدروس وروابط الانتقال بين الدرس السابق والتالي.</p>
<section class="start-panel" aria-labelledby="toefl-start-heading">
<h2 id="toefl-start-heading">ابدأ من هنا إذا كنت تستعد لاختبار TOEFL</h2>
<p>افهم شكل الاختبار الحالي، ثم اختر المهارة التي تريد تطويرها، وانتقل إلى التدريبات المجانية.</p>
<div class="start-grid">
<article class="start-card"><span class="step">01 · افهم الاختبار</span><h3>دليل TOEFL iBT 2027</h3><p>تعرّف إلى مهام القراءة والاستماع والكتابة والتحدث في الصيغة الحالية.</p><a href="/toefl-format-2027">اقرأ دليل الصيغة الحالية ←</a></article>
<article class="start-card"><span class="step">02 · اختر المهارة</span><h3>مركز تدريبات TOEFL</h3><p>انتقل إلى أدلة المهارات الأربع والتدريبات التفاعلية المجانية.</p><a href="/toefl-practice">افتح مركز التدريب ←</a></article>
<article class="start-card"><span class="step">03 · ابدأ بالتطبيق</span><h3>دليل مهارة القراءة</h3><p>تعرّف إلى مهام القراءة واستراتيجيات الحل، ثم جرّب التدريبات.</p><a href="/toefl/reading">افتح دليل القراءة ←</a></article>
</div>
</section>
<div class="grid">{''.join(cards)}</div></main></body></html>"""

def homepage_playlists_section(collection):
    cards = []
    for pl, videos in collection:
        pid = escape(pl["id"], quote=True)
        title = escape(pl["title"])
        desc = escape(shorten(lesson_text(pl.get("description", "")) or "سلسلة دروس تعليمية من قناة TOEFL by Cartoon.", 180))
        count = len(videos)
        thumb = f"https://i.ytimg.com/vi/{videos[0]['id']}/mqdefault.jpg" if videos else ""
        image = f'<img class="playlist-cover" src="{thumb}" alt="{title}" loading="lazy">' if thumb else '<div class="course-icon">▶️</div>'
        cards.append(
            f'<article class="course playlist-card">{image}'
            f'<span class="resource-tag" data-en="Playlist · {count} lessons" data-ar="قائمة تشغيل · {count} درسًا">قائمة تشغيل · {count} درسًا</span>'
            f'<h3>{title}</h3><p>{desc}</p>'
            f'<a href="/playlists/{pid}" data-en="Explore the lessons →" data-ar="استكشف الدروس وافتح القائمة ←">استكشف الدروس وافتح القائمة ←</a></article>'
        )
    if not cards:
        cards = ['<article class="course"><div class="course-icon">▶️</div><h3>قوائم التشغيل</h3><p>ستظهر قوائم التشغيل هنا بعد مزامنة القناة.</p><a href="/playlists/index">عرض جميع القوائم ←</a></article>']
    return '<div class="grid" id="home-playlist-grid">' + ''.join(cards) + '</div>'

def update_homepage_playlists(collection):
    path = ROOT / "index.html"
    html = path.read_text(encoding="utf-8")
    start_marker = "<!-- PLAYLISTS_HOME_START -->"
    end_marker = "<!-- PLAYLISTS_HOME_END -->"
    first = html.find(start_marker)
    last = html.find(end_marker, first + len(start_marker)) if first >= 0 else -1
    if first < 0 or last < 0:
        raise RuntimeError("Homepage playlist section markers are missing; refusing to overwrite index.html.")
    section = f"""<!-- PLAYLISTS_HOME_START -->
<section class="section alt" id="playlists-home"><div class="wrap">
<div class="section-head">
<span class="kicker" data-en="LEARN BY PLAYLIST" data-ar="تعلّم من خلال قوائم التشغيل">LEARN BY PLAYLIST</span>
<h2 data-en="Explore our video playlists" data-ar="اكتشف قوائم تشغيل الفيديو">Explore our video playlists</h2>
<p data-en="Choose a playlist and follow its lessons in order. Every video has its own learning page." data-ar="اختر قائمة تشغيل وتابع دروسها بالترتيب. لكل فيديو صفحة درس مستقلة.">Choose a playlist and follow its lessons in order. Every video has its own learning page.</p>
</div>
{homepage_playlists_section(collection)}
<div style="text-align:center;margin-top:26px"><a class="btn dark" href="/playlists/index" data-en="View all playlists ↗" data-ar="عرض جميع قوائم التشغيل ↗">View all playlists ↗</a></div>
</div></section>
<!-- PLAYLISTS_HOME_END -->"""
    after = last + len(end_marker)
    html = html[:first] + section + html[after:]
    path.write_text(html, encoding="utf-8")

def update_sitemap():
    routes = []
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts or page.name == "404.html" or page.name.startswith("google"):
            continue
        rel = page.relative_to(ROOT).as_posix()
        routes.append("/" if rel == "index.html" else "/" + rel[:-5])
    path = ROOT / "sitemap.xml"
    old = {}
    if path.exists():
        try:
            for node in ET.parse(path).getroot():
                loc = next((x.text for x in node if x.tag.endswith("loc")), None)
                if loc:
                    old[loc] = node
        except ET.ParseError:
            pass
    lines = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route in routes:
        loc = SITE + route
        freq = "weekly" if route.startswith("/playlists") or route.startswith("/videos") else "monthly"
        priority = "0.9" if route.count("/") >= 3 else "0.8"
        lines.append(f"  <url><loc>{escape(loc)}</loc><changefreq>{freq}</changefreq><priority>{priority}</priority></url>")
    lines.append("</urlset>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if key:
        raw = channel_playlists(key)
        if not raw:
            raise RuntimeError("No public playlists found. Existing playlist pages were not overwritten.")
        collection = []
        for item in raw:
            pid = item.get("id", "")
            if not re.fullmatch(r"[A-Za-z0-9_-]+", pid):
                continue
            sn = item.get("snippet", {})
            pl = {"id":pid,"title":sn.get("title") or "TOEFL by Cartoon playlist","description":clean(sn.get("description", ""))}
            videos = playlist_videos(pid, key)
            collection.append((pl, videos))
    else:
        print("::warning title=Partial playlist sync::YOUTUBE_API_KEY is not set. Only the configured fallback playlist and the latest entries available in its RSS feed can be synchronized. Add the repository secret YOUTUBE_API_KEY to import all public channel playlists and their complete video lists.")
        print("YOUTUBE_API_KEY is not set. Syncing the known public playlist through its YouTube RSS feed.")
        pid = "PLUO3XJeSCxCo"
        pl = {"id":pid,"title":"قائمة دروس TOEFL by Cartoon","description":"مجموعة دروس فيديو من قناة TOEFL by Cartoon. افتح كل درس لمشاهدة الفيديو ومراجعته."}
        videos = known_playlist_feed(pid)
        if not videos:
            raise RuntimeError("The public playlist RSS feed returned no videos; existing playlist pages were preserved.")
        collection = [(pl, videos)]

    for pl, videos in collection:
        (OUT / f'{pl["id"]}.html').write_text(playlist_html(pl, videos), encoding="utf-8")
        lesson_dir = OUT / pl["id"]
        lesson_dir.mkdir(exist_ok=True)
        for pos, video in enumerate(videos):
            (lesson_dir / f'{video["id"]}.html').write_text(lesson_html(pl, video, pos, videos), encoding="utf-8")
    (OUT / "index.html").write_text(index_html(collection), encoding="utf-8")
    update_homepage_playlists(collection)
    update_sitemap()
    print(f"Published {len(collection)} playlist hubs and {sum(len(v) for _,v in collection)} individual playlist lesson pages.")


if __name__ == "__main__":
    main()
