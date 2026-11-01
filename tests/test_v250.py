"""2.5.0: truncation-aware listings (#7), NO_BUTTON default (#6), profile-visit
ads (#8), and the fixes taken over from PR #5 (multi --status, --dynamic-creative,
product_set_id in clone, page fallback warning)."""

import argparse
import json
import os
import subprocess
import sys
from argparse import Namespace

import pytest

from metaads import api, cli
from metaads.commands import adsets, campaigns, creatives, pulse
from metaads.commands.common import resolve_page_id, status_filter_param

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------------------
# #7 — pagination: page size ≠ total limit, loud truncation, DELETED before limit
# ---------------------------------------------------------------------------

def _pager(pages):
    """Fake _api_call serving `pages` in order; records the params of each call."""
    calls = []

    def fake(method, endpoint, params=None, **k):
        calls.append((endpoint, dict(params or {})))
        idx = len(calls) - 1
        page = pages[idx]
        out = {"data": page}
        if idx < len(pages) - 1:
            out["paging"] = {"next": f"https://graph.facebook.com/v25.0/next{idx + 1}"}
        return out

    return fake, calls


def test_paginate_warns_when_more_rows_exist(monkeypatch, capsys):
    fake, _ = _pager([[{"id": i} for i in range(2)], [{"id": 9}]])
    monkeypatch.setattr(api, "_api_call", fake)
    rows = api._paginate("act_1/campaigns", {"limit": 2}, max_items=2)
    assert len(rows) == 2
    assert "Truncated" in capsys.readouterr().err


def test_paginate_single_page_without_next_is_silent(monkeypatch, capsys):
    fake, _ = _pager([[{"id": 1}, {"id": 2}]])
    monkeypatch.setattr(api, "_api_call", fake)
    rows = api._paginate("act_1/campaigns", {"limit": 100}, max_items=100)
    assert len(rows) == 2
    assert capsys.readouterr().err == ""


def test_paginate_exact_fit_on_last_page_is_not_truncated(monkeypatch, capsys):
    fake, _ = _pager([[{"id": 1}], [{"id": 2}]])
    monkeypatch.setattr(api, "_api_call", fake)
    rows, truncated = api._paginate_ex("act_1/ads", {}, max_items=2)
    assert len(rows) == 2 and truncated is False


def test_paginate_caps_page_size_independently_of_limit(monkeypatch):
    """--limit 1000 must not become limit=1000 per page ('reduce the amount of data')."""
    fake, calls = _pager([[{"id": 1}]])
    monkeypatch.setattr(api, "_api_call", fake)
    api._paginate("act_1/ads", {"limit": 1000}, max_items=1000)
    assert calls[0][1]["limit"] == api.PAGE_SIZE


def test_paginate_small_limit_asks_for_small_page(monkeypatch):
    fake, calls = _pager([[{"id": 1}]])
    monkeypatch.setattr(api, "_api_call", fake)
    api._paginate("act_1/ads", {}, max_items=5)
    assert calls[0][1]["limit"] == 5


def test_paginate_filters_before_counting_limit(monkeypatch, capsys):
    """DELETED rows must not eat --limit."""
    page1 = [{"id": "1", "effective_status": "DELETED"}, {"id": "2", "effective_status": "ACTIVE"}]
    page2 = [{"id": "3", "effective_status": "ACTIVE"}]
    fake, calls = _pager([page1, page2])
    monkeypatch.setattr(api, "_api_call", fake)
    rows = api._paginate("act_1/ads", {}, max_items=2,
                         keep=lambda r: r["effective_status"] != "DELETED")
    assert [r["id"] for r in rows] == ["2", "3"]
    assert len(calls) == 2


def test_campaigns_json_stdout_clean_and_warns_on_stderr(monkeypatch, capsys):
    fake, _ = _pager([[{"id": "1", "effective_status": "ACTIVE"}], [{"id": "2"}]])
    monkeypatch.setattr(api, "_api_call", fake)
    campaigns.cmd_campaigns(Namespace(account_id=None, status=None, limit=1, json=True))
    captured = capsys.readouterr()
    assert json.loads(captured.out) == [{"id": "1", "effective_status": "ACTIVE"}]
    assert "Truncated" in captured.err


