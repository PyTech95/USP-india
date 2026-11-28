import os
from core import db, now, new_id, hash_password, verify_password, PAGE_PATHS

DRAFT = "Draft placeholder — awaiting approved client copy."

DEFAULT_THEME = {
    "colors": {"background": "#FFFFFF", "surface": "#EDEAE7", "text": "#2B2B2B", "green": "#222222", "terracotta": "#4F4A45", "ochre": "#8C847C"},
    "fonts": {"heading": "Public Sans", "body": "Public Sans", "site": "Helvetica Neue"},
    "spacing": "comfortable", "button_style": "square", "base_size": 18,
}

MAIN_MENU = [
    {"id": "m-home", "label": "Home", "href": "/", "required": True, "children": []},
    {"id": "m-about", "label": "About", "href": "/about", "required": True, "children": []},
    {"id": "m-work", "label": "Our Work", "href": "/our-work", "required": True, "children": [
        {"id": "m-rak", "label": "Rakhigarhi", "href": "/our-work/rakhigarhi", "required": True},
        {"id": "m-the", "label": "Theatre", "href": "/our-work/theatre", "required": True},
        {"id": "m-cra", "label": "Craft & Livelihood", "href": "/our-work/craft-livelihood", "required": True},
        {"id": "m-wor", "label": "Workshops & Learning", "href": "/our-work/workshops-learning", "required": True},
    ]},
    {"id": "m-notes", "label": "Field Notes", "href": "/field-notes", "required": True, "children": []},
    {"id": "m-connect", "label": "Connect", "href": "/connect", "required": True, "children": []},
]

CHECKLIST = [
    "Final colour chart supplied and applied", "Organisation statement approved", "Home page copy approved",
    "About: story, purpose, approach approved", "Team names, biographies and portraits approved",
    "Our Work overview copy approved", "Rakhigarhi copy and sources approved", "Theatre copy approved",
    "Craft & Livelihood classifications confirmed", "Workshops & Learning copy approved",
    "Verified contact details supplied", "Approved social links supplied", "Original photographs uploaded",
    "Photograph permissions recorded", "Process for photographs that may include minors documented",
    "Home hero photograph selected", "Font licences confirmed", "Enquiry email notification provider approved",
    "Search indexing enabled (only after launch approval)", "Public deployment and domain change approved",
]

REGISTER = [
    ("Women weaving under the roof", "Use Original4.jpeg. New8.png is an AI reference only — never public.", "Preserve all eight women including far right; retain roof and both pillars; clean peripheral litter; balance exposure. Candidate for Home or Craft & Livelihood (unconfirmed)."),
    ("Older woman weaving green-and-yellow basket", "Use Original.jpeg. New1.png is an AI reference only.", "Retain softness and expression; background-only adjustments; keep hands, basket, walking stick."),
    ("Woman with two cloth dolls", "Use unmarked original. Version with red arrows = private edit instructions.", "Preserve woman and both dolls; only indicated peripheral distractions via crop/local cleanup."),
    ("Basket collection", "Screenshot source — borders to be removed in display derivative.", "Preserve colours, quantities, irregularities. Low resolution: smaller image module only."),
    ("Blue basket", "Screenshot source — borders to be removed in display derivative.", "Preserve actual colours and irregularities."),
    ("Green basket with mangoes", "Two supplied versions differ in appearance and arrangement — provenance unresolved.", "Client must designate the original. For Craft & Livelihood."),
    ("Reading circle", "Original (to confirm).", "Event title, participants, date and Theatre vs Workshops assignment unconfirmed."),
    ("Papier-mâché bowls, small figures, tall object", "Original (to confirm).", "Group under Papier-mâché when approved. No invented material specs or product names."),
    ("Textile wall hanging", "Original (to confirm).", "Preserve full design, wear, proportions. Large portrait module."),
    ("Carved wooden door", "Two identical uploads — keep one canonical media record; archive both sources.", "Preserve full design and wear. Large portrait module."),
    ("Overgrown brick house", "OWNER PERMISSION REQUIRED — keep Restricted.", "Not public, not in sitemap or social previews. Not a restoration project, USP property, venue or archaeological structure."),
    ("Unmapped WhatsApp placement comments", "Not tied unambiguously to a photograph.", "Record mapping once clarified; do not guess."),
]


