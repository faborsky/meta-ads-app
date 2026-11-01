"""Custom-audience tests.

The load-bearing ones are the hashing tests: uploading a customer list through
the API (unlike the Ads Manager UI) means WE hash, and a regression here would
put raw personal data on the wire.
"""

import csv
import hashlib
import json
import re
from argparse import Namespace

import pytest

from metaads import api
from metaads.commands import audiences
from metaads.commands.audiences import (
    build_users_payload,
    build_website_rule,
    build_lookalike_spec,
    cmd_audience_create_customerlist,
    cmd_audience_create_lookalike,
    cmd_audience_create_website,
    load_customer_csv,
    normalize_email,
    normalize_phone,
)

SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")


def _write_csv(tmp_path, rows, headers=("email", "phone")):
    path = tmp_path / "customers.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)
    return str(path)


# ---------------------------------------------------------------------------
# Normalisation — Meta's documented rules
# ---------------------------------------------------------------------------

def test_normalize_email_trims_and_lowercases():
    assert normalize_email("  Mary@Example.COM  ") == "mary@example.com"


def test_normalize_email_rejects_junk():
    for bad in ("", None, "   ", "not-an-email", "@example.com", "mary@"):
        assert normalize_email(bad) is None


def test_normalize_phone_strips_symbols_and_keeps_country_code():
    assert normalize_phone("+380 (67) 123-45-67") == "380671234567"


def test_normalize_phone_drops_leading_zero_and_adds_country_code():
    assert normalize_phone("067 123 45 67", "380") == "380671234567"


def test_normalize_phone_does_not_double_prefix_country_code():
    # Already carries 380 without a '+' — prepending again would corrupt it.
    assert normalize_phone("380671234567", "380") == "380671234567"


def test_normalize_phone_handles_00_international_prefix():
    assert normalize_phone("00380671234567") == "380671234567"


def test_normalize_phone_rejects_too_short():
    assert normalize_phone("12345") is None
    assert normalize_phone("", "380") is None


# ---------------------------------------------------------------------------
# Hashing — the safety-critical contract
# ---------------------------------------------------------------------------

def test_payload_values_are_all_sha256():
    records = [{"EMAIL": "mary@example.com", "PHONE": "380671234567"}]
    payload = build_users_payload(records, ["EMAIL", "PHONE"])
    for row in payload["data"]:
        for value in row:
            assert SHA256_HEX.match(value), f"not a SHA256 hex digest: {value!r}"


def test_payload_matches_meta_documented_hash():
    # Reference digest from Meta's customer-file docs.
    payload = build_users_payload([{"EMAIL": "mary@example.com"}], ["EMAIL"])
    assert payload["data"][0][0] == \
        "f1904cf1a9d73a55fa5de0ac823c4403ded71afd4c3248d00bdcd0866552bb79"


def test_no_raw_pii_anywhere_in_payload():
    """The regression guard: raw identifiers must not survive into the payload."""
    records = [
        {"EMAIL": "mary@example.com", "PHONE": "380671234567"},
        {"EMAIL": "john.doe@gmail.com"},
        {"PHONE": "420777123456"},
    ]
    payload = build_users_payload(records, ["EMAIL", "PHONE"])
    blob = json.dumps(payload)
    for raw in ("mary@example.com", "example.com", "380671234567",
                "john.doe@gmail.com", "gmail.com", "420777123456"):
        assert raw not in blob, f"raw PII leaked into payload: {raw}"


def test_missing_value_becomes_empty_not_hash_of_empty():
    payload = build_users_payload([{"EMAIL": "mary@example.com"}], ["EMAIL", "PHONE"])
    assert payload["data"][0][1] == ""
    # hash("") must never be sent — it would match every other empty record.
    assert payload["data"][0][1] != hashlib.sha256(b"").hexdigest()