def test_pulse_review_counts_flag_truncation(monkeypatch):
    fake, _ = _pager([[{"id": str(i), "effective_status": "WITH_ISSUES"}
                       for i in range(pulse.REVIEW_CAP)], [{"id": "x"}]])
    monkeypatch.setattr(api, "_api_call", fake)
    rows, truncated = api._paginate_ex("act_1/ads", {}, max_items=pulse.REVIEW_CAP)
    assert len(rows) == pulse.REVIEW_CAP and truncated is True


# ---------------------------------------------------------------------------
# PR #5 take-over — multi --status with level-specific values
# ---------------------------------------------------------------------------

def test_status_filter_accepts_comma_list():
    f = json.loads(status_filter_param("active, adset_paused")["filtering"])
    assert f[0]["value"] == ["ACTIVE", "ADSET_PAUSED"]


def test_status_list_type_rejects_value_from_wrong_level():
    parse = cli.status_list(cli.CAMPAIGN_LIST_STATUSES)
    assert parse("active,paused") == "ACTIVE,PAUSED"
    with pytest.raises(argparse.ArgumentTypeError, match="ADSET_PAUSED"):
        parse("ACTIVE,ADSET_PAUSED")


def test_ads_status_accepts_parent_paused_states():
    parser = cli.build_parser()
    args = parser.parse_args(["ads", "--status", "ACTIVE,CAMPAIGN_PAUSED,ADSET_PAUSED"])
    assert args.status == "ACTIVE,CAMPAIGN_PAUSED,ADSET_PAUSED"


def test_explicit_deleted_in_list_keeps_deleted_rows(monkeypatch):
    fake, _ = _pager([[{"id": "1", "effective_status": "DELETED"}]])
    monkeypatch.setattr(api, "_api_call", fake)
    captured = {}
    monkeypatch.setattr(campaigns, "_output_json", lambda rows: captured.setdefault("rows", rows))
    campaigns.cmd_campaigns(Namespace(account_id=None, status="ACTIVE,DELETED", limit=10, json=True))
    assert captured["rows"] == [{"id": "1", "effective_status": "DELETED"}]


# ---------------------------------------------------------------------------
# adset-create: --dynamic-creative (PR #5), profile-visit goals (#8)
# ---------------------------------------------------------------------------

def _adset_args(**over):
    base = dict(campaign_id="C1", name="AS", optimization_goal="LINK_CLICKS",
                billing_event="IMPRESSIONS", daily_budget=None, lifetime_budget=None, cbo=True,
                targeting='{"geo_locations":{"countries":["CZ"]}}', countries=None,
                age_min=None, age_max=None, genders=None, advantage_audience=None,
                publisher_platforms=None, facebook_positions=None, instagram_positions=None,
                device_platforms=None, bid_amount=None, bid_strategy=None, roas_floor=None,
                start_time=None, end_time=None, status="PAUSED", promoted_object=None,
                dsa_payor=None, dsa_beneficiary=None, destination_type=None,
                dynamic_creative=False, confirm=False, json=True, account_id=None)
    base.update(over)
    return Namespace(**base)


def _capture_mutate(monkeypatch):
    captured = {}
    monkeypatch.setattr(api, "mutate",
                        lambda endpoint, params, confirm, **k: captured.update(params) or ({}, False))
    return captured