def sec(type_, **data):
    return {"id": new_id(), "type": type_, "hidden": False, "data": data}


def img(caption=""):
    return {"media_id": "", "caption": caption}


def work_items():
    return [
        {"title": "Rakhigarhi", "text": DRAFT, "href": "/our-work/rakhigarhi", "image": img()},
        {"title": "Theatre", "text": DRAFT, "href": "/our-work/theatre", "image": img()},
        {"title": "Craft & Livelihood", "text": DRAFT, "href": "/our-work/craft-livelihood", "image": img()},
        {"title": "Workshops & Learning", "text": DRAFT, "href": "/our-work/workshops-learning", "image": img()},
    ]


def p(t=DRAFT):
    return f"<p>{t}</p>"


def page_sections():
    return {
        "home": ("Home", [
            sec("hero", eyebrow="USP India", heading="Urban Suburban Perspectives", intro=DRAFT + " (Short approved statement about USP India.)", image=img(), buttons=[{"label": "Explore Our Work", "href": "/our-work"}, {"label": "Read Field Notes", "href": "/field-notes"}]),
            sec("text", heading="Introduction", body_html=p()),
            sec("related_work", heading="Our Work", intro="", items=work_items()),
            sec("image_text", heading="People and process", body_html=p(DRAFT + " A deeper story combining people and making process will appear here."), image=img(), image_side="left"),
            sec("notes_feed", heading="Recent Field Notes", count=3, category=""),
            sec("contact_invite", heading="Connect with Us", text=DRAFT, button_label="Connect with Us", href="/connect"),
        ]),
        "about": ("About", [
            sec("hero", eyebrow="About", heading="About USP India", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="Our story", body_html=p()),
            sec("text", heading="Purpose", body_html=p()),
            sec("text", heading="Approach", body_html=p()),
            sec("text", heading="Team", body_html=p("Team names, biographies, portraits and affiliations will appear here once approved.")),
            sec("text", heading="Participation and collaboration", body_html=p()),
            sec("contact_invite", heading="Connect with Us", text=DRAFT, button_label="Connect with Us", href="/connect"),
        ]),
        "our-work": ("Our Work", [
            sec("hero", eyebrow="Our Work", heading="Our Work", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="How the four areas relate", body_html=p()),
            sec("related_work", heading="Areas of work", intro="", items=work_items()),
        ]),
        "rakhigarhi": ("Rakhigarhi", [
            sec("hero", eyebrow="Our Work", heading="Rakhigarhi", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="Place and community", body_html=p()),
            sec("text", heading="Historical context", body_html=p(DRAFT + " Researched historical context with cited sources, kept separate from USP's own activities and from personal recollections.")),
            sec("text", heading="USP's activities", body_html=p()),
            sec("text", heading="Local accounts", body_html=p(DRAFT + " Personal recollections, attributed with consent.")),
            sec("notes_feed", heading="Related Field Notes", count=3, category="Rakhigarhi"),
        ]),
        "theatre": ("Theatre", [
            sec("hero", eyebrow="Our Work", heading="Theatre", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="Approach", body_html=p()),
            sec("text", heading="Readings, rehearsals and performances", body_html=p()),
            sec("notes_feed", heading="Related Field Notes", count=3, category="Theatre"),
        ]),
        "craft-livelihood": ("Craft & Livelihood", [
            sec("hero", eyebrow="Our Work", heading="Craft & Livelihood", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="Makers and their work", body_html=p()),
            sec("image_text", heading="Baskets", body_html=p(DRAFT + " (Classification to be confirmed.)"), image=img(), image_side="left"),
            sec("image_text", heading="Cloth dolls", body_html=p(DRAFT + " (Classification to be confirmed.)"), image=img(), image_side="right"),
            sec("image_text", heading="Papier-mâché", body_html=p(DRAFT + " (Classification to be confirmed.)"), image=img(), image_side="left"),
            sec("image_text", heading="Textiles", body_html=p(DRAFT + " (Classification to be confirmed.)"), image=img(), image_side="right"),
            sec("contact_invite", heading="Craft enquiries", text="Questions about craft and makers can be sent through Connect.", button_label="Send a craft enquiry", href="/connect?topic=Craft"),
        ]),
        "workshops-learning": ("Workshops & Learning", [
            sec("hero", eyebrow="Our Work", heading="Workshops & Learning", intro=DRAFT, image=img(), buttons=[]),
            sec("text", heading="Overview", body_html=p()),
            sec("text", heading="Past workshops", body_html=p(DRAFT + " Documented workshop stories will be listed here.")),
            sec("text", heading="Upcoming", body_html=p("No upcoming activities have been announced.")),
            sec("notes_feed", heading="Workshop reflections", count=3, category="Workshops & Learning"),
        ]),
        "field-notes": ("Field Notes", [
            sec("hero", eyebrow="Field Notes", heading="Field Notes", intro="Articles, photo essays, interviews, workshop reflections and resources from USP India.", image=img(), buttons=[]),
        ]),
        "connect": ("Connect", [
            sec("hero", eyebrow="Connect", heading="Connect with Us", intro="Use the form below for general questions, collaboration, craft, theatre, or workshops and learning.", image=img(), buttons=[]),
            sec("contact_form", heading="Send a message", intro=""),
            sec("text", heading="Contact details", body_html=p("Verified contact details will be shown here once supplied.")),
        ]),
    }


