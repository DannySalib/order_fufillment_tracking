"""
Retry helpers shared by the Etsy and Google Sheets code.

Every API call goes through `retry_async` (or `retry_sync` at import time).
Temporary failures (rate limits, 5xx pages, dropped connections) are retried
with exponential backoff: roughly 2s, 4s, 8s, 16s, 32s, plus a little jitter.
Anything else (bad credentials, bad request, bugs) is raised immediately.
"""

import asyncio
import logging
import random
import time

import requests
from google.auth.exceptions import TransportError
from gspread.exceptions import APIError

logger = logging.getLogger(__name__)

MAX_RETRIES = 5
BASE_DELAY_SECONDS = 2
MAX_DELAY_SECONDS = 60

# 429 = rate limited, 5xx = the server had a temporary problem
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def is_retryable(error: Exception) -> bool:
    if isinstance(error, (requests.ConnectionError, requests.Timeout, TransportError)):
        return True

    # Both requests (Etsy) and gspread (Google Sheets) keep the HTTP response on the error.
    # gspread reports code -1 when Google answers with an HTML page, so check the real status.
    if isinstance(error, (requests.HTTPError, APIError)):
        return error.response.status_code in RETRYABLE_STATUS_CODES

    return False


def _retry_delays():
    """Yields how long to sleep before each retry; runs out after MAX_RETRIES."""
    for attempt in range(MAX_RETRIES):
        delay = min(MAX_DELAY_SECONDS, BASE_DELAY_SECONDS * 2 ** attempt)
        yield delay + random.uniform(0, 1)  # jitter, so retries don't all land together


async def retry_async(func, *args, **kwargs):
    """Run a blocking function in a worker thread, retrying temporary failures."""
    delays = _retry_delays()
    while True:
        try:
            return await asyncio.to_thread(func, *args, **kwargs)
        except Exception as error:
            delay = next(delays, None)
            if delay is None or not is_retryable(error):
                raise
            logger.warning("%s failed (%s); retrying in %.1fs", func.__name__, type(error).__name__, delay)
            await asyncio.sleep(delay)


def retry_sync(func, *args, **kwargs):
    """Same as retry_async, for the few calls made at import time (before the event loop exists)."""
    delays = _retry_delays()
    while True:
        try:
            return func(*args, **kwargs)
        except Exception as error:
            delay = next(delays, None)
            if delay is None or not is_retryable(error):
                raise
            logger.warning("%s failed (%s); retrying in %.1fs", func.__name__, type(error).__name__, delay)
            time.sleep(delay)
