"""Commands: creatives, creative-detail/create/clone/delete,
creative-from-post, creative-from-ig, ig-media, preview."""

from __future__ import annotations

import copy
import json

from metaads import api, lint
from metaads.commands.common import account_of, deleted_filter, parse_json_arg, resolve_page_id
from metaads.formatting import _die, _err, _output_json, _truncate

CREATIVE_LIST_FIELDS = "id,name,status,thumbnail_url,title,body,link_url,image_url,call_to_action_type,object_type"

CREATIVE_DETAIL_FIELDS = ("id,name,status,body,title,link_url,image_url,image_hash,thumbnail_url,"
                          "object_story_spec,object_story_id,asset_feed_spec,call_to_action_type,"
                          "object_type,url_tags,effective_object_story_id,"
                          "source_instagram_media_id,effective_instagram_media_id")


def cmd_creatives(args) -> None:
    """List ad creatives."""
    account_id = account_of(args)
    params: dict = {"fields": CREATIVE_LIST_FIELDS, "limit": args.limit}

    creatives = api._paginate(f"{account_id}/adcreatives", params, max_items=args.limit,
                              keep=deleted_filter(None))

    if args.json:
        _output_json(creatives)
        return

    if not creatives:
        print("No creatives found.")
        return

    print(f"{'ID':<20} {'Name':<30} {'Status':<12} {'Type':<15} {'CTA':<15} {'Title'}")
    print("-" * 120)
    for c in creatives:
        print(f"{c['id']:<20} {_truncate(c.get('name', '---'), 28):<30} {c.get('status', '---'):<12} "
              f"{c.get('object_type', '---'):<15} {_truncate(c.get('call_to_action_type', '---'), 13):<15} "
              f"{_truncate(c.get('title', '---'), 30)}")


def cmd_creative_detail(args) -> None:
    """Show creative details."""
    data = api._api_call("GET", str(args.creative_id), {"fields": CREATIVE_DETAIL_FIELDS})

    if args.json:
        _output_json(data)
        return

    print(f"Creative: {data.get('name', '---')}")
    print(f"  ID:              {data.get('id')}")
    print(f"  Status:          {data.get('status', '---')}")
    print(f"  Type:            {data.get('object_type', '---')}")
    for key, label in (("body", "Body"), ("title", "Title"), ("link_url", "Link URL"),
                       ("image_hash", "Image hash"), ("call_to_action_type", "CTA"),
                       ("url_tags", "URL tags"), ("object_story_id", "Story ID"),
                       ("source_instagram_media_id", "IG media"),
                       ("effective_instagram_media_id", "IG media (eff.)")):
        if data.get(key):
            print(f"  {label + ':':<17}{data[key]}")
    if data.get("image_url"):
        print(f"  Image URL:       {_truncate(data['image_url'], 80)}")
    if data.get("thumbnail_url"):
        print(f"  Thumbnail:       {_truncate(data['thumbnail_url'], 80)}")

    oss = data.get("object_story_spec")
    if oss:
        print("  Object story spec:")
        print(f"    {json.dumps(oss, indent=4, ensure_ascii=False)}")

    afs = data.get("asset_feed_spec")
    if afs:
        print("  Asset feed spec:")
        print(f"    {json.dumps(afs, indent=4, ensure_ascii=False)}")


