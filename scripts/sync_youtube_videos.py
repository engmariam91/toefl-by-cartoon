#!/usr/bin/env python3
"""Generate static watch pages for videos in the TOEFL by Cartoon YouTube RSS feed."""
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CHANNEL_ID = "UCmrglCywdwGV5xMyDAjrtzg"
SITE = "https://toefl-by-cartoon.pages.dev"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
VIDEO_DIR = ROOT / "videos"
VIDEO_DIR.mkdir(exist_ok=True)

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}

def text_of(node, path):
    found = node.find(path, NS)
    return (found.text or "").strip() if found is not None else ""

def clean_description(value):
    """Remove markup and hashtag noise before using a YouTube description on-site."""
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = re.sub(r"(?<!\w)#[\w\u0600-\u06FF]+", " ", value)
    value = re.sub(r"\s+", " ", value)
    return re.sub(r"^[\s.,;:|•-]+|[\s.,;:|•-]+$", "", value)

def seo_title(value, suffix=" | TOEFL"):
    value = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "", value or "")
    value = re.sub(r"\s+#\w+", "", value)
    value = re.sub(r"\s*[|•·].*$", "", value)
    value = re.sub(r"\s+", " ", value).strip(" -|")
    limit = max(24, 58 - len(suffix))
    if len(value) > limit:
        value = value[:limit].rsplit(" ", 1)[0] or value[:limit]
    return (value + suffix).strip()

def video_meta_description(video):
    title = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "", video.get("title", "") or "")
    title = re.sub(r"\s+#\w+", "", title)
    title = re.sub(r"\s+", " ", title).strip(" -|")
    if len(title) > 68:
        title = title[:68].rsplit(" ", 1)[0] or title[:68]
    description = f"شاهد درس {title} على قناة TOEFL by Cartoon لتعلم الإنجليزية."
    detail = clean_description(video.get("description", ""))
    if detail:
        first_sentence = re.split(r"(?<=[.!?؟])\s+", detail, maxsplit=1)[0].strip()
        if first_sentence and len(description) + len(first_sentence) + 1 <= 155:
            description = f"{description} {first_sentence}"
    return description[:155]