DESCRIPTIONS = {
    "home": "USP India (Urban Suburban Perspectives) — community, culture, craft, heritage, theatre and learning.",
    "about": "About USP India — Urban Suburban Perspectives: story, purpose, approach and team.",
    "our-work": "USP India's four areas of work: Rakhigarhi, Theatre, Craft & Livelihood, and Workshops & Learning.",
    "rakhigarhi": "USP India's place-and-community work in Rakhigarhi.",
    "theatre": "Theatre at USP India: readings, rehearsals, performances and workshops.",
    "craft-livelihood": "Craft & Livelihood at USP India: makers, making processes and objects.",
    "workshops-learning": "Workshops & Learning at USP India: documented workshops and resources.",
    "field-notes": "Field Notes from USP India: articles, photo essays, interviews, workshop reflections and resources.",
    "connect": "Contact USP India — Urban Suburban Perspectives.",
}


def default_settings():
    return {
        "key": "site", "site_name": "USP India", "full_name": "Urban Suburban Perspectives", "tagline": "",
        "logo_media_id": "", "favicon_media_id": "", "theme": DEFAULT_THEME,
        "footer_text": "USP India — Urban Suburban Perspectives.",
        "privacy_html": "<p>Messages sent through Connect are stored privately and used only to respond to you. Draft privacy notice — awaiting approved text.</p>",
        "contact": {"email": "", "phone": "", "address": ""}, "social": [],
        "menus": {"main": MAIN_MENU, "footer": []},
        "preview_banner": False, "indexing_enabled": False,
        "default_share_media_id": "",
        "checklist": [{"id": new_id(), "label": c, "done": False} for c in CHECKLIST],
        "taxonomy": {"authors": [{"name": "USP India editorial team (placeholder)", "bio": ""}],
                     "categories": ["Rakhigarhi", "Theatre", "Craft & Livelihood", "Workshops & Learning", "Resources"], "tags": []},
        "email_notifications": {"status": "not_configured", "detail": "No email provider approved yet. Enquiries are stored in the admin only."},
        "updated_at": now(),
    }


SAMPLE_NOTE_BODY = """<p>This entry is a template preview that shows how a Field Note is laid out. It is not a fieldwork story and should be unpublished or replaced once real notes are approved.</p>
<h2>What a Field Note can hold</h2>
<p>One content model supports articles, photo essays, interviews, workshop reflections and resource posts. Each note can carry a standfirst, an identifiable author, published and updated dates, a cover photograph, captions and credits, references and downloadable resources.</p>
<h2>Keeping sources clear</h2>
<p>Observations, quotations, organisational statements and historical references should be written as separate passages, with sources listed under References.</p>"""