def test_schema_order_matches_data_columns():
    records = [{"EMAIL": "a@b.com", "PHONE": "380671234567"}]
    payload = build_users_payload(records, ["PHONE", "EMAIL"])
    assert payload["schema"] == ["PHONE", "EMAIL"]
    assert payload["data"][0][0] == hashlib.sha256(b"380671234567").hexdigest()
    assert payload["data"][0][1] == hashlib.sha256(b"a@b.com").hexdigest()


# ---------------------------------------------------------------------------
# CSV loading
# ---------------------------------------------------------------------------

def test_load_csv_normalises_and_counts(tmp_path):
    path = _write_csv(tmp_path, [
        ["  Mary@Example.COM ", "+380671234567"],
        ["john@example.com", "067 123 45 68"],
        ["broken-email", ""],
    ])
    records, schema, stats = load_customer_csv(path, default_country_code="380")
    assert schema == ["EMAIL", "PHONE"]
    assert stats["rows"] == 3
    assert stats["uploadable"] == 2
    assert stats["skipped"] == 1
    assert records[0]["EMAIL"] == "mary@example.com"
    assert records[1]["PHONE"] == "380671234568"


def test_load_csv_accepts_column_aliases(tmp_path):
    path = _write_csv(tmp_path, [["mary@example.com"]], headers=("E-Mail",))
    records, schema, _ = load_customer_csv(path)
    assert schema == ["EMAIL"]
    assert records[0]["EMAIL"] == "mary@example.com"


def test_load_csv_without_known_column_dies_cleanly(tmp_path, capsys):
    path = _write_csv(tmp_path, [["x"]], headers=("first_name",))
    with pytest.raises(SystemExit):
        load_customer_csv(path)
    err = capsys.readouterr().err
    assert "no email/phone column" in err
    assert "first_name" in err
    assert "Traceback" not in err


def test_load_csv_missing_file_dies_cleanly(tmp_path, capsys):
    with pytest.raises(SystemExit):
        load_customer_csv(str(tmp_path / "nope.csv"))
    assert "CSV not found" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# Website rule shape
# ---------------------------------------------------------------------------

def test_website_rule_shape_matches_flexible_spec():
    rule = build_website_rule("PIX1", 2592000, event="InitiateCheckout",
                              exclude_event="Purchase")
    inc = rule["inclusions"]["rules"][0]
    assert inc["event_sources"] == [{"id": "PIX1", "type": "pixel"}]
    assert inc["retention_seconds"] == 2592000
    assert inc["filter"]["filters"][0] == {
        "field": "event", "operator": "eq", "value": "InitiateCheckout"}
    exc = rule["exclusions"]["rules"][0]
    assert exc["filter"]["filters"][0]["value"] == "Purchase"


def test_website_rule_omits_exclusions_when_not_asked():
    rule = build_website_rule("PIX1", 86400, event="AddToCart")
    assert "exclusions" not in rule


# ---------------------------------------------------------------------------
# Dry-run contract: no write without --confirm
# ---------------------------------------------------------------------------

def _boom(*a, **k):
    raise AssertionError("dry-run must not call the API")


def test_website_dry_run_makes_no_api_call(monkeypatch, capsys):
    monkeypatch.setattr(api, "_api_call", _boom)
    cmd_audience_create_website(Namespace(
        account_id="act_1000000", name="ICO no purchase 30d", pixel_id="PIX1",
        event="InitiateCheckout", exclude_event="Purchase", url_contains=None,
        days=30, prefill=1, description=None, confirm=False, json=False))
    out = capsys.readouterr().out
    assert "DRY-RUN" in out
    assert "Add --confirm to execute." in out