def test_adset_create_dynamic_creative_flag(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    adsets.cmd_adset_create(_adset_args(dynamic_creative=True))
    assert captured["is_dynamic_creative"] == "true"


def test_adset_create_without_flag_sends_no_dynamic_creative(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    adsets.cmd_adset_create(_adset_args())
    assert "is_dynamic_creative" not in captured


def test_profile_visit_goal_and_destination_pass_through(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    adsets.cmd_adset_create(_adset_args(optimization_goal="PROFILE_VISIT",
                                        destination_type="instagram_profile",
                                        promoted_object='{"page_id":"123"}'))
    assert captured["optimization_goal"] == "PROFILE_VISIT"
    assert captured["destination_type"] == "INSTAGRAM_PROFILE"
    assert capsys.readouterr().err == ""


def test_profile_visit_without_destination_warns(monkeypatch, capsys):
    _capture_mutate(monkeypatch)
    adsets.cmd_adset_create(_adset_args(optimization_goal="PROFILE_VISIT"))
    err = capsys.readouterr().err
    assert "INSTAGRAM_PROFILE" in err and "page_id" in err


def test_profile_goals_accepted_by_parser():
    parser = cli.build_parser()
    for goal in ("PROFILE_VISIT", "PROFILE_AND_PAGE_ENGAGEMENT"):
        args = parser.parse_args(["adset-create", "--campaign-id", "1", "--name", "x",
                                  "--optimization-goal", goal,
                                  "--destination-type", "INSTAGRAM_PROFILE"])
        assert args.optimization_goal == goal


# ---------------------------------------------------------------------------
# creatives: NO_BUTTON default (#6), profile-visit CTA (#8), clone product_set_id
# ---------------------------------------------------------------------------

def _ig_args(**over):
    base = dict(media_id="55", page_id="123", ig_user_id="99", name="I", call_to_action=None,
                link=None, no_enhancements=False, confirm=False, json=True, account_id=None)
    base.update(over)
    return Namespace(**base)


def test_from_ig_without_cta_sends_no_button(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_from_ig(_ig_args())
    assert json.loads(captured["call_to_action"]) == {"type": "NO_BUTTON"}


def test_from_ig_explicit_cta_unchanged(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_from_ig(_ig_args(call_to_action="VIEW_INSTAGRAM_PROFILE",
                                            link="https://www.instagram.com/aifirst.cz"))
    assert json.loads(captured["call_to_action"]) == {
        "type": "VIEW_INSTAGRAM_PROFILE", "value": {"link": "https://www.instagram.com/aifirst.cz"}}
    assert "not in the known list" not in capsys.readouterr().err


def test_from_post_default_still_sends_no_cta(monkeypatch, capsys):
    """#6 changes creative-from-ig only; FB boosts keep Meta's default."""
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_from_post(Namespace(
        post_id="1_2", page_id=None, name="P", call_to_action=None, link=None,
        no_enhancements=False, confirm=False, json=True, account_id=None))
    assert "call_to_action" not in captured


def _create_args(**over):
    base = dict(name="C", type="link", page_id="123", message="Hi",
                link="https://www.instagram.com/aifirst.cz", headline=None, description=None,
                image_hash="h1", image_url=None, video_id=None, video_thumbnail=None,
                call_to_action=None, child_attachments=None, url_tags=None,
                no_enhancements=False, lead_gen_form_id=None, ig_user_id=None,
                confirm=False, json=True, account_id=None)
    base.update(over)
    return Namespace(**base)


def test_profile_visit_link_creative_shape(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_create(_create_args(call_to_action="VIEW_INSTAGRAM_PROFILE",
                                               ig_user_id="17841"))
    oss = json.loads(captured["object_story_spec"])
    assert oss["instagram_user_id"] == "17841"
    assert oss["link_data"]["call_to_action"] == {
        "type": "VIEW_INSTAGRAM_PROFILE", "value": {"link": "https://www.instagram.com/aifirst.cz"}}


def test_profile_visit_creative_without_ig_user_warns(monkeypatch, capsys):
    _capture_mutate(monkeypatch)
    creatives.cmd_creative_create(_create_args(call_to_action="VIEW_INSTAGRAM_PROFILE"))
    assert "instagram_user_id" in capsys.readouterr().err


def test_link_creative_without_ig_user_unchanged(monkeypatch, capsys):
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_create(_create_args(link="https://ex.cz", call_to_action="LEARN_MORE"))
    oss = json.loads(captured["object_story_spec"])
    assert oss == {"page_id": "123", "link_data": {
        "link": "https://ex.cz", "message": "Hi", "image_hash": "h1",
        "call_to_action": {"type": "LEARN_MORE"}}}


def _clone_args(**over):
    base = dict(creative_id="777", name="Clone", swap_video=None, swap_thumbnail=None,
                swap_image=None, new_url=None, url_tags=None, product_set_id=None,
                no_enhancements=False, swap_on_ad=None, confirm=False, json=True, account_id=None)
    base.update(over)
    return Namespace(**base)


def _run_clone(monkeypatch, source, args):
    seen = {}

    def fake(method, endpoint, params=None, **k):
        seen["fields"] = (params or {}).get("fields", "")
        return source

    monkeypatch.setattr(api, "_api_call", fake)
    captured = _capture_mutate(monkeypatch)
    creatives.cmd_creative_clone(args)
    return seen, captured


def test_clone_carries_product_set_id(monkeypatch, capsys):
    source = {"object_story_spec": {"page_id": "1"}, "asset_feed_spec": {"images": [{"hash": "a"}]},
              "product_set_id": "PS1"}
    seen, captured = _run_clone(monkeypatch, source, _clone_args())
    assert "product_set_id" in seen["fields"]
    assert captured["product_set_id"] == "PS1"


def test_clone_product_set_flag_overrides(monkeypatch, capsys):
    source = {"object_story_spec": {"page_id": "1"}, "asset_feed_spec": {"images": [{"hash": "a"}]},
              "product_set_id": "PS1"}
    _, captured = _run_clone(monkeypatch, source, _clone_args(product_set_id="PS2"))
    assert captured["product_set_id"] == "PS2"


def test_clone_non_catalogue_source_sends_no_product_set(monkeypatch, capsys):
    source = {"object_story_spec": {"page_id": "1"}, "asset_feed_spec": {"images": [{"hash": "a"}]}}
    _, captured = _run_clone(monkeypatch, source, _clone_args())
    assert "product_set_id" not in captured


# ---------------------------------------------------------------------------
# Page fallback warning (PR #5 incident) and META_API_VERSION override
# ---------------------------------------------------------------------------

def test_page_fallback_with_foreign_account_warns(monkeypatch, capsys):
    monkeypatch.setattr(api, "META_PAGE_ID", "PAGE_ENV")
    assert resolve_page_id(Namespace(page_id=None, account_id="act_OTHER")) == "PAGE_ENV"
    err = capsys.readouterr().err
    assert "PAGE_ENV" in err and "--page-id" in err


def test_page_fallback_with_env_account_is_silent(monkeypatch, capsys):
    monkeypatch.setattr(api, "META_PAGE_ID", "PAGE_ENV")
    resolve_page_id(Namespace(page_id=None, account_id=None))
    resolve_page_id(Namespace(page_id=None, account_id=api.META_AD_ACCOUNT_ID))
    assert capsys.readouterr().err == ""


def test_explicit_page_id_is_silent(monkeypatch, capsys):
    monkeypatch.setattr(api, "META_PAGE_ID", "PAGE_ENV")
    assert resolve_page_id(Namespace(page_id="P2", account_id="act_OTHER")) == "P2"
    assert capsys.readouterr().err == ""


def _api_version_with(env_value):
    env = dict(os.environ)
    env["META_API_VERSION"] = env_value
    return subprocess.run(
        [sys.executable, "-c", "from metaads import api; print(api.API_VERSION)"],
        capture_output=True, text=True, env=env, cwd=APP_DIR, timeout=30)


def test_api_version_default_and_env_override():
    assert api.API_VERSION == "v25.0" or os.environ.get("META_API_VERSION")
    r = _api_version_with("v26.0")
    assert r.returncode == 0 and r.stdout.strip() == "v26.0"


def test_api_version_env_garbage_fails_cleanly():
    r = _api_version_with("26")
    assert r.returncode != 0
    assert "META_API_VERSION" in r.stderr and "Traceback" not in r.stderr