# One-time header updates that ship with a release (asked for by the site owner). Each runs once per
# installation, in order (marked in settings.applied_updates); anything changed afterwards in Edit Header is
# kept on later restarts. They run after the content release import at startup (server.py), so a new
# installation gets them too.
HEADER_UPDATES = [
    # 30 Oct 2026: menu bar #F9DCCE, no line and no shadow under the header
    ("2026-10-30-header", {"navBackgroundColor": "#F9DCCE", "borderWidth": "0px", "headerShadow": "none"}),
    # 31 Oct 2026: the thin light grey line under the header is back (full width), still no gap
    ("2026-10-31-header-line", {"borderWidth": "1px", "borderColor": "#e2d5d2"}),
]


async def apply_header_update():
    site = await db.settings.find_one({"key": "site"}, {"_id": 0, "header_styles": 1, "applied_updates": 1})
    if site is None:
        return
    done, styles, new = list(site.get("applied_updates") or []), dict(site.get("header_styles") or {}), []
    for mark, values in HEADER_UPDATES:
        if mark not in done:
            styles.update(values); new.append(mark)
    if new:
        await db.settings.update_one({"key": "site"}, {"$set": {"header_styles": styles, "updated_at": now()}, "$addToSet": {"applied_updates": {"$each": new}}})


# One-time footer link updates that ship with a release (same rules as HEADER_UPDATES): each sets where a footer
# icon (Facebook / Instagram) opens, replacing an earlier link for that network. Changed later in the live editor
# (Site text → the icon), the new link is kept.
SOCIAL_UPDATES = [
    # 5 Nov 2026: the footer Instagram icon opens USP's Instagram page
    ("2026-11-05-instagram", "instagram", "https://www.instagram.com/urbansuburbanperspectives1/"),
]


async def apply_social_updates():
    site = await db.settings.find_one({"key": "site"}, {"_id": 0, "social": 1, "applied_updates": 1})
    if site is None:
        return
    done, new = set(site.get("applied_updates") or []), []
    items = [x for x in (site.get("social") or []) if isinstance(x, dict)]
    for mark, key, url in SOCIAL_UPDATES:
        if mark in done:
            continue
        at = next((i for i, x in enumerate(items) if key in f"{x.get('label', '')} {x.get('url', '')}".lower()), None)
        if at is None:
            items.append({"label": key.capitalize(), "url": url})
        else:
            items[at] = {**items[at], "url": url}
        new.append(mark)
    if new:
        await db.settings.update_one({"key": "site"}, {"$set": {"social": items, "updated_at": now()}, "$addToSet": {"applied_updates": {"$each": new}}})


