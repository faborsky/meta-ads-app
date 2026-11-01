"""Helpers shared across command modules."""

from __future__ import annotations

import json

from metaads import api
from metaads.formatting import _die, _err, _output_json

# Deleting is permanent on Meta (ARCHIVED is the half-way trash can that stays
# queryable). The brake: only PAUSED/ARCHIVED entities may be deleted.
DELETABLE_STATUSES = ("PAUSED", "ARCHIVED")


def account_of(args) -> str:
    return args.account_id or api.META_AD_ACCOUNT_ID


def parse_json_arg(value: str | None, flag: str):
    """json.loads a CLI flag value with a clean error instead of a traceback."""
    if value is None:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError as e:
        _die(f"ERROR: {flag} is not valid JSON ({e}).\n  Got: {value[:120]}")


def parse_genders(value: str) -> list[int]:
    """Parse --genders '1,2' with a clean error for '--genders male'."""
    result = []
    for g in value.split(","):
        g = g.strip()
        if g not in ("1", "2"):
            _die(f"ERROR: --genders takes 1 (male) and/or 2 (female), comma-separated "
                 f"— e.g. --genders 1,2 (got '{g}').")
        result.append(int(g))
    return result


def split_statuses(status: str | None) -> list[str]:
    """'ACTIVE,adset_paused' -> ['ACTIVE', 'ADSET_PAUSED']. Empty for None."""
    if not status:
        return []
    return [s.strip().upper() for s in status.split(",") if s.strip()]


def status_filter_param(status: str | None) -> dict:
    """Build the `filtering` param for an effective_status filter.

    Accepts a comma-separated set — one call for the whole set is cheaper than
    one call per status (listings are the first thing to hit rate limits).
    """
    values = split_statuses(status)
    if not values:
        return {}
    return {
        "filtering": json.dumps([
            {"field": "effective_status", "operator": "IN", "value": values}
        ])
    }


def _is_deleted(row: dict) -> bool:
    return row.get("effective_status") == "DELETED" or row.get("status") == "DELETED"


def deleted_filter(status_arg: str | None):
    """Row predicate for _paginate(keep=...): hide DELETED unless requested.

    Filtering during pagination (not after) keeps hidden rows from eating
    --limit. None = keep everything.
    """
    if "DELETED" in split_statuses(status_arg):
        return None
    return lambda r: not _is_deleted(r)


def drop_deleted(rows: list, status_arg: str | None) -> list:
    """Hide DELETED rows from listings unless explicitly requested.

    Meta keeps deleted entities in edge listings; showing them by default is
    noise (and confused past sessions).
    """
    keep = deleted_filter(status_arg)
    return rows if keep is None else [r for r in rows if keep(r)]


def resolve_page_id(args) -> str | None:
    """--page-id, else META_PAGE_ID from .env — loudly when that may be wrong.

    With --account-id pointing at another account, the .env page usually
    belongs to a different brand; Meta still accepts it when that page is in
    the account's promote_pages, and the ad then runs under the wrong identity.
    """
    page_id = getattr(args, "page_id", None)
    if page_id:
        return page_id
    page_id = api.META_PAGE_ID
    override = getattr(args, "account_id", None)
    if page_id and override and override != api.META_AD_ACCOUNT_ID:
        _err(f"⚠ Page {page_id} comes from META_PAGE_ID in .env, but --account-id {override} "
             f"differs from the .env account ({api.META_AD_ACCOUNT_ID or 'unset'}). "
             "If that account belongs to another brand, the ad will run under the wrong "
             "Page — pass --page-id explicitly.")
    return page_id or None


def delete_with_brake(kind: str, object_id: str, args) -> None:
    """Shared delete flow: plan without --confirm; refuse non-PAUSED without --force.

    DELETE has no validate_only — the dry-run is a local plan (one status read,
    no mutation).
    """
    data = api._api_call("GET", str(object_id), {"fields": "name,status,effective_status"})
    name = data.get("name", "---")
    status = data.get("status", "?")
    effective = data.get("effective_status", "?")

    if not args.confirm:
        if args.json:
            _output_json({
                "executed": False,
                "would_delete": {"kind": kind, "id": str(object_id), "name": name,
                                 "status": status, "effective_status": effective},
                "note": "DELETE is permanent; consider ARCHIVED. Add --confirm to execute.",
            })
            return
        print(f"DRY-RUN: would DELETE {kind} {object_id} \"{name}\" (status {status}, effective {effective}).")
        print("⚠ DELETE is permanent. Consider ARCHIVED instead "
              f"({kind}-update --status ARCHIVED --confirm) — archived objects stay queryable.")
        print("Add --confirm to execute.")
        return

    if status not in DELETABLE_STATUSES and not args.force:
        _die(
            f"ERROR: {kind} {object_id} \"{name}\" has status {status} — refusing to delete a "
            f"non-PAUSED entity. Pause it first, or use --force."
        )

    api._api_call("DELETE", str(object_id), {})
    result = {"executed": True, "deleted": str(object_id), "kind": kind, "name": name}
    if args.json:
        _output_json(result)
    else:
        print(f"{kind} {object_id} \"{name}\" deleted (permanent).")
        _err("Note: Meta keeps deleted objects readable by direct ID for stats (28 days after last delivery).")


def parse_time_to_unix(value: str) -> int:
    """Accept unix seconds or ISO 8601 (YYYY-MM-DDTHH:MM:SS±HHMM) and return unix."""
    from datetime import datetime

    if value.isdigit():
        return int(value)
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(value, fmt)
            return int(dt.timestamp())
        except ValueError:
            continue
    _die(f"ERROR: cannot parse time '{value}' (use unix seconds, YYYY-MM-DD or ISO 8601)")
    return 0  # unreachable