def fetch_feed():
    request = urllib.request.Request(FEED, headers={"User-Agent": "TOEFLbyCartoonSiteBot/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return ET.fromstring(response.read())


def editorial_article(video):
    """Create a useful Arabic study article grounded in the video's title and description."""
    title = video.get("title", "")
    raw = video.get("description", "")
    plain = clean_description(raw)
    # Classify from the actual video title, not its mixed description/hashtag block.
    # A description can contain unrelated tags that belong to other videos or topics.
    low = title.lower()
    def matches(*terms):
        return any(re.search(rf"(?<!\w){re.escape(term)}(?!\w)", low) for term in terms)
    safe_title = escape(title)
    safe_desc = escape(plain[:900]) if plain else ""
    english_terms = re.findall(r"\b[A-Za-z][A-Za-z'-]{3,}\b", title + " " + plain)
    ignored = {"learn", "english", "video", "shorts", "toefl", "cartoon", "practice", "lesson", "with", "from", "your", "what", "does", "mean", "meaning", "how", "use", "using", "daily", "every", "common", "mistakes"}
    term = next((x for x in english_terms if x.lower() not in ignored), "the key expression")
    safe_term = escape(term)
    if matches("speaking", "التحدث", "shadowing", "listen and repeat"):
        intro = "يركّز هذا الدرس على تطوير التحدث باللغة الإنجليزية، وهي مهارة تحتاج إلى وضوح الفكرة وسرعة استدعاء الكلمات والتحكم في النطق، لا إلى حفظ إجابات طويلة."
        sections = [
          ("ما المهارة التي تتدرب عليها؟", "استمع إلى النموذج أولًا لفهم المعنى والإيقاع. بعد ذلك أعد الجملة بصوت مسموع، مع الانتباه إلى نبر الكلمات المهمة وربط الكلمات المتتابعة. في تدريب Shadowing حاول تقليد المتحدث بعده مباشرة مع الحفاظ على المعنى، لا مجرد تكرار الأصوات."),
          ("طريقة تطبيق عملية", "قسّم الجملة الطويلة إلى وحدات قصيرة. استمع إلى كل وحدة، ثم كررها دون قراءة، وبعدها قارن تسجيلك بالنموذج. سجّل الكلمات التي أسقطتها أو نطقتها بوضوح أقل، وأعد المحاولة."),
          ("تدريب ذاتي", "اختر جملة من الفيديو، واستمع إليها مرة للفهم ومرة لملاحظة النطق، ثم كررها ثلاث مرات. في المحاولة الأخيرة سجّل صوتك وقيّم وضوح الكلمات والإيقاع والثبات.")
        ]
        keywords = "TOEFL Speaking، التحدث في التوفل، Shadowing، Listen and Repeat، تحسين النطق والطلاقة"
    elif matches("listening", "الاستماع", "محادثة", "conversation", "listen"):
        intro = "يساعدك هذا الدرس على تنمية الاستماع باللغة الإنجليزية وفهم المعنى من السياق. لا تجعل هدفك ترجمة كل كلمة؛ ركّز أولًا على الفكرة العامة، ثم التفاصيل التي تجيب عن السؤال."
        sections = [
          ("كيف تتدرب على الاستماع؟", "استمع إلى المقطع كاملًا دون إيقافه لتحديد موضوع المحادثة والمتحدثين والغرض منها. في المرة الثانية دوّن الكلمات المفتاحية، مثل المكان والوقت والمشكلة والاقتراحات."),
          ("استراتيجية فهم المحادثة", "انتبه إلى عبارات الطلب والتوضيح والاتفاق والاختلاف. قد تتغير الإجابة الصحيحة بسبب كلمة صغيرة مثل but أو actually أو instead؛ لذلك استمع إلى العلاقة بين الجمل لا إلى الكلمات منفردة."),
          ("اختبر فهمك", "بعد المشاهدة، لخّص المحادثة في جملة واحدة، ثم اكتب ثلاث معلومات سمعتها. أعد الاستماع وتحقق من التفاصيل التي فاتتك، ثم حاول الإجابة دون الرجوع إلى النص.")
        ]
        keywords = "English Listening Practice، محادثة إنجليزية، TOEFL Listening، الاستماع باللغة الإنجليزية"
    elif matches("معنى", "كلمة", "vocabulary", "hypothesis", "arbitrary", "ambiguous", "predominant", "conventional", "undoubtedly", "deep in thought", "meaning of"):
        definitions = {
          "hypothesis": "فرضية أو تفسير مبدئي يحتاج إلى اختبار بالأدلة",
          "arbitrary": "اعتباطي أو تعسفي؛ قرار لا يستند إلى قاعدة واضحة أو سبب موضوعي",
          "ambiguous": "غامض أو ملتبس؛ يمكن فهمه بأكثر من طريقة",
          "predominant": "سائد أو غالب؛ الأكثر انتشارًا أو تأثيرًا ضمن مجموعة",
          "conventional": "تقليدي أو متعارف عليه؛ يتبع الأساليب أو الأعراف الشائعة",
          "undoubtedly": "بلا شك أو دون أدنى شك؛ تُستخدم للتأكيد على درجة عالية من اليقين",
          "deep in thought": "مستغرق في التفكير أو منشغل بالتفكير بعمق"
        }
        key = next((k for k in definitions if k in low), term.lower())
        meaning = definitions.get(key, "راجع معنى التعبير وطريقة استخدامه في سياق الفيديو، ولا تعتمد على الترجمة الحرفية وحدها.")
        intro = f"يتناول هذا الدرس مفردة أو تعبيرًا إنجليزيًا هو <strong>{escape(key)}</strong>. تعلّم الكلمة لا يكتمل بمعرفة ترجمتها فقط؛ بل تحتاج إلى فهم دلالتها، وطريقة نطقها، والمواقف التي تلائم استخدامها."
        sections = [
          ("معنى الكلمة واستخدامها", f"<strong>{escape(key)}</strong>: {escape(meaning)}. اقرأ وصف الفيديو والأمثلة الواردة فيه لتلاحظ كيف يحدد السياق المعنى المقصود، خاصة عندما يكون للكلمة أكثر من ترجمة عربية محتملة."),
          ("كيف تثبّت المفردة في ذاكرتك؟", "اربط الكلمة بموقف واضح، ثم تعلّم كلمة قريبة منها وكلمة مضادة إن أمكن. لاحظ نوعها في الجملة: هل هي اسم أم فعل أم صفة أم ظرف؟ فمعرفة وظيفة الكلمة تساعدك على وضعها في مكانها الصحيح."),
          ("تدريب تطبيقي", f"اكتب جملة إنجليزية جديدة تستخدم فيها <strong>{escape(key)}</strong>، ثم اكتب معناها بالعربية. بعد ذلك اقرأ الجملة بصوت مرتفع، وارجع إلى الفيديو لمراجعة النطق والسياق والأمثلة.")
        ]
        keywords = f"معنى {key} بالعربي، English Vocabulary، مفردات إنجليزية، تعلم كلمات إنجليزية، TOEFL Vocabulary"
    elif matches("pronunciation", "النطق", "pronounce", "accent"):
        intro = "النطق الواضح لا يعني تقليد لهجة بعينها؛ بل يعني أن يستطيع المستمع فهم كلماتك بسهولة. يساعدك هذا الدرس على ملاحظة الأصوات ومواقع النبر والإيقاع في الإنجليزية."
        sections = [
          ("ما الذي يجب ملاحظته؟", "استمع إلى الكلمة أو العبارة كاملة، ثم حدّد المقطع الذي يحمل النبر. لاحظ الأصوات المتشابهة التي قد يخلط بينها المتعلمون، ولا تعتمد على تهجئة الكلمة وحدها لأن العلاقة بين الحروف والأصوات في الإنجليزية ليست ثابتة دائمًا."),
          ("تدريب النطق", "استمع، ثم كرر ببطء، ثم أعد النطق بالسرعة الطبيعية. سجّل صوتك وقارن وضوح الصوت والنبر بالنموذج. كرر التدريب داخل جملة حتى تتعلم النطق والاستخدام معًا."),
          ("تطبيق", "اكتب جملة قصيرة تحتوي على الكلمة، واقرأها بصوت مرتفع مرتين. اجعل النبر على الكلمة التي تحمل المعنى الأساسي بدلًا من نطق كل الكلمات بالقوة نفسها.")
        ]
        keywords = "English Pronunciation، نطق الكلمات الإنجليزية، تحسين النطق، تعلم الإنجليزية"
    elif matches("less", "fewer"):
        intro = "من الأخطاء الشائعة الخلط بين Less و Fewer. الاختيار يعتمد على نوع الاسم الذي تتحدث عنه: هل يمكن عدّه بوحدات منفصلة أم نتعامل معه بوصفه كمية؟"
        sections = [
          ("القاعدة: Less أم Fewer؟", "<strong>Fewer</strong> تُستخدم غالبًا مع الأسماء المعدودة في الجمع: fewer students, fewer mistakes, fewer cars. أما <strong>Less</strong> فتُستخدم مع الأسماء غير المعدودة: less water, less time, less information."),
          ("أمثلة توضح الفرق", "There are fewer people in the room today. = يوجد عدد أقل من الأشخاص في الغرفة اليوم.<br>We have less time than yesterday. = لدينا وقت أقل من الأمس.<br>She makes fewer mistakes now. = أصبحت ترتكب أخطاء أقل."),
          ("اختبر نفسك", "اختر الكلمة المناسبة: 1) ___ sugar 2) ___ books 3) ___ traffic. الإجابات: less sugar، fewer books، less traffic. اسأل نفسك دائمًا: هل الاسم معدود في هذا السياق؟")
        ]
        keywords = "الفرق بين Less و Fewer، قواعد اللغة الإنجليزية، countable and uncountable nouns"
    elif matches("gerund", "infinitive", "stop smoking", "stop to smoke", "stop doing", "stop to do", "verb + ing", "verb + to"):
        intro = "يختلف معنى بعض الأفعال الإنجليزية بحسب ما يأتي بعدها: صيغة الفعل المنتهية بـ -ing (Gerund)، أم to + المصدر (Infinitive). لذلك لا يكفي حفظ شكل الفعل؛ يجب الانتباه إلى المعنى."
        sections = [
          ("Gerund و Infinitive", "Gerund هو الفعل الذي ينتهي بـ -ing ويعمل هنا كاسم، مثل reading. أما Infinitive فهو to متبوعة بالفعل في صورته الأساسية، مثل to read. بعض الأفعال تقبل الصيغتين بمعنى مختلف."),
          ("مثال مهم: Stop", "<strong>I stopped smoking.</strong> تعني: توقفت عن التدخين. أما <strong>I stopped to smoke.</strong> فتعني: توقفت عن فعل كنت أقوم به لكي أدخن. تغيّر المعنى لأن smoking يصف النشاط الذي انتهى، بينما to smoke يوضح الغرض من التوقف."),
          ("تدريب سريع", "قارن بين الجملتين، ثم اكتب مثالًا من عندك باستخدام remember أو try. لا تحفظ قائمة الأفعال فقط؛ احفظ مثالًا يوضح المعنى في سياقه.")
        ]
        keywords = "Gerund and Infinitive، الفرق بين ING و TO، قواعد اللغة الإنجليزية، Stop doing و Stop to do"
    elif matches("grammar", "قواعد", "mistake", "خطأ", "passive", "مبني للمجهول"):
        intro = "يعالج هذا الدرس نقطة من قواعد اللغة الإنجليزية قد تبدو صغيرة، لكنها تؤثر في دقة الجملة وطبيعتها. لفهم القاعدة جيدًا، اربط شكل التركيب بالمعنى الذي تريد التعبير عنه."
        sections = [
          ("فهم القاعدة في السياق", "ابدأ بتحديد الفعل والعناصر المرتبطة به، ثم لاحظ الصيغة التي يتطلبها التركيب. لا تعتمد على الترجمة الحرفية من العربية؛ فبعض التراكيب الإنجليزية لها نمط ثابت يختلف عن ترتيب الكلمات في العربية."),
          ("كيف تتجنب الخطأ؟", "اقرأ الجملة كاملة، وحدد ما إذا كان المقصود زمنًا أو شرطًا أو مبنيًا للمجهول أو علاقة بين فعلين. بعد ذلك راجع المثال الصحيح، ثم أنشئ جملة جديدة تحاكي النمط نفسه."),
          ("تطبيق", "اكتب جملتين: الأولى تستخدم القاعدة كما وردت في الدرس، والثانية تغيّر الفاعل أو الزمن مع الحفاظ على صحة التركيب. اقرأهما بصوت مرتفع للتأكد من وضوح المعنى.")
        ]
        keywords = "English Grammar، قواعد اللغة الإنجليزية، أخطاء شائعة في الإنجليزية، تعلم الإنجليزية"
    else:
        intro = "يقدم هذا الدرس نقطة محددة من تعلم الإنجليزية من خلال مثال مرئي وسياق يساعدك على ربط التعبير بالمعنى. اقرأ الفكرة، ثم شاهد الفيديو ولاحظ كيف يظهر الاستخدام داخل الموقف."
        sections = [
          ("الفكرة الأساسية", f"موضوع هذا الدرس هو <strong>{safe_title}</strong>. اقرأ وصف الفيديو التالي باعتباره سياقًا للدرس، ثم شاهد الشرح لتحديد المعنى أو المهارة التي يركز عليها: {safe_desc or 'لا يتوفر وصف تفصيلي منشور لهذا الفيديو.'}"),
          ("كيف تتعلم من المثال؟", "دوّن التعبير أو الكلمة الأساسية، وحدد معناها من السياق، ثم لاحظ الكلمات التي تأتي قبلها وبعدها. حاول ألا تحفظ ترجمة منفصلة؛ اربط الكلمة بجملة وموقف واقعي."),
          ("تطبيق عملي", f"اكتب جملة جديدة تستخدم فيها الفكرة أو التعبير المرتبط بدرس «{safe_title}». اقرأ الجملة بصوت مرتفع، ثم راجع الفيديو للتأكد من أنك استخدمت التعبير في السياق المناسب.")
        ]
        keywords = "تعلم الإنجليزية، مفردات إنجليزية، English Vocabulary، English Practice"
    rows = "".join(f"<h2>{h}</h2><p>{p}</p>" for h,p in sections)
    return f"""<article class="lesson-article">
<p class="article-lead">{intro}</p>
{rows}
<div class="lesson-takeaway"><strong>خلاصة الدرس:</strong> شاهد الفيديو بتركيز، استخرج مثالًا واحدًا على الأقل، ثم أنشئ مثالًا جديدًا من عندك. التعلم النشط والمراجعة بصوت مسموع يساعدان على تثبيت ما تتعلمه.</div>
<p class="article-keywords"><strong>موضوعات مرتبطة:</strong> {escape(keywords)}</p>
</article>"""


def video_page(video):
    vid = escape(video["id"], quote=True)
    title = escape(video["title"])
    search_title = escape(seo_title(video["title"]))
    meta_description = escape(video_meta_description(video), quote=True)
    plain_description = clean_description(video.get("description", ""))
    description = escape(plain_description)
    published = escape(video["published"])
    canonical = f"{SITE}/videos/{vid}"
    thumbnail = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    schema = {
        "@context": "https://schema.org",
        "@type": "VideoObject",
        "name": video["title"],
        "description": (plain_description[:500] or video_meta_description(video)),
        "thumbnailUrl": [thumbnail],
        "uploadDate": video["published"],
        "embedUrl": f"https://www.youtube.com/embed/{vid}",
        "contentUrl": f"https://www.youtube.com/watch?v={vid}",
        "publisher": {
            "@type": "Organization",
            "name": "TOEFL by Cartoon",
            "url": SITE
        }
    }
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    display_description = description or (
        "شاهد هذا الدرس من قناة TOEFL by Cartoon لتعلم الإنجليزية والاستعداد لاختبار TOEFL "
        "من خلال الشرح المرئي والأمثلة العملية."
    )
    article = editorial_article(video)
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="description" content="{meta_description}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="video.other">
<meta property="og:site_name" content="TOEFL by Cartoon">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta_description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{thumbnail}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{meta_description}">
<meta name="twitter:image" content="{thumbnail}">
<title>{search_title}</title>
<script type="application/ld+json">{schema_json}</script>
<style>
:root{{--navy:#101d3a;--gold:#ffc928;--cream:#fffdf7;--ink:#18233b;--muted:#68738a;--line:#e8ebf2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--cream);color:var(--ink);font-family:Arial,Tahoma,sans-serif;line-height:1.8}}
header{{background:var(--navy);padding:18px 5%;display:flex;justify-content:space-between;align-items:center;gap:16px;color:white}}
.brand{{font-weight:900;font-size:20px;color:white;text-decoration:none}}.brand span{{color:var(--gold)}}
header a:last-child{{color:var(--gold);font-weight:700;text-decoration:none}}
.brand{{display:flex;align-items:center;gap:10px}}.brand::before{{content:"";width:48px;height:48px;display:inline-block;background:url('/assets/toefl-by-cartoon-logo.svg') center/contain no-repeat;border-radius:50%}}
.lesson-article{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:clamp(20px,4vw,34px);margin:24px 0;box-shadow:0 12px 32px #101d3a0a}}
.lesson-article h2{{color:var(--navy);font-size:21px;margin:25px 0 8px}}.lesson-article p{{color:#46536b;margin:8px 0 14px}}
.lesson-article .article-lead{{font-size:18px;color:var(--ink);font-weight:700}}
.lesson-takeaway{{background:#fff7d8;border-right:4px solid var(--gold);padding:16px;border-radius:10px;margin:22px 0}}
.article-keywords{{font-size:13px;color:var(--muted)!important}}
main{{width:min(900px,92%);margin:38px auto 60px}}.crumb{{font-size:14px;color:var(--muted);margin-bottom:18px}}
h1{{color:var(--navy);font-size:clamp(26px,5vw,42px);line-height:1.35;margin:12px 0 22px}}
.player{{aspect-ratio:16/9;background:#080f20;border-radius:18px;overflow:hidden;box-shadow:0 16px 40px #101d3a22}}
.player iframe{{width:100%;height:100%;border:0}}.description{{background:white;border:1px solid var(--line);border-radius:16px;padding:22px;margin:22px 0;white-space:pre-wrap}}
.meta{{color:var(--muted);font-size:14px}}.video-description-note{{color:#a0a7b4;font-size:12px;line-height:1.6;margin:26px 0 8px}}.actions{{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}}
.btn{{display:inline-block;padding:11px 17px;border-radius:10px;background:var(--gold);color:var(--navy);font-weight:900;text-decoration:none}}
.btn.dark{{background:var(--navy);color:white}}footer{{border-top:1px solid var(--line);padding:24px 5%;text-align:center;color:var(--muted);font-size:13px}}
</style>
</head>
<body>
<header><a class="brand" href="/">TOEFL <span>by Cartoon</span></a><a href="/videos/index">مكتبة الفيديوهات</a></header>
<main>
<div class="crumb"><a href="/">الرئيسية</a> ← <a href="/videos/index">فيديوهات TOEFL by Cartoon</a></div>
<h1>{title}</h1>
<div class="player"><iframe src="https://www.youtube.com/embed/{vid}" title="{title}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<p class="meta">تاريخ النشر على YouTube: <time datetime="{published}">{published[:10]}</time></p>
{article}
<div class="actions"><a class="btn" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">شاهد الفيديو على YouTube ↗</a><a class="btn dark" href="https://www.youtube.com/@TOEFLbyCartoon?sub_confirmation=1" target="_blank" rel="noopener">اشترك في القناة</a></div>
<p class="video-description-note">{display_description}</p>
</main>
<footer>TOEFL by Cartoon · Learn · Practice · Achieve</footer>
</body></html>
"""

def listing_page(videos):
    cards = []
    for v in videos:
        vid = escape(v["id"], quote=True)
        title = escape(v["title"])
        date = escape(v["published"][:10])
        desc = escape((v["description"] or "فيديو تعليمي من قناة TOEFL by Cartoon.")[:230])
        cards.append(
            f'<article><a href="/videos/{vid}"><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" '
            f'alt="{title}" loading="lazy"><h2>{title}</h2></a><time>{date}</time><p>{desc}</p>'
            f'<a class="watch" href="/videos/{vid}">شاهد الدرس ←</a></article>'
        )
    content = "\n".join(cards) or "<p>لم يتم العثور على فيديوهات في خلاصة القناة حتى الآن.</p>"
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow"><meta name="description" content="مكتبة فيديوهات TOEFL by Cartoon لتعلم الإنجليزية والاستعداد لاختبار التوفل.">
<link rel="canonical" href="{SITE}/videos/index"><title>مكتبة الفيديوهات | TOEFL by Cartoon</title>
<style>
:root{{--navy:#101d3a;--gold:#ffc928;--cream:#fffdf7;--ink:#18233b;--muted:#68738a;--line:#e8ebf2}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--cream);color:var(--ink);font-family:Arial,Tahoma,sans-serif;line-height:1.7}}
header{{background:var(--navy);padding:18px 5%;display:flex;justify-content:space-between;color:white}}header a{{color:white;text-decoration:none;font-weight:900}}header span{{color:var(--gold)}}
main{{width:min(1120px,92%);margin:40px auto}}h1{{color:var(--navy);font-size:36px}}.intro{{color:var(--muted);max-width:760px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px;margin-top:28px}}
article{{background:white;border:1px solid var(--line);border-radius:16px;padding:14px;box-shadow:0 8px 28px #101d3a0d}}
article img{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px}}article h2{{font-size:19px;color:var(--navy);line-height:1.4}}article a{{text-decoration:none}}time{{font-size:13px;color:var(--muted)}}article p{{font-size:14px;color:var(--muted)}}.watch{{color:#9a6b00;font-weight:900}}
</style></head><body><header><a href="/">TOEFL <span>by Cartoon</span></a><a href="https://www.youtube.com/@TOEFLbyCartoon">قناة YouTube ↗</a></header>
<main><h1>مكتبة فيديوهات TOEFL by Cartoon</h1><p class="intro">دروس مرئية لتعلم اللغة الإنجليزية والاستعداد لاختبار TOEFL. اختر الفيديو لمشاهدة الدرس وقراءة وصفه.</p>
<div class="grid">{content}</div></main></body></html>"""

def update_sitemap():
    routes = []
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts or page.name == "404.html" or page.name.startswith("google"):
            continue
        rel = page.relative_to(ROOT).as_posix()
        route = "/" if rel == "index.html" else "/" + rel[:-5]
        routes.append(route)
    old = {}
    sitemap_path = ROOT / "sitemap.xml"
    if sitemap_path.exists():
        try:
            root = ET.parse(sitemap_path).getroot()
            for url in root:
                loc = next((x.text for x in url if x.tag.endswith("loc")), None)
                if loc:
                    old[loc] = {
                        "changefreq": next((x.text for x in url if x.tag.endswith("changefreq")), None),
                        "priority": next((x.text for x in url if x.tag.endswith("priority")), None),
                    }
        except ET.ParseError:
            pass
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route in routes:
        loc = SITE + route
        meta = old.get(loc, {})
        freq = meta.get("changefreq") or ("weekly" if route == "/" or route.startswith("/videos") else "monthly")
        priority = meta.get("priority") or ("1.0" if route == "/" else "0.8")
        lines.append(f"  <url><loc>{escape(loc)}</loc><changefreq>{freq}</changefreq><priority>{priority}</priority></url>")
    lines.append("</urlset>")
    sitemap_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def youtube_api_get(endpoint, params, api_key):
    params = dict(params)
    params["key"] = api_key
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "TOEFLbyCartoonSiteBot/1.0"})
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if "error" in payload:
        raise RuntimeError(f"YouTube Data API error: {payload['error'].get('message', 'unknown error')}")
    return payload

def fetch_full_archive(api_key):
    channel = youtube_api_get("channels", {"part": "contentDetails", "id": CHANNEL_ID}, api_key)
    items = channel.get("items", [])
    if not items:
        raise RuntimeError("YouTube Data API could not find the configured channel.")
    uploads_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    video_ids, page_token = [], None
    while True:
        params = {"part": "snippet,contentDetails", "playlistId": uploads_id, "maxResults": 50}
        if page_token:
            params["pageToken"] = page_token
        page = youtube_api_get("playlistItems", params, api_key)
        video_ids.extend(item["contentDetails"]["videoId"] for item in page.get("items", []) if item.get("contentDetails", {}).get("videoId"))
        page_token = page.get("nextPageToken")
        if not page_token:
            break
    videos = []
    for start in range(0, len(video_ids), 50):
        details = youtube_api_get("videos", {"part": "snippet", "id": ",".join(video_ids[start:start + 50]), "maxResults": 50}, api_key)
        for item in details.get("items", []):
            snippet = item.get("snippet", {})
            videos.append({
                "id": item["id"],
                "title": snippet.get("title") or "TOEFL by Cartoon video",
                "description": clean_description(snippet.get("description", "")),
                "published": snippet.get("publishedAt") or datetime.now(timezone.utc).date().isoformat() + "T00:00:00Z",
            })
    if not videos:
        raise RuntimeError("YouTube Data API returned no public video details; refusing to overwrite the current archive.")
    return videos

def fetch_latest_feed():
    root = fetch_feed()
    videos = []
    for entry in root.findall("atom:entry", NS):
        video_id = text_of(entry, "yt:videoId")
        if not video_id:
            continue
        media_group = entry.find("media:group", NS)
        description = ""
        if media_group is not None:
            node = media_group.find("media:description", NS)
            description = clean_description(node.text if node is not None else "")
        published = text_of(entry, "atom:published") or text_of(entry, "atom:updated")
        if not published:
            published = datetime.now(timezone.utc).date().isoformat() + "T00:00:00Z"
        videos.append({"id": video_id, "title": text_of(entry, "atom:title") or "TOEFL by Cartoon video", "description": description, "published": published})
    return videos

def main():
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if api_key:
        print("Importing the complete public channel archive via YouTube Data API.")
        videos = fetch_full_archive(api_key)
    else:
        print("No YOUTUBE_API_KEY configured; using the latest videos from YouTube RSS.")
        videos = fetch_latest_feed()
    if not videos:
        raise RuntimeError("No video entries returned; generated files were not changed.")
    for video in videos:
        (VIDEO_DIR / f'{video["id"]}.html').write_text(video_page(video), encoding="utf-8")
    (VIDEO_DIR / "index.html").write_text(listing_page(videos), encoding="utf-8")
    update_sitemap()
    print(f"Generated or refreshed {len(videos)} video pages.")

if __name__ == "__main__":
    main()