# One-time search updates that ship with a release (same rules as HEADER_UPDATES):
# 28 Nov 2026 — the site is public: search engines may index it (robots.txt, sitemap, llms.txt and every page's
# robots tag follow this switch; it can be switched off again in Admin → Settings).
SITE_SETTING_UPDATES = [("2026-11-28-indexing-on", {"indexing_enabled": True})]
# Google Analytics 4 and Search Console for uspindia.org (account "USP India", created 28 Nov 2026), set only where
# Admin → SEO & Sharing → "Analytics & search consoles" is still empty; they can be changed there afterwards.
TRACKING_DEFAULTS = ("2026-11-28-tracking", {"ga4_id": "G-XF3MT8FFWN", "google_verification": "UTlgpEwxmeX_a_Z4j77w5llQ7C3amNK64GS-AZc9ocY"})
# How AI assistants and search engines describe USP (Admin → SEO & Sharing → AI answers), set only while empty.
GEO_DEFAULTS = ("2026-11-28-geo", {
    "org_description": "Urban Suburban Perspectives (USP India) works at the intersection of heritage, art and culture. Its work ranges from "
                       "heritage conservation, restoring a historic haveli and chaupal in Rakhigarhi, Haryana, to traditional crafts with "
                       "women in Rakhigarhi and original theatre. It aims to preserve and renew cultural knowledge, nurture artistic "
                       "expression and create opportunities for learning, livelihood and community engagement.",
    "area_served": "Rakhigarhi and Gurugram, Haryana, India",
})
# Search titles and descriptions (Admin → Pages → the page → Search & sharing), written from each page's own text.
# A title is set only where the page has none of its own; a description only where it is still the one the site
# was set up with.
SEO_PAGE_UPDATES = ("2026-11-28-seo-text", {
    "home": ("USP India — Urban Suburban Perspectives: Heritage & Culture",
             "Urban Suburban Perspectives (USP India) works across heritage, art and culture: restoring a haveli in Rakhigarhi, reviving crafts, original theatre, learning."),
    "about": ("Who We Are — Urban Suburban Perspectives (USP India)",
              "USP India works at the intersection of heritage, art and culture, from heritage conservation and traditional crafts to original theatre. Meet the core team."),
    "rakhigarhi": ("Rakhigarhi: Haveli & Chaupal Restoration | USP India",
                   "Rakhigarhi is a major Indus Valley site and a living village. USP is restoring a historic haveli and chaupal as spaces for craft, learning and visitors."),
    "theatre": ("Original Theatre & The Prayer Meeting Edit | USP India",
                "For over a decade USP has staged original theatre on family, ritual and social convention. Now: The Prayer Meeting Edit, a comedy set at a chautha."),
    "craft-livelihood": ("Craft & Livelihood: Women Artisans of Rakhigarhi | USP India",
                         "Women in Rakhigarhi are building skills and new livelihoods through basket making, papier-mâché and dhurrie weaving, with artists, designers and craftspeople."),
    "workshops-learning": ("Workshops & Heritage Guide Program, Rakhigarhi | USP India",
                           "The Heritage Guide Program trains women from Rakhigarhi to share their village's history; creative workshops bring artists and makers together to learn."),
    "field-notes": ("Field Notes: Heritage, Art & Culture Stories | USP India",
                    "Encounters, observations and reflections from USP India's work in heritage, art and culture: the Rakhigarhi haveli, craft, theatre and learning."),
    "connect": ("Contact USP India — Urban Suburban Perspectives, Gurgaon",
                "Contact USP India (Urban Suburban Perspectives) about heritage, craft, theatre and learning: collaborations, volunteering and enquiries. info@uspindia.org"),
})
# Descriptions of photos that had none (Media library → the photo → "Alt text"), read by search engines and screen
# readers; set only while a photo still has no description.
PHOTO_ALT_UPDATES = ("2026-11-28-photo-alt", {
    "ae850f4ac8c84e6c9d73d219377debc1": "A lone tree on open land in Rakhigarhi, Haryana",
    "2a20600fb55447b68f4712ed86fb31ad": "A weathered clay pot on display",
    "644bc073f4734261a52fab4db0d9a12b": "An ancient terracotta animal figurine",
    "80d99ddd61324815898899c635806772": "Ancient stone and shell beads arranged on display",
    "5a7f1bd8fc324126baad6125d6b7d80e": "Portrait of Sumita Tayal",
    "fb3a0d12faf3405eb7d33be05e4a6e6d": "Portrait of Farah Singh",
    "4e74b669721f47f7ad778e2c57baca74": "Portrait of Neetu Thomas",
    "f13317e707064eef9602f06784b5e82c": "Portrait of Vasundhara Agarwal",
    "8c5be4dd91d647a18c94268256612d3f": "Portrait of Parnita Singh",
    "ad82146bbb9a4ec2b7ff23232309aafb": "Excavated mud-brick structures at the Rakhigarhi archaeological site, under a protective roof",
    "68c13ba0811941fca1887558bce064b9": "Actors rehearsing a scene with scripts in hand",
    "93b57c25aa604fbd8455cf60f5f41f51": "An older woman seated on a step in Rakhigarhi",
    "a4c3d3c7dc77403a9eac0f5373038c97": "The first batch of Rakhigarhi Heritage Guides in front of a carved haveli doorway",
    "0e6ae759e44d4509abd86f1e22149e00": "A white papier-mâché sculpture of a flowering stem",
})


