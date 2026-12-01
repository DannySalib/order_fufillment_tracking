from datetime import date, timedelta
import logging 
from gspread.utils import rowcol_to_a1, ValueInputOption

logger = logging.getLogger(__name__)

from order_gsheet import (
    GSheetColumn,
    Priority,
    Status,
    SHEETS_EPOCH,
    WORKSHEET,
    gs_headers,
    gs_load
)
from retry import retry_async

async def update_priorities() -> None:
    # 1. Fetch current priorities, ship-by values and statuses
    raw_priorities = await retry_async(gs_load, GSheetColumn.PRIORITY)
    raw_ship_bys = await retry_async(gs_load, GSheetColumn.SHIP_BY_DATE)
    raw_statuses = await retry_async(gs_load, GSheetColumn.STATUS)

    # 2. Pad lists to equal length so zip aligns properly
    n = max(len(raw_priorities), len(raw_ship_bys), len(raw_statuses))
    raw_priorities += [""] * (n - len(raw_priorities))
    raw_ship_bys += [""] * (n - len(raw_ship_bys))
    raw_statuses += [""] * (n - len(raw_statuses))

    # 3. Recalculate priorities while preserving "Done" (orders dropped at USPS are Done too)
    new_priorities = []
    for current_p, raw_ship, status in zip(raw_priorities, raw_ship_bys, raw_statuses):
        if current_p == Priority.DONE or status == Status.DROPPED_AT_USPS:
            new_priorities.append(Priority.DONE)
        else:
            ship_date = _parse_date(raw_ship)
            new_priorities.append(Priority.get_priority(ship_date))

    # 4. Write recalculated priorities back to Google Sheets
    if new_priorities:
        await retry_async(
            WORKSHEET.update,
            range_name=_column_range(GSheetColumn.PRIORITY, len(new_priorities)),
            values=[[p] for p in new_priorities],
            value_input_option=ValueInputOption.user_entered
        )

async def update_label_columns() -> None:
    """Once an order's status is past "Labeled", mark its label as created and printed."""
    raw_statuses = await retry_async(gs_load, GSheetColumn.STATUS)
    raw_created = await retry_async(gs_load, GSheetColumn.LABEL_CREATED)
    raw_printed = await retry_async(gs_load, GSheetColumn.LABEL_PRINTED)

    n = max(len(raw_statuses), len(raw_created), len(raw_printed))
    raw_statuses += [""] * (n - len(raw_statuses))
    raw_created += [""] * (n - len(raw_created))
    raw_printed += [""] * (n - len(raw_printed))

    # Only ever flip to "Yes"; rows that aren't past "Labeled" keep whatever they have
    new_created = ["Yes" if Status.is_past_labeled(s) else c for s, c in zip(raw_statuses, raw_created)]
    new_printed = ["Yes" if Status.is_past_labeled(s) else p for s, p in zip(raw_statuses, raw_printed)]

    if n:
        await retry_async(
            WORKSHEET.batch_update,  # one request for both columns
            [
                {"range": _column_range(GSheetColumn.LABEL_CREATED, n), "values": [[v] for v in new_created]},
                {"range": _column_range(GSheetColumn.LABEL_PRINTED, n), "values": [[v] for v in new_printed]},
            ],
            value_input_option=ValueInputOption.user_entered
        )

def _column_range(column_name: str, row_count: int) -> str:
    """A1 range covering a column's data rows, e.g. "A2:A40" (row 1 is the header)."""
    col_num = gs_headers().index(column_name) + 1
    col_letter = rowcol_to_a1(1, col_num).rstrip("0123456789")
    return f"{col_letter}2:{col_letter}{row_count + 1}"

def _parse_date(val: str | int | float | date | None) -> date | None:
    """Normalize input (date, Sheets serial number, or ISO string) to a date object."""
    if val is None or val == "":
        return None

    if isinstance(val, date):
        return val

    # Handle Google Sheets serial numbers (e.g. 45200 or float string)
    try:
        serial = float(val)
        return SHEETS_EPOCH + timedelta(days=serial)
    except (TypeError, ValueError):
        pass

    # Handle standard ISO date strings (e.g. "YYYY-MM-DD")
    if isinstance(val, str):
        try:
            return date.fromisoformat(val)
        except ValueError:
            return None

    return None