"""Shared per-service pacing. Only provider names and timestamps are persisted."""
import math
import os
import sqlite3
import time
from email.utils import parsedate_to_datetime
from pathlib import Path

RPM = {'wiley': 5, 'elsevier': 12, 'springer': 6, 'crossref': 20, 'europepmc': 12}

class CoolingDown(ValueError):
    pass

def deadline(service, status, headers, now):
    ends = []
    retry = headers.get('Retry-After', '')
    if retry:
        try:
            ends.append(now + int(retry) if retry.isascii() and retry.isdigit()
                        else parsedate_to_datetime(retry).timestamp())
        except (ValueError, OverflowError, TypeError):
            pass
    if service == 'elsevier' and (status == 429 or headers.get('X-RateLimit-Remaining') == '0'
                                  or 'QUOTA_EXCEEDED' in headers.get('X-ELS-Status', '')):
        try:
            ends.append(float(headers.get('X-RateLimit-Reset', '')))
        except ValueError:
            pass
        if (headers.get('X-RateLimit-Remaining') == '0' or 'QUOTA_EXCEEDED' in headers.get('X-ELS-Status', '')) and not any(t > now and math.isfinite(t) for t in ends):
            ends.append(now + 7*86400)
    if status == 429:
        ends.append(now + 600)
    return max((t for t in ends if math.isfinite(t) and t > now), default=0)

def gate(service, *, until=None):
    folder = Path.home()/'.paper-fetch'
    folder.mkdir(mode=0o700, exist_ok=True)
    rpm = int(os.getenv('PAPER_FETCH_'+service.upper()+'_RPM', RPM[service]))
    if not 1 <= rpm <= RPM[service]:
        raise ValueError(f'{service} RPM must be 1..{RPM[service]}')
    while True:
        db = sqlite3.connect(folder/'rate.sqlite3', timeout=30)
        try:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS pacing (service TEXT PRIMARY KEY, sent REAL, blocked REAL)')
            db.execute('INSERT OR IGNORE INTO pacing VALUES (?,0,0)', (service,))
            sent, blocked = db.execute('SELECT sent,blocked FROM pacing WHERE service=?',(service,)).fetchone()
            now = time.time()
            if until is not None:
                db.execute('UPDATE pacing SET blocked=max(blocked,?) WHERE service=?',(until,service))
                db.commit()
                return
            if blocked > now:
                raise CoolingDown(f'{service} 限流：至少等待 {math.ceil(blocked-now)} 秒后再试。')
            delay = sent + 60/rpm - now
            if delay <= 0:
                db.execute('UPDATE pacing SET sent=? WHERE service=?',(now,service))
                db.commit()
                return
        finally:
            db.close()
        time.sleep(min(delay, 60))