async def apply_seo_updates():
    site = await db.settings.find_one({"key": "site"}, {"_id": 0, "applied_updates": 1, "geo": 1, "tracking": 1})
    if site is None:
        return
    done, marks = set(site.get("applied_updates") or []), []
    mark, values = TRACKING_DEFAULTS
    if mark not in done:
        tracking = dict(site.get("tracking") or {})
        for k, v in values.items():
            if not str(tracking.get(k) or "").strip():
                tracking[k] = v
        await db.settings.update_one({"key": "site"}, {"$set": {"tracking": tracking}})
        marks.append(mark)
    for mark, values in SITE_SETTING_UPDATES:
        if mark not in done:
            await db.settings.update_one({"key": "site"}, {"$set": {**values, "updated_at": now()}})
            marks.append(mark)
    mark, values = GEO_DEFAULTS
    if mark not in done:
        geo = dict(site.get("geo") or {})
        geo.setdefault("ai_crawlers", "allow")
        for k, v in values.items():
            if not str(geo.get(k) or "").strip():
                geo[k] = v
        await db.settings.update_one({"key": "site"}, {"$set": {"geo": geo}})
        marks.append(mark)
    mark, pages = SEO_PAGE_UPDATES
    if mark not in done:
        for key, (title, description) in pages.items():
            page = await db.pages.find_one({"key": key}, {"_id": 0, "draft": 1, "published": 1})
            if not page:
                continue
            changed = {}
            for version in ("published", "draft"):
                content = page.get(version) or {}
                seo = content.setdefault("seo", {})
                if not str(seo.get("title") or "").strip():
                    seo["title"] = title
                    changed[version] = content
                if str(seo.get("description") or "").strip() in ("", DESCRIPTIONS.get(key, "")):
                    seo["description"] = description
                    changed[version] = content
            if changed:
                await db.pages.update_one({"key": key}, {"$set": changed})
        marks.append(mark)
    mark, alts = PHOTO_ALT_UPDATES
    if mark not in done:
        for media_id, alt in alts.items():
            await db.media.update_one({"id": media_id, "$or": [{"alt": ""}, {"alt": None}, {"alt": {"$exists": False}}]}, {"$set": {"alt": alt}})
        marks.append(mark)
    if marks:
        await db.settings.update_one({"key": "site"}, {"$addToSet": {"applied_updates": {"$each": marks}}})


# One-time page updates that ship with a release (same rules as HEADER_UPDATES): each adds fields to one section
# of a live page (draft and published), only where the section doesn't have them yet, then is marked done.
PAGE_UPDATES = [
    # 31 Oct 2026: Workshops & Learning › Student Projects — "Watch An Excerpt" opens the student film in a pop-up
    ("2026-10-31-student-film", "workshops-learning", "47ef97c9cf5d4d118998a1008520a18b", "Learning That Becomes a Contribution",
     {"film_url": "/films/student-projects-rakhigarhi.mp4", "film_poster": "/films/student-projects-rakhigarhi.jpg", "film_label": "Watch An Excerpt"}),
]


# One-time style updates (same rules): change one style value of one section of a live page, only where it is
# still the value it had when the update was asked for (a later change in the live editor is left alone).
STYLE_UPDATES = [
    # 2 Nov 2026: Who We Are › The Core Team — a little more space between the line above the section and its
    # heading ("Space above" -78px → -48px: 7.5px → 37.5px at the desktop design size)
    ("2026-11-02-core-team-space", "about", "fedb0c5f6247445abc90b25f06274c54", "_section", "spaceTop", "-78px", "-48px"),
]


async def apply_style_updates():
    site = await db.settings.find_one({"key": "site"}, {"_id": 0, "applied_updates": 1})
    if site is None:
        return
    done = set(site.get("applied_updates") or [])
    for mark, key, section_id, field, prop, old, new in STYLE_UPDATES:
        if mark in done:
            continue
        page = await db.pages.find_one({"key": key}, {"_id": 0, "draft": 1, "published": 1})
        if not page:
            continue
        changed = {}
        for version in ("published", "draft"):
            content = page.get(version) or {}
            for sec in content.get("sections") or []:
                style = ((sec.get("styles") or {}).get(field) or {}) if sec.get("id") == section_id else None
                if style is not None and style.get(prop) == old:
                    style[prop] = new
                    changed[version] = content
        if changed:
            await db.pages.update_one({"key": key}, {"$set": {**changed, "updated_at": now()}})
        await db.settings.update_one({"key": "site"}, {"$addToSet": {"applied_updates": mark}})