def _as_list(value) -> list:
    """Normalize a repeatable argparse flag (None | str | list) to a list."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


# asset_feed_spec allows at most 5 bodies / titles / descriptions.
AFS_TEXT_MAX = 5


def _build_cta(cta_type: str | None, lead_form: str | None, link: str | None = None) -> dict | None:
    """call_to_action dict or None. A lead form implies SIGN_UP unless overridden."""
    if lead_form and not cta_type:
        cta_type = "SIGN_UP"
    if not cta_type:
        return None
    cta: dict = {"type": cta_type}
    value: dict = {}
    if link is not None:
        value["link"] = link
    if lead_form:
        value["lead_gen_form_id"] = lead_form
    if value:
        cta["value"] = value
    return cta


def _build_flex_spec(args, page_id: str, messages: list, headlines: list,
                     descriptions: list, image_hashes: list, video_ids: list) -> dict:
    """object_story_spec + asset_feed_spec params for a FLEX creative.

    FLEX = asset_feed_spec WITHOUT asset_customization_rules: Meta mixes the
    supplied texts and media per impression. Identity: pass --ig-user-id, or
    rely on --no-enhancements — a present degrees_of_freedom_spec makes Meta
    fall back to the page-backed IG identity (PBIA) instead of error 1772103.
    """
    if not args.link:
        _die("ERROR: --link required for flex creative.")
    if not messages:
        _die("ERROR: at least one --message required for flex creative.")
    if not headlines:
        _die("ERROR: at least one --headline required for flex creative.")
    if not image_hashes and not video_ids:
        _die("ERROR: flex creative needs media — --image-hash and/or --video-id (repeatable).")
    for flag, vals in (("--message", messages), ("--headline", headlines),
                       ("--description", descriptions)):
        if len(vals) > AFS_TEXT_MAX:
            _die(f"ERROR: {flag} given {len(vals)}× — asset_feed_spec allows max {AFS_TEXT_MAX}.")
    for flag, vals in (("--image-hash", image_hashes), ("--video-id", video_ids)):
        if len(set(vals)) != len(vals):
            _die(f"ERROR: duplicate {flag} values — asset entries must be unique "
                 "(error_subcode 1815629).")

    afs: dict = {
        "bodies": [{"text": t} for t in messages],
        "titles": [{"text": t} for t in headlines],
        "link_urls": [{"website_url": args.link}],
    }
    if descriptions:
        afs["descriptions"] = [{"text": t} for t in descriptions]
    if image_hashes:
        afs["images"] = [{"hash": h} for h in image_hashes]
    if video_ids:
        videos = []
        for vid in video_ids:
            v: dict = {"video_id": vid}
            if args.video_thumbnail:
                v["thumbnail_url"] = args.video_thumbnail
            videos.append(v)
        afs["videos"] = videos
    ad_formats = []
    if image_hashes:
        ad_formats.append("SINGLE_IMAGE")
    if video_ids:
        ad_formats.append("SINGLE_VIDEO")
    afs["ad_formats"] = ad_formats
    if args.call_to_action:
        afs["call_to_action_types"] = [args.call_to_action]

    oss: dict = {"page_id": page_id}
    ig_user_id = getattr(args, "ig_user_id", None)
    if ig_user_id:
        oss["instagram_user_id"] = ig_user_id
    elif not args.no_enhancements:
        _err("⚠ flex with page-only identity: Meta may demand an Instagram identity "
             "(error 1772103 / 'Select an Instagram account or a Facebook Page'). "
             "Pass --ig-user-id, or --no-enhancements (a present degrees_of_freedom_spec "
             "switches Meta to the page-backed IG identity, PBIA).")

    return {"object_story_spec": json.dumps(oss), "asset_feed_spec": json.dumps(afs)}


# Placement groups for --type placement. Stories + Reels = full-screen 9:16;
# feeds + Explore = 4:5. Everything else (right column, search, audience
# network, …) falls through to the catch-all rule with the default image.
# facebook 'video_feeds' is deprecated (v25 rejects it in ad set targeting).
PLACEMENT_STORY_SPEC = {
    "publisher_platforms": ["facebook", "instagram", "messenger"],
    "facebook_positions": ["story", "facebook_reels"],
    "instagram_positions": ["story", "reels"],
    "messenger_positions": ["story"],
}
PLACEMENT_FEED_SPEC = {
    "publisher_platforms": ["facebook", "instagram"],
    "facebook_positions": ["feed", "marketplace", "profile_feed"],
    "instagram_positions": ["stream", "explore", "explore_home", "profile_feed"],
}


def _lint_placement_images(account_id: str, story: str | None, feed: str | None, default: str) -> None:
    """Compare the library dimensions of the placement images with their roles (one GET)."""
    roles = [(flag, h, ratio) for flag, h, ratio in (
        ("--story-image", story, "9:16"), ("--feed-image", feed, "4:5"),
        ("--image-hash", default, "1:1")) if h]
    data = api._api_call("GET", f"{account_id}/adimages", {
        "hashes": json.dumps([h for _, h, _ in roles]), "fields": "hash,width,height"})
    dims = {i.get("hash"): (i.get("width") or 0, i.get("height") or 0) for i in data.get("data", [])}
    lint.lint_placement_ratios(roles, dims)


def _build_placement_spec(args, page_id: str, account_id: str, messages: list,
                          headlines: list, descriptions: list,
                          image_hashes: list, video_ids: list) -> dict:
    """object_story_spec + asset_feed_spec for a PLACEMENT creative.

    One image per placement group, so Meta never puts a square into Stories:
    --story-image (9:16) → Stories + Reels, --feed-image (4:5) → feeds +
    Explore, --image-hash (1:1) → everything else. Texts (max 5 each) share
    one label, so all text variants still rotate in every placement.

    Unlike FLEX, a placement creative is NOT dynamic creative: it must go into
    an ad set created WITHOUT --dynamic-creative (Meta refuses both ways), and
    an existing flex ad cannot be swapped onto it — create a new ad.
    """
    story = getattr(args, "story_image", None)
    feed = getattr(args, "feed_image", None)
    if video_ids:
        _die("ERROR: --type placement takes images only (--story-image/--feed-image/--image-hash). "
             "For video placement customization see skill/meta-ads/meta-creative-editing.md.")
    if not args.link:
        _die("ERROR: --link required for placement creative.")
    if not messages:
        _die("ERROR: at least one --message required for placement creative.")
    if not headlines:
        _die("ERROR: at least one --headline required for placement creative.")
    if len(image_hashes) != 1:
        _die("ERROR: placement creative needs exactly one --image-hash (the 1:1 default "
             "for all other placements).")
    if not story and not feed:
        _die("ERROR: placement creative needs --story-image (9:16) and/or --feed-image (4:5) — "
             "with a single image use --type link.")
    for flag, vals in (("--message", messages), ("--headline", headlines),
                       ("--description", descriptions)):
        if len(vals) > AFS_TEXT_MAX:
            _die(f"ERROR: {flag} given {len(vals)}× — asset_feed_spec allows max {AFS_TEXT_MAX}.")
    hashes = [h for h in (story, feed, image_hashes[0]) if h]
    if len(set(hashes)) != len(hashes):
        _die("ERROR: --story-image/--feed-image/--image-hash must be different images "
             "(error_subcode 1815629).")

    _lint_placement_images(account_id, story, feed, image_hashes[0])

    def lbl(name: str) -> list:
        return [{"name": f"pl_{name}"}]

    images = [{"hash": image_hashes[0], "adlabels": lbl("default")}]
    if story:
        images.append({"hash": story, "adlabels": lbl("story")})
    if feed:
        images.append({"hash": feed, "adlabels": lbl("feed")})

    afs: dict = {
        "images": images,
        "bodies": [{"text": t, "adlabels": lbl("body")} for t in messages],
        "titles": [{"text": t, "adlabels": lbl("title")} for t in headlines],
        "link_urls": [{"website_url": args.link, "adlabels": lbl("link")}],
        "ad_formats": ["SINGLE_IMAGE"],
        "optimization_type": "PLACEMENT",
    }
    shared: dict = {"body_label": {"name": "pl_body"}, "title_label": {"name": "pl_title"},
                    "link_url_label": {"name": "pl_link"}}
    if descriptions:
        afs["descriptions"] = [{"text": t, "adlabels": lbl("desc")} for t in descriptions]
        shared["description_label"] = {"name": "pl_desc"}
    if args.call_to_action:
        afs["call_to_action_types"] = [args.call_to_action]

    ages = {"age_min": 18, "age_max": 65}
    rules = []
    if story:
        rules.append({"customization_spec": {**ages, **PLACEMENT_STORY_SPEC},
                      "image_label": {"name": "pl_story"}, **shared})
    if feed:
        rules.append({"customization_spec": {**ages, **PLACEMENT_FEED_SPEC},
                      "image_label": {"name": "pl_feed"}, **shared})
    rules.append({"customization_spec": dict(ages), "image_label": {"name": "pl_default"}, **shared})
    for i, rule in enumerate(rules, start=1):
        rule["priority"] = i
    afs["asset_customization_rules"] = rules

    # Customization rules covering IG need instagram_user_id (error 1772103);
    # the PBIA fallback works for FLEX only.
    ig_user_id = getattr(args, "ig_user_id", None) or _resolve_ig_user(page_id, account_id).get("id")
    oss = {"page_id": page_id, "instagram_user_id": ig_user_id}
    return {"object_story_spec": json.dumps(oss), "asset_feed_spec": json.dumps(afs)}


def _story_identity(args, page_id: str) -> dict:
    """object_story_spec identity: page_id ± instagram_user_id (--ig-user-id).

    Profile-visit ads (CTA VIEW_INSTAGRAM_PROFILE) need instagram_user_id.
    """
    identity: dict = {"page_id": page_id}
    ig_user_id = getattr(args, "ig_user_id", None)
    if ig_user_id:
        identity["instagram_user_id"] = ig_user_id
    elif getattr(args, "call_to_action", None) == "VIEW_INSTAGRAM_PROFILE":
        _err("⚠ CTA VIEW_INSTAGRAM_PROFILE without --ig-user-id — profile-visit creatives "
             "need the IG business account in object_story_spec.instagram_user_id.")
    return identity


def cmd_creative_create(args) -> None:
    """Create a new ad creative (dry-run/validate by default).

    Types: link/video/photo/carousel build object_story_spec; flex builds an
    asset_feed_spec (multiple texts + media, no customization rules); placement
    builds an asset_feed_spec with one image per placement group (9:16/4:5/1:1).
    """
    account_id = account_of(args)
    page_id = resolve_page_id(args)

    if not page_id:
        _die("ERROR: --page-id required (or set META_PAGE_ID in .env).")

    creative_type = args.type

    # --message/--headline/--description/--image-hash/--video-id are repeatable
    # (argparse append); multiple values only make sense for --type flex.
    messages = _as_list(args.message)
    headlines = _as_list(args.headline)
    descriptions = _as_list(args.description)
    image_hashes = _as_list(args.image_hash)
    video_ids = _as_list(args.video_id)
    if creative_type not in ("flex", "placement"):
        for flag, vals in (("--message", messages), ("--headline", headlines),
                           ("--description", descriptions), ("--image-hash", image_hashes),
                           ("--video-id", video_ids)):
            if len(vals) > 1:
                _die(f"ERROR: multiple {flag} values are only supported with --type flex/placement.")
    message = messages[0] if messages else None
    headline = headlines[0] if headlines else None
    description = descriptions[0] if descriptions else None
    image_hash = image_hashes[0] if image_hashes else None
    video_id = video_ids[0] if video_ids else None

    for i in range(max(len(messages), len(headlines), len(descriptions), 1)):
        lint.lint_texts(messages[i] if i < len(messages) else None,
                        headlines[i] if i < len(headlines) else None,
                        descriptions[i] if i < len(descriptions) else None)
    lint.lint_url(args.link)
    lint.lint_cta(args.call_to_action)

    lead_form = getattr(args, "lead_gen_form_id", None)
    if lead_form:
        if creative_type not in ("link", "video"):
            _die("ERROR: --lead-gen-form-id is supported for --type link/video only.")
        if not args.link:
            _die("ERROR: --lead-gen-form-id requires --link — Meta insists on a link even "
                 "for lead forms (error 2061015). A placeholder like http://fb.me/ works.")

    params: dict = {"name": args.name}
    if args.url_tags:
        params["url_tags"] = args.url_tags
    if args.no_enhancements:
        params["degrees_of_freedom_spec"] = _no_enhancements_spec()

    if creative_type == "link":
        link_data: dict = {"link": args.link, "message": message or ""}
        if headline:
            link_data["name"] = headline
        if description:
            link_data["description"] = description
        if image_hash:
            link_data["image_hash"] = image_hash
        elif args.image_url:
            link_data["picture"] = args.image_url
        # Profile-visit ads carry the profile URL in the CTA value too (docs).
        cta_link = args.link if args.call_to_action == "VIEW_INSTAGRAM_PROFILE" else None
        cta = _build_cta(args.call_to_action, lead_form, link=cta_link)
        if cta:
            link_data["call_to_action"] = cta
        params["object_story_spec"] = json.dumps({**_story_identity(args, page_id), "link_data": link_data})

    elif creative_type == "video":
        if not video_id:
            _die("ERROR: --video-id required for video creative.")
        video_data: dict = {"video_id": video_id, "message": message or ""}
        if headline:
            video_data["title"] = headline
        if args.video_thumbnail:
            video_data["image_url"] = args.video_thumbnail
        cta = _build_cta(args.call_to_action, lead_form, link=args.link or "")
        if cta:
            video_data["call_to_action"] = cta
        params["object_story_spec"] = json.dumps({**_story_identity(args, page_id), "video_data": video_data})

    elif creative_type == "photo":
        if not image_hash:
            _die("ERROR: --image-hash required for photo creative.")
        params["object_story_spec"] = json.dumps({
            **_story_identity(args, page_id),
            "photo_data": {"image_hash": image_hash, "message": message or ""},
        })

    elif creative_type == "carousel":
        if not args.child_attachments:
            _die("ERROR: --child-attachments required for carousel creative.")
        if not args.link:
            _die("ERROR: --link required for carousel creative.")
        link_data_c: dict = {
            "link": args.link,
            "message": message or "",
            "child_attachments": parse_json_arg(args.child_attachments, "--child-attachments"),
        }
        if args.call_to_action:
            link_data_c["call_to_action"] = {"type": args.call_to_action}
        params["object_story_spec"] = json.dumps({"page_id": page_id, "link_data": link_data_c})

    elif creative_type == "flex":
        params.update(_build_flex_spec(args, page_id, messages, headlines,
                                       descriptions, image_hashes, video_ids))
    elif creative_type == "placement":
        params.update(_build_placement_spec(args, page_id, account_id, messages, headlines,
                                            descriptions, image_hashes, video_ids))
    else:
        _die(f"ERROR: Unknown creative type: {creative_type}")

    data, executed = api.mutate(f"{account_id}/adcreatives", params, args.confirm)

    if args.json:
        _output_json({"executed": executed, "response": data})
        return
    api.print_mutation_result(data, executed, f"Creative created: ID {(data or {}).get('id')}")


# Deprecated degrees_of_freedom_spec fields: the API returns them on read but
# rejects them on create (standard_enhancements bundle is dead since v22 —
# individual creative_features_spec features are the current mechanism).
_DOF_DEPRECATED = [
    "standard_enhancements", "advantage_plus_creative", "cv_transformation",
    "image_animation", "replace_media_text", "show_destination_blurbs", "show_summary",
]

# The 14 user-facing Advantage+ enhancement features (Meta docs: Advantage+
# creative get-started + AdCreativeFeaturesSpec reference, v25). Features
# ineligible for a given creative type are dropped server-side, so sending the
# full list is safe for any type. The 'music' enhancement is NOT controlled
# here — it lives in asset_feed_spec.audios (empty array = opted out).
ENHANCEMENT_FEATURES = [
    "adapt_to_placement", "add_text_overlay", "description_automation",
    "enhance_cta", "image_background_gen", "image_templates",
    "image_touchups", "image_uncrop", "inline_comment",
    "product_extensions", "reveal_details_over_time", "text_optimizations",
    "text_translation", "video_auto_crop",
]


def _no_enhancements_spec() -> str:
    """degrees_of_freedom_spec JSON opting out of every Advantage+ enhancement."""
    return json.dumps({"creative_features_spec": {
        f: {"enroll_status": "OPT_OUT"} for f in ENHANCEMENT_FEATURES
    }})


def cmd_creative_clone(args) -> None:
    """Clone an existing Advantage+ creative, optionally swapping video/image/URL.

    Creative objects are immutable. Reads the source spec, applies swaps while
    preserving texts, url_tags, adlabels and asset_customization_rules, creates
    a NEW creative, and optionally swaps it onto an ad (--swap-on-ad, needs
    --confirm).
    """
    account_id = account_of(args)
    lint.lint_url(args.new_url)

    orig = api._api_call("GET", args.creative_id, {
        "fields": "object_story_spec,asset_feed_spec,degrees_of_freedom_spec,url_tags,product_set_id",
    })
    afs = copy.deepcopy(orig.get("asset_feed_spec") or {})
    if not afs:
        _die("ERROR: Source creative has no asset_feed_spec (not an Advantage+ creative). "
             "Use creative-create for simple creatives.")

    if args.swap_video:
        for v in afs.get("videos", []):
            v["video_id"] = args.swap_video
            if args.swap_thumbnail:
                v["thumbnail_hash"] = args.swap_thumbnail
                v.pop("thumbnail_url", None)

    # swap fallback image(s) -> collapse to one unique entry with all adlabels
    # (duplicate hashes in images[] fail with error_subcode 1815629)
    if args.swap_image:
        imgs = afs.get("images", [])
        if imgs:
            all_labels: list = []
            for img in imgs:
                all_labels.extend(img.get("adlabels", []))
            afs["images"] = [{"adlabels": all_labels, "hash": args.swap_image}]
        else:
            afs["images"] = [{"hash": args.swap_image}]

    if args.new_url:
        for u in afs.get("link_urls", []):
            u["website_url"] = args.new_url

    # drop read-only/false response fields the API rejects on create
    for rk in ("reasons_to_shop", "shops_bundle"):
        if rk in afs and not afs[rk]:
            afs.pop(rk, None)

    dof = copy.deepcopy(orig.get("degrees_of_freedom_spec") or {})
    if dof:
        cfs = dof.get("creative_features_spec", {})
        for d in _DOF_DEPRECATED:
            cfs.pop(d, None)

    payload = {
        "name": args.name,
        "object_story_spec": json.dumps(orig.get("object_story_spec") or {}),
        "asset_feed_spec": json.dumps(afs),
    }
    # url_tags (UTM params) are a top-level creative field — losing them here
    # would silently ship the clone without tracking.
    url_tags = args.url_tags or orig.get("url_tags")
    if url_tags:
        payload["url_tags"] = url_tags
    # product_set_id is top-level on dynamic (catalogue) creatives; without it
    # a clone fails with "Dynamic Creative Missing Product Set ID".
    product_set_id = getattr(args, "product_set_id", None) or orig.get("product_set_id")
    if product_set_id:
        payload["product_set_id"] = str(product_set_id)
    if args.no_enhancements:
        payload["degrees_of_freedom_spec"] = _no_enhancements_spec()
    elif dof:
        payload["degrees_of_freedom_spec"] = json.dumps(dof)

    data, executed = api.mutate(f"{account_id}/adcreatives", payload, args.confirm)
    new_id = (data or {}).get("id") if executed else None

    result: dict = {"executed": executed, "new_creative_id": new_id}
    if args.swap_on_ad:
        if executed and new_id:
            swap = api._api_call("POST", args.swap_on_ad, {"creative": json.dumps({"creative_id": new_id})})
            result["ad_swap"] = swap
            result["ad_id"] = args.swap_on_ad
        elif not executed:
            result["ad_swap_plan"] = f"would swap new creative onto ad {args.swap_on_ad} (re-review)"

    if args.json:
        _output_json(result)
        return
    if executed:
        print(f"New creative: {new_id}")
        if args.swap_on_ad:
            print(f"Swapped onto ad {args.swap_on_ad}: {result.get('ad_swap')} (triggers re-review)")
    else:
        api.print_mutation_result(data, executed, "")
        if args.swap_on_ad:
            print(f"Plan: swap new creative onto ad {args.swap_on_ad} (triggers re-review).")


def cmd_creative_from_post(args) -> None:
    """Create a creative from an existing Facebook Page post (boost organic content)."""
    account_id = account_of(args)

    post_id = args.post_id
    if "_" not in post_id:
        page_id = resolve_page_id(args)
        if not page_id:
            _die("ERROR: --post-id without PAGEID_ prefix needs --page-id (or META_PAGE_ID in .env).")
        post_id = f"{page_id}_{post_id}"

    params: dict = {"name": args.name, "object_story_id": post_id}
    if args.no_enhancements:
        params["degrees_of_freedom_spec"] = _no_enhancements_spec()
    if args.call_to_action:
        lint.lint_cta(args.call_to_action)
        lint.lint_url(args.link)
        cta: dict = {"type": args.call_to_action}
        if args.link:
            cta["value"] = {"link": args.link}
        params["call_to_action"] = json.dumps(cta)

    data, executed = api.mutate(f"{account_id}/adcreatives", params, args.confirm)

    if args.json:
        _output_json({"executed": executed, "response": data, "object_story_id": post_id})
        return
    api.print_mutation_result(
        data, executed,
        f"Creative from post {post_id}: ID {(data or {}).get('id')}",
    )


def _resolve_ig_user(page_id: str, account_id: str | None = None) -> dict:
    """Page → connected Instagram business account (id, username).

    Reading the page node needs the page granted to the token; when that fails
    (common with Explorer tokens where no pages were selected), fall back to
    the ad account's connected IG accounts (ads permission only).
    """
    try:
        pdata = api._api_call("GET", str(page_id), {"fields": "instagram_business_account{id,username}"})
        ig = pdata.get("instagram_business_account")
        if ig:
            return ig
        _err(f"Note: page {page_id} has no connected IG business account — trying the ad account.")
    except SystemExit:
        _err("Note: page read failed (page not granted to this token) — "
             "falling back to the ad account's connected IG accounts.")

    if account_id:
        data = api._api_call("GET", f"{account_id}/connected_instagram_accounts",
                             {"fields": "id,username"})
        rows = data.get("data", [])
        if rows:
            if len(rows) > 1:
                _err("Multiple connected IG accounts: "
                     + ", ".join(f"@{r.get('username', '?')} ({r['id']})" for r in rows)
                     + " — using the first; pass --ig-user-id to pick another.")
            return rows[0]

    _die(f"ERROR: No Instagram business account reachable for page {page_id}.\n"
         "  Pass --ig-user-id <id> if you can access the IG account but it is not linked to the page,\n"
         "  grant the page to the token, or create a page-backed IG account (PBIA).")
    return {}  # unreachable


def cmd_creative_from_ig(args) -> None:
    """Create a creative from an existing Instagram post/Reel (boost organic IG content)."""
    account_id = account_of(args)
    page_id = resolve_page_id(args)
    if not page_id:
        _die("ERROR: --page-id required (or META_PAGE_ID in .env).")

    ig_user_id = args.ig_user_id
    if not ig_user_id:
        ig_user_id = _resolve_ig_user(page_id, account_id)["id"]

    params: dict = {
        "name": args.name,
        "object_id": page_id,
        "instagram_user_id": ig_user_id,
        "source_instagram_media_id": args.media_id,
    }
    if args.no_enhancements:
        params["degrees_of_freedom_spec"] = _no_enhancements_spec()
    # Default NO_BUTTON: without any call_to_action, Ads Manager injects a
    # link-less button in awareness ad sets (REACH, AD_RECALL_LIFT) and its
    # editor flags error #2061015 — invisible to the API (issues_info empty).
    # Object form only; flat call_to_action_type fails with code 3.
    cta_type = args.call_to_action or "NO_BUTTON"
    lint.lint_cta(cta_type)
    lint.lint_url(args.link)
    cta: dict = {"type": cta_type}
    if args.link:
        cta["value"] = {"link": args.link}
    params["call_to_action"] = json.dumps(cta)

    data, executed = api.mutate(f"{account_id}/adcreatives", params, args.confirm)

    if args.json:
        _output_json({"executed": executed, "response": data, "instagram_user_id": ig_user_id})
        return
    api.print_mutation_result(
        data, executed,
        f"Creative from IG media {args.media_id}: ID {(data or {}).get('id')}",
    )


def cmd_ig_media(args) -> None:
    """List Instagram media of the page-connected IG account (for creative-from-ig)."""
    page_id = resolve_page_id(args)
    if not page_id:
        _die("ERROR: --page-id required (or META_PAGE_ID in .env).")

    ig = _resolve_ig_user(page_id, account_of(args))
    fields = "id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count"
    media = api._paginate(f"{ig['id']}/media", {"fields": fields, "limit": args.limit},
                          max_items=args.limit)

    if args.json:
        _output_json({"instagram_user": ig, "media": media})
        return

    print(f"IG account: @{ig.get('username', '?')} (ID {ig['id']})")
    if not media:
        print("No media found.")
        return
    print(f"{'Media ID':<20} {'Type':<10} {'Product':<8} {'Date':<12} {'Likes':<7} {'Cmts':<6} Caption")
    print("-" * 110)
    for m in media:
        ts = (m.get("timestamp") or "")[:10]
        print(f"{m['id']:<20} {m.get('media_type', '?'):<10} {m.get('media_product_type', '?'):<8} "
              f"{ts:<12} {m.get('like_count', 0):<7} {m.get('comments_count', 0):<6} "
              f"{_truncate(m.get('caption'), 40)}")


def cmd_preview(args) -> None:
    """Generate an HTML preview of an ad / creative / creative spec."""
    account_id = account_of(args)
    params: dict = {"ad_format": args.format}

    if args.ad_id:
        endpoint = f"{args.ad_id}/previews"
    elif args.creative_id:
        endpoint = f"{account_id}/generatepreviews"
        params["creative"] = json.dumps({"creative_id": args.creative_id})
    elif args.creative_spec:
        endpoint = f"{account_id}/generatepreviews"
        params["creative"] = args.creative_spec
    else:
        _die("ERROR: One of --ad-id, --creative-id or --creative-spec is required.")

    if args.height:
        params["height"] = args.height
    if args.width:
        params["width"] = args.width

    data = api._api_call("GET", endpoint, params)
    previews = data.get("data", [])

    if args.json:
        _output_json(previews)
        return

    if not previews:
        print("No preview returned.")
        return

    body = previews[0].get("body", "")
    if args.out:
        html = ("<!doctype html><html><head><meta charset='utf-8'>"
                f"<title>Meta ad preview — {args.format}</title></head>"
                f"<body style='margin:2em;background:#f0f2f5'>{body}</body></html>")
        with open(args.out, "w") as f:
            f.write(html)
        print(f"Preview written to {args.out} (open in a browser; iframe URL is valid ~24 h).")
    else:
        print(body)
        _err("Tip: --out preview.html writes an openable file (iframe URL valid ~24 h).")


def cmd_creative_delete(args) -> None:
    """Delete a creative (permanent!). Fails on Meta side if the creative is in use.

    Note: unlike campaign/adset/ad-delete there is no PAUSED brake — creatives
    have no PAUSED status. The server-side protection is Meta refusing to
    delete a creative that is used by an ad.
    """
    data = api._api_call("GET", str(args.creative_id), {"fields": "name,status"})
    name = data.get("name", "---")

    if not args.confirm:
        if args.json:
            _output_json({
                "executed": False,
                "would_delete": {"kind": "creative", "id": str(args.creative_id),
                                 "name": name, "status": data.get("status", "?")},
                "note": "DELETE is permanent. Add --confirm to execute.",
            })
            return
        print(f"DRY-RUN: would DELETE creative {args.creative_id} \"{name}\" "
              f"(status {data.get('status', '?')}).")
        print("⚠ DELETE is permanent. Add --confirm to execute.")
        return

    api._api_call("DELETE", str(args.creative_id), {})
    if args.json:
        _output_json({"executed": True, "deleted": str(args.creative_id), "name": name})
    else:
        print(f"Creative {args.creative_id} \"{name}\" deleted.")