def test_customerlist_dry_run_makes_no_api_call_and_masks_pii(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(api, "_api_call", _boom)
    path = _write_csv(tmp_path, [["mary@example.com", "+380671234567"]])
    cmd_audience_create_customerlist(Namespace(
        account_id="act_1000000", name="Buyers", csv=path, country_code=None,
        customer_file_source="USER_PROVIDED_ONLY", preview=3, description=None,
        confirm=False, json=False))
    out = capsys.readouterr().out
    assert "DRY-RUN" in out
    assert "mary@example.com" not in out       # masked, never printed in full
    assert "380671234567" not in out
    assert "m***@example.com" in out


def test_customerlist_confirm_uploads_hashed_batches(monkeypatch, tmp_path, capsys):
    calls = []

    def fake_api(method, endpoint, params=None, **kw):
        calls.append((method, endpoint, params or {}))
        return {"id": "AUD123"}

    monkeypatch.setattr(api, "_api_call", fake_api)
    monkeypatch.setattr(audiences, "USERS_BATCH_SIZE", 2)
    path = _write_csv(tmp_path, [
        ["a@x.com", "+380671234561"],
        ["b@x.com", "+380671234562"],
        ["c@x.com", "+380671234563"],
    ])
    cmd_audience_create_customerlist(Namespace(
        account_id="act_1000000", name="Buyers", csv=path, country_code=None,
        customer_file_source="USER_PROVIDED_ONLY", preview=3, description=None,
        confirm=True, json=False))

    create = calls[0]
    assert create[1] == "act_1000000/customaudiences"
    assert create[2]["subtype"] == "CUSTOM"
    assert create[2]["customer_file_source"] == "USER_PROVIDED_ONLY"

    uploads = [c for c in calls if c[1] == "AUD123/users"]
    assert len(uploads) == 2                      # 3 records, batch size 2
    assert json.loads(uploads[-1][2]["session"])["last_batch_flag"] is True

    for _, _, params in uploads:
        payload = json.loads(params["payload"])
        for row in payload["data"]:
            for value in row:
                assert SHA256_HEX.match(value)
        assert "a@x.com" not in params["payload"]
        assert "380671234561" not in params["payload"]


def test_customerlist_empty_after_normalisation_dies(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(api, "_api_call", _boom)
    path = _write_csv(tmp_path, [["junk", "1"]])
    with pytest.raises(SystemExit):
        cmd_audience_create_customerlist(Namespace(
            account_id="act_1000000", name="X", csv=path, country_code=None,
            customer_file_source="USER_PROVIDED_ONLY", preview=3, description=None,
            confirm=False, json=False))
    assert "no usable email/phone rows" in capsys.readouterr().err


def test_website_days_out_of_range_dies_before_api(monkeypatch, capsys):
    monkeypatch.setattr(api, "_api_call", _boom)
    with pytest.raises(SystemExit):
        cmd_audience_create_website(Namespace(
            account_id="act_1000000", name="X", pixel_id="PIX1",
            event="Purchase", exclude_event=None, url_contains=None,
            days=400, prefill=1, description=None, confirm=False, json=False))
    assert "--days must be between 1 and 365" in capsys.readouterr().err


def test_website_create_sends_no_subtype(monkeypatch, capsys):
    """Meta rejects `subtype` on rule-based audiences since v25 — never send it."""
    seen = {}

    def fake_api(method, endpoint, params=None, **kw):
        seen.update(params or {})
        return {"id": "AUD1"}

    monkeypatch.setattr(api, "_api_call", fake_api)
    cmd_audience_create_website(Namespace(
        account_id="act_1000000", name="X", pixel_id="PIX1", event="Purchase",
        exclude_event=None, url_contains=None, days=180, prefill=1,
        description=None, confirm=True, json=False))
    assert "subtype" not in seen
    assert "rule" in seen and seen["retention_days"] == 180


# ---------------------------------------------------------------------------
# Lookalikes
# ---------------------------------------------------------------------------

def _lal_args(**over):
    base = dict(account_id="act_1000000", name="LAL 1% web", source_id="AUD1",
                country="ua", ratio=1.0, starting_ratio=None, description=None,
                confirm=False, json=False)
    base.update(over)
    return Namespace(**base)


def test_lookalike_spec_uses_fraction_not_percent():
    assert build_lookalike_spec("ua", 0.01) == {"country": "UA", "ratio": 0.01}


def test_lookalike_spec_band_keeps_both_edges():
    spec = build_lookalike_spec("UA", 0.03, 0.01)
    assert spec == {"country": "UA", "ratio": 0.03, "starting_ratio": 0.01}


def test_lookalike_accepts_percent_and_converts(monkeypatch, capsys):
    monkeypatch.setattr(api, "_api_call", lambda *a, **k: {"name": "Web Visitors"})
    cmd_audience_create_lookalike(_lal_args(ratio=3))
    out = capsys.readouterr().out
    assert '"ratio": 0.03' in out


def test_lookalike_dry_run_makes_no_write(monkeypatch, capsys):
    def only_reads(method, *a, **k):
        assert method == "GET", "dry-run must not POST"
        return {"name": "Web Visitors", "approximate_count_lower_bound": 12000}
    monkeypatch.setattr(api, "_api_call", only_reads)
    cmd_audience_create_lookalike(_lal_args())
    out = capsys.readouterr().out
    assert "DRY-RUN" in out
    assert "Web Visitors" in out               # source shown, so a wrong id is visible
    assert "Add --confirm to execute." in out


def test_lookalike_rejects_out_of_range_ratio(monkeypatch):
    monkeypatch.setattr(api, "_api_call", _boom)
    with pytest.raises(SystemExit):
        cmd_audience_create_lookalike(_lal_args(ratio=25))


def test_lookalike_rejects_starting_ratio_above_ratio(monkeypatch):
    monkeypatch.setattr(api, "_api_call", _boom)
    with pytest.raises(SystemExit):
        cmd_audience_create_lookalike(_lal_args(ratio=1, starting_ratio=2))


def test_lookalike_warns_on_tiny_source(monkeypatch, capsys):
    monkeypatch.setattr(api, "_api_call",
                        lambda *a, **k: {"name": "Tiny", "approximate_count_lower_bound": 20})
    cmd_audience_create_lookalike(_lal_args())
    err = capsys.readouterr().err
    assert "at least 100" in err


def test_lookalike_confirm_posts_expected_params(monkeypatch):
    seen = {}

    def fake(method, path, params=None):
        if method == "GET":
            return {"name": "Web Visitors"}
        seen["method"], seen["path"], seen["params"] = method, path, params
        return {"id": "999"}

    monkeypatch.setattr(api, "_api_call", fake)
    cmd_audience_create_lookalike(_lal_args(confirm=True))
    assert seen["method"] == "POST"
    assert seen["path"] == "act_1000000/customaudiences"
    assert seen["params"]["subtype"] == "LOOKALIKE"
    assert seen["params"]["origin_audience_id"] == "AUD1"
    assert json.loads(seen["params"]["lookalike_spec"]) == {"country": "UA", "ratio": 0.01}


# ---------------------------------------------------------------------------
# audience-add-users: append to an existing customer list
# ---------------------------------------------------------------------------

def _add_args(tmp_path, **kw):
    csv_path = tmp_path / "c.csv"
    csv_path.write_text("email,phone\na@b.com,+380971234567\n", encoding="utf-8")
    base = dict(audience_id="123", csv=str(csv_path), country_code="380",
                confirm=False, json=True)
    base.update(kw)
    return Namespace(**base)


def test_add_users_dry_run_writes_nothing(tmp_path, monkeypatch, capsys):
    calls = []

    def fake(method, path, params=None, **k):
        calls.append((method, path))
        return {"name": "list", "subtype": "CUSTOM", "approximate_count_lower_bound": 10}

    monkeypatch.setattr(api, "_api_call", fake)
    audiences.cmd_audience_add_users(_add_args(tmp_path))
    out = json.loads(capsys.readouterr().out)
    assert out["executed"] is False
    assert out["would_add"]["adding"] == 1
    assert all(m == "GET" for m, _ in calls)          # no POST without --confirm


def test_add_users_refuses_non_custom_audience(tmp_path, monkeypatch, capsys):
    """A WEBSITE or LOOKALIKE audience cannot take uploaded users."""
    monkeypatch.setattr(api, "_api_call", lambda *a, **k: {
        "name": "site", "subtype": "WEBSITE", "approximate_count_lower_bound": 5})
    with pytest.raises(SystemExit):
        audiences.cmd_audience_add_users(_add_args(tmp_path, confirm=True))
    assert "not CUSTOM" in capsys.readouterr().err


def test_add_users_posts_only_hashes(tmp_path, monkeypatch, capsys):
    """The raw email and phone must never leave the machine."""
    seen = {}

    def fake(method, path, params=None, **k):
        if method == "GET":
            return {"name": "list", "subtype": "CUSTOM", "approximate_count_lower_bound": 10}
        seen["path"] = path
        seen["payload"] = json.loads(params["payload"])
        return {}

    monkeypatch.setattr(api, "_api_call", fake)
    audiences.cmd_audience_add_users(_add_args(tmp_path, confirm=True))
    assert seen["path"] == "123/users"
    blob = json.dumps(seen["payload"])
    assert "a@b.com" not in blob and "380971234567" not in blob
    assert all(len(v) == 64 for row in seen["payload"]["data"] for v in row if v)


# ---------------------------------------------------------------------------
# Port hardening (2.5.0): country code, local phones, partial uploads
# ---------------------------------------------------------------------------

def test_country_code_letters_rejected(tmp_path, monkeypatch, capsys):
    """'UA'/'CZ' is the ISO code, not the dialling prefix — hashing 'CZ777…' would never match."""
    monkeypatch.setattr(api, "_api_call", lambda *a, **k: pytest.fail("no API call expected"))
    with pytest.raises(SystemExit):
        audiences.cmd_audience_add_users(_add_args(tmp_path, country_code="CZ"))
    assert "digits" in capsys.readouterr().err


def test_local_phones_without_country_code_warn(tmp_path, monkeypatch, capsys):
    csv_path = tmp_path / "local.csv"
    csv_path.write_text("phone\n777123456\n+420777123457\n", encoding="utf-8")
    monkeypatch.setattr(api, "_api_call", lambda *a, **k: {
        "name": "list", "subtype": "CUSTOM", "approximate_count_lower_bound": 10})
    audiences.cmd_audience_add_users(_add_args(tmp_path, csv=str(csv_path), country_code=None))
    err = capsys.readouterr().err
    assert "1 phone number(s) have no +/00 prefix" in err


def test_partial_upload_names_resume_command(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(audiences, "USERS_BATCH_SIZE", 1)
    csv_path = tmp_path / "two.csv"
    csv_path.write_text("email\na@x.com\nb@x.com\n", encoding="utf-8")
    posts = []

    def fake(method, path, params=None, **k):
        if method == "GET":
            return {"name": "list", "subtype": "CUSTOM", "approximate_count_lower_bound": 10}
        posts.append(path)
        if len(posts) == 2:
            raise SystemExit(1)
        return {}

    monkeypatch.setattr(api, "_api_call", fake)
    with pytest.raises(SystemExit):
        audiences.cmd_audience_add_users(_add_args(tmp_path, csv=str(csv_path), confirm=True))
    err = capsys.readouterr().err
    assert "batch 2/2" in err and "1/2 records" in err
    assert "audience-add-users --audience-id 123" in err


def test_lookalike_source_read_failure_does_not_block_plan(monkeypatch, capsys):
    """_api_call exits via SystemExit — the guard must catch that, not Exception."""
    def fake(*a, **k):
        raise SystemExit(1)

    monkeypatch.setattr(api, "_api_call", fake)
    cmd_audience_create_lookalike(_lal_args(json=True))
    captured = capsys.readouterr()
    assert "could not read the source audience" in captured.err
    assert json.loads(captured.out)["executed"] is False