async def apply_page_updates():
    site = await db.settings.find_one({"key": "site"}, {"_id": 0, "applied_updates": 1})
    if site is None:
        return
    done = set(site.get("applied_updates") or [])
    for mark, key, section_id, heading, values in PAGE_UPDATES:
        if mark in done:
            continue
        page = await db.pages.find_one({"key": key}, {"_id": 0, "draft": 1, "published": 1})
        if not page:
            continue
        changed, found = {}, False
        for version in ("published", "draft"):
            content = page.get(version) or {}
            sections = content.get("sections") or []
            # the section by its id; if it was re-created, by its heading
            match = [x for x in sections if x.get("id") == section_id] or \
                [x for x in sections if str((x.get("data") or {}).get("heading", "")).strip().rstrip(".").lower() == heading.rstrip(".").lower()]
            for sec in match[:1]:
                found = True
                data = sec.setdefault("data", {})
                if not any(data.get(k) for k in values):
                    data.update(values)
                    changed[version] = content
        if changed:
            await db.pages.update_one({"key": key}, {"$set": {**changed, "updated_at": now()}})
        if found:  # done (also when the owner had already set it); a missing section is tried again next start
            await db.settings.update_one({"key": "site"}, {"$addToSet": {"applied_updates": mark}})


async def seed():
    await db.users.create_index("email", unique=True)
    await db.users.create_index("id", unique=True)
    await db.pages.create_index("key", unique=True)
    await db.notes.create_index("slug", unique=True)
    await db.media.create_index("id", unique=True)
    await db.redirects.create_index("from_path", unique=True)
    await db.login_attempts.create_index("identifier")
    await db.tokens.create_index("expires_at_dt", expireAfterSeconds=0)

    email, pw = os.environ["ADMIN_EMAIL"].lower(), os.environ["ADMIN_PASSWORD"]
    # Bootstrap a new installation only. Republish must NEVER reset a live
    # account's password/role or create a second owner from changed env values.
    if await db.users.find_one({}, {"_id": 0, "id": 1}) is None:
        await db.users.update_one({"email": email}, {"$setOnInsert": {"id": new_id(), "email": email, "name": "Owner", "role": "owner", "active": True, "password_hash": hash_password(pw), "created_at": now()}}, upsert=True)

    new_site = await db.settings.find_one({"key": "site"}) is None
    if new_site:
        await db.settings.insert_one(default_settings())

    for key, (title, sections) in page_sections().items():
        if await db.pages.find_one({"key": key}):
            continue
        content = {"title": title, "sections": sections, "seo": {"title": "", "description": DESCRIPTIONS[key], "canonical": "", "noindex": False, "share_media_id": ""}}
        await db.pages.insert_one({"id": new_id(), "key": key, "path": PAGE_PATHS[key], "required": True, "draft": content, "published": content,
                                   "status": "published", "updated_at": now(), "published_at": now(), "has_unpublished_changes": False})

    if new_site and await db.register.count_documents({}) == 0:
        await db.register.insert_many([{"id": new_id(), "subject": s, "source": src, "direction": d, "status": "awaiting upload",
                                        "permission": "restricted" if "OWNER" in src else "pending", "notes": "", "media_ids": []} for s, src, d in REGISTER])

    if new_site and await db.notes.count_documents({}) == 0:
        c = {"title": "How Field Notes will work (template preview)", "slug": "how-field-notes-will-work",
             "standfirst": "A layout sample for the editorial team. Not a fieldwork story.", "kind": "resource",
             "author": "USP India editorial team (placeholder)", "category": "Resources", "tags": ["template"],
             "body_html": SAMPLE_NOTE_BODY, "cover": {"media_id": "", "caption": ""}, "credits": "", "references": [], "downloads": [], "related": [],
             "seo": {"title": "", "description": "Template preview showing how USP India Field Notes are structured.", "canonical": "", "noindex": True, "share_media_id": ""}}
        await db.notes.insert_one({"id": new_id(), "slug": c["slug"], "draft": c, "published": c, "status": "published", "created_by": "system",
                                   "created_at": now(), "updated_at": now(), "published_at": now(), "has_unpublished_changes": False})
