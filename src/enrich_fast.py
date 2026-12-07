# Fast Pyktok-style enrichment of the full donation history (13 Nov 2026).
#
# Same input (seeds_<label>.json) and same output format (one JSON record per video in
# data_enriched/videos_<label>_fast.jsonl) as src/enrich_pilot.py, so notebook 10 reads all files in the same way.
# What is new, following Javier's note "Speeding Up TikTok Metadata Scraping" (6 Nov 2026):
#   - ONE process with 8 threads instead of three Terminal tabs (several copies only share TikTok's limit)
#   - one kept-alive connection pool (requests.Session) instead of a new connection per video
#   - an adaptive delay instead of a fixed 0.5 to 1.5 s sleep: faster while TikTok answers, slower when it blocks
#   - chunks of 1,000 videos handled as each request finishes (no waiting for the slowest one)
#   - a video that failed with a technical error in 3 separate runs is given up (not retried forever)
#   - 50 failed page loads in a row are treated as a TikTok block: that chunk's errors are not counted, the
#     script waits 60 minutes and tries those videos again (14 Nov: added so it keeps going overnight)
#
# Nothing already collected is requested again: every video with a final status (ok, not_available,
# dark_post) in ANY data_enriched/videos_*.jsonl file is skipped, including the pilot rounds.
#
# Run from the project folder, in ONE Terminal tab (stop the old collectors first):
#   cd ~/Desktop/ma_thesis
#   caffeinate -i ~/opt/anaconda3/bin/python src/enrich_fast.py --label full
# Stop with Ctrl+C (not by closing the window); restart the same command to continue.

import json
import re
import os
import sys
import glob
import time
import random
import threading
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

# ---------------------------------------------------------------- parameters
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENRICHED_DIR = os.path.join(PROJECT_DIR, 'data_enriched')
OUT_PATTERN = os.path.join(ENRICHED_DIR, 'videos_*.jsonl')   # all output files, all windows and runs

WORKERS = 8               # parallel requests; raise in small steps (10, 12) only if the delay stays near 0
CHUNK = 1000              # videos per chunk; results are on disk after every chunk
ERROR_RUN_LIMIT = 3       # give up on a video after a technical error in this many runs
BLOCK_STREAK = 50         # 50 failed page loads in a row = TikTok is blocking: pause, then try again
BLOCK_WAIT_MIN = 60       # minutes to wait after a block before trying again
MAX_BLOCK_PAUSES = 6      # stop after this many blocks in a row without a good chunk in between
USE_BROWSER_COOKIES = True   # start the session with Chrome's TikTok cookies, as pyk.specify_browser did
MAX_ITEMS = None          # None = all remaining seeds; set a number (e.g. 2000) for a first test run

# Same request headers as pyktok 0.0.31 uses, so TikTok sees the same kind of request as in the pilots.
HEADERS = {'Accept-Encoding': 'gzip, deflate',
           'Accept-Language': 'en-US,en;q=0.8',
           'Upgrade-Insecure-Requests': '1',
           'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/56.0.2924.87 Safari/537.36',
           'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
           'Cache-Control': 'max-age=0',
           'Connection': 'keep-alive'}

# The page data sits in one <script> tag; a regular expression finds it faster than BeautifulSoup.
SCRIPT_RE = re.compile(r'<script[^>]*id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', re.DOTALL)
# Start of an output line, used to read video_id and status without parsing the large raw record.
HEAD_RE = re.compile(r'\{"video_id": "(\d+)".*?"status": "(\w+)"')


# ---------------------------------------------------------------- connection
def make_session():
    # One session shared by all threads: each thread keeps its connection open between videos.
    session = requests.Session()
    session.headers.update(HEADERS)
    adapter = requests.adapters.HTTPAdapter(pool_connections=WORKERS, pool_maxsize=WORKERS)
    session.mount('https://', adapter)
    if USE_BROWSER_COOKIES:
        try:
            import browser_cookie3                     # installed together with pyktok
            session.cookies.update(browser_cookie3.chrome(domain_name='.tiktok.com'))
            print('Chrome TikTok cookies loaded into the session.', flush=True)
        except Exception as e:
            print(f'Could not load Chrome cookies ({type(e).__name__}); continuing without them.', flush=True)
    return session


class Throttle:
    # One delay shared by all threads: shrinks by 0.02 s after every success (floor 0),
    # grows x1.6 after a failure (ceiling 8 s) and pauses all threads 5 s.
    def __init__(self, start=0.25, floor=0.0, ceiling=8.0, cooldown=5.0):
        self.delay = start
        self.floor = floor
        self.ceiling = ceiling
        self.cooldown = cooldown
        self.pause_until = 0.0
        self.lock = threading.Lock()

    def wait(self):
        with self.lock:
            delay, pause_until = self.delay, self.pause_until
        time.sleep(max(0.0, pause_until - time.time()))                 # wait out a block pause
        time.sleep(delay + random.uniform(0, max(0.05, delay / 2)))     # small random jitter

    def success(self):
        with self.lock:
            self.delay = max(self.floor, self.delay - 0.02)

    def blocked(self):
        with self.lock:
            self.delay = min(self.ceiling, max(self.delay, 0.2) * 1.6)
            self.pause_until = time.time() + self.cooldown


# ---------------------------------------------------------------- reading earlier results
def load_seeds(seed_file):
    # One JSON object per line, already in priority order (common window first, most-viewed first).
    seeds = []
    f = open(seed_file, 'r')
    for line in f:
        seeds.append(json.loads(line))
    f.close()
    return seeds


def load_finished_ids(out_pattern, error_run_limit):
    # Videos to skip: a final status in any output file, or a technical error in error_run_limit runs.
    done_ids = set()
    error_runs = {}
    for out_file in glob.glob(out_pattern):
        f = open(out_file, 'r')
        for line in f:
            match = HEAD_RE.match(line[:400])
            if match is None:                       # unexpected layout: fall back to a full parse
                record = json.loads(line)
                video_id, status = record['video_id'], record['status']
            else:
                video_id, status = match.group(1), match.group(2)
            if status in ['ok', 'not_available', 'dark_post']:
                done_ids.add(video_id)
            elif status == 'error':
                error_runs[video_id] = error_runs.get(video_id, 0) + 1
        f.close()
    given_up = {v for v, n in error_runs.items() if n >= error_run_limit and v not in done_ids}
    return done_ids, given_up


# ---------------------------------------------------------------- one video
def extract_fields(item):
    # Identical to src/enrich_pilot.py: flat dictionary with the fields we use most.
    fields = {}
    fields['create_time'] = item.get('createTime')
    fields['duration_s'] = item.get('video', {}).get('duration')
    fields['description'] = item.get('desc')
    fields['hashtags'] = [c.get('title') for c in item.get('challenges', []) if c.get('title')]
    fields['is_ad'] = item.get('isAd')
    fields['author_id'] = item.get('author', {}).get('id')
    fields['author_username'] = item.get('author', {}).get('uniqueId')
    fields['author_verified'] = item.get('author', {}).get('verified')
    fields['author_followers'] = item.get('authorStats', {}).get('followerCount')
    stats = item.get('stats', {})
    fields['play_count'] = stats.get('playCount')
    fields['digg_count'] = stats.get('diggCount')
    fields['share_count'] = stats.get('shareCount')
    fields['comment_count'] = stats.get('commentCount')
    fields['collect_count'] = stats.get('collectCount')
    music = item.get('music', {})
    fields['music_title'] = music.get('title')
    fields['music_original'] = music.get('original')
    fields['is_image_post'] = 'imagePost' in item
    return fields


def prune_raw(item):
    # Identical to src/enrich_pilot.py: keep the record except the large, expiring video URLs.
    pruned = dict(item)
    video = item.get('video', {})
    keep_video_keys = ['id', 'duration', 'height', 'width', 'ratio', 'format', 'definition', 'videoQuality']
    pruned['video'] = {k: video[k] for k in keep_video_keys if k in video}
    return pruned


def parse_page(html):
    # Return the page JSON, or None when the page has no data (block, captcha, network problem).
    match = SCRIPT_RE.search(html)
    if match is None:
        return None
    return json.loads(match.group(1))


def fetch_video(seed, session, throttle):
    # Request one video. Status: ok, not_available, dark_post (permanent) or error (retried next run).
    throttle.wait()
    record = {'video_id': seed['video_id'],
              'url_used': seed['video_url'],
              'fetched_at': int(time.time()),
              'status': None,
              'status_code': None,
              'error': None,
              'fields': None,
              'raw': None}
    try:
        response = session.get(seed['video_url'], timeout=20)
        tt_json = parse_page(response.text)
    except Exception as e:
        tt_json = None
        record['error'] = f'{type(e).__name__}: {e}'
    if tt_json is None:
        throttle.blocked()                           # no page data at all: slow everyone down
        record['status'] = 'error'
        if record['error'] is None:
            record['error'] = 'no JSON in page'
        return record

    throttle.success()                               # the page loaded, so TikTok is answering
    detail = tt_json.get('__DEFAULT_SCOPE__', {}).get('webapp.video-detail', {})
    record['status_code'] = detail.get('statusCode')
    item = detail.get('itemInfo', {}).get('itemStruct')
    if item is not None and item.get('id'):
        record['status'] = 'ok'
        record['fields'] = extract_fields(item)
        record['raw'] = prune_raw(item)
    elif record['status_code'] == 10240:
        record['status'] = 'dark_post'               # TikTok's label for an ad not published on a profile
        record['error'] = detail.get('statusMsg')
    elif record['status_code'] not in [None, 0]:
        record['status'] = 'not_available'           # deleted, private or region-locked: never retried
        record['error'] = detail.get('statusMsg')
    else:
        record['status'] = 'error'
        record['error'] = 'no itemStruct and no status code'
    return record


# ---------------------------------------------------------------- the loop
def run_collection(todo, out_file, blocked_file, session, throttle):
    # Process the seeds chunk by chunk. Only this main thread writes to the files.
    status_counts = {}
    processed = 0
    paused_s = 0                                     # seconds spent waiting out blocks (left out of the speed)
    block_pauses = 0                                 # blocks in a row without a good chunk in between
    t_start = time.time()
    pending = list(todo)                             # seeds still to request; blocked ones are put back
    position = 0                                     # where the next chunk starts in 'pending'
    f = open(out_file, 'a')                          # append mode: earlier records are kept
    pool = ThreadPoolExecutor(WORKERS)
    try:
        while position < len(pending):
            chunk = pending[position:position + CHUNK]
            position += len(chunk)
            futures = [pool.submit(fetch_video, seed, session, throttle) for seed in chunk]
            records = []
            streak = 0                               # failed page loads in a row
            longest_streak = 0
            for future in as_completed(futures):     # handle each video as soon as it finishes
                record = future.result()
                records.append(record)
                if record['status'] == 'error' and record['status_code'] is None:
                    streak += 1                      # no page data at all
                else:
                    streak = 0
                longest_streak = max(longest_streak, streak)

            n_errors = sum(1 for r in records if r['status'] == 'error')
            if longest_streak >= BLOCK_STREAK:
                # TikTok is blocking. Keep the good records, log the errors separately
                # (so they do not count towards giving up), wait, and put those videos back in the queue.
                for r in records:
                    if r['status'] != 'error':
                        f.write(json.dumps(r) + '\n')
                g = open(blocked_file, 'a')
                for r in records:
                    if r['status'] == 'error':
                        g.write(json.dumps(r) + '\n')
                g.close()
                f.flush()
                for r in records:
                    if r['status'] != 'error':
                        processed += 1
                        status_counts[r['status']] = status_counts.get(r['status'], 0) + 1
                block_pauses += 1
                print(f'{time.strftime("%H:%M:%S")} {longest_streak} failed page loads in a row ({n_errors} errors in this chunk): '
                      f'TikTok seems to block (block {block_pauses} of max {MAX_BLOCK_PAUSES} in a row).', flush=True)
                if block_pauses >= MAX_BLOCK_PAUSES:
                    print('Still blocked after several pauses. Stopping. Wait a few hours, then restart the same command.', flush=True)
                    break
                # Put the videos that failed back right after this chunk, so they are tried again first.
                error_ids = {r['video_id'] for r in records if r['status'] == 'error'}
                retry = [seed for seed in chunk if seed['video_id'] in error_ids]
                pending = pending[:position] + retry + pending[position:]
                print(f'Waiting {BLOCK_WAIT_MIN} minutes, then trying again ({len(retry)} videos put back in the queue). '
                      f'Ctrl+C stops safely.', flush=True)
                time.sleep(BLOCK_WAIT_MIN * 60)
                paused_s += BLOCK_WAIT_MIN * 60
                throttle.delay = 0.25                # start gently again after the pause
                continue

            for r in records:
                f.write(json.dumps(r) + '\n')
                status_counts[r['status']] = status_counts.get(r['status'], 0) + 1
            f.flush()                                # this chunk is safely on disk
            processed += len(records)
            block_pauses = 0                         # a good chunk: reset the block counter

            rate = processed / max(1, time.time() - t_start - paused_s)
            remaining_h = (len(todo) - processed) / rate / 3600
            print(f'{time.strftime("%H:%M:%S")} {processed}/{len(todo)} done | {rate:.2f} videos/s | '
                  f'delay {throttle.delay:.2f} s | ~{remaining_h:.1f} h remaining | {status_counts}', flush=True)
    except KeyboardInterrupt:
        print('\nStopped by user. The current chunk is not saved; restart the same command to continue.', flush=True)
        pool.shutdown(wait=False, cancel_futures=True)
        f.close()
        return status_counts
    pool.shutdown(wait=True)
    f.close()
    print(f'Finished this run: {processed} videos. Status counts: {status_counts}', flush=True)
    return status_counts


# ---------------------------------------------------------------- main
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', type=str, default='full')     # reads seeds_<label>.json
    args = parser.parse_args()
    seed_file = os.path.join(ENRICHED_DIR, f'seeds_{args.label}.json')
    out_file = os.path.join(ENRICHED_DIR, f'videos_{args.label}_fast.jsonl')
    blocked_file = os.path.join(ENRICHED_DIR, f'blocked_log_{args.label}.jsonl')   # not read by notebook 04

    seeds = load_seeds(seed_file)
    done_ids, given_up = load_finished_ids(OUT_PATTERN, ERROR_RUN_LIMIT)
    todo = [s for s in seeds if s['video_id'] not in done_ids and s['video_id'] not in given_up]
    if MAX_ITEMS is not None:
        todo = todo[:MAX_ITEMS]
    n_priority1 = sum(1 for s in todo if s.get('priority') == 1)
    print(f'{len(seeds)} seeds | {len(done_ids)} already finished | {len(given_up)} given up after '
          f'{ERROR_RUN_LIMIT} error runs | {len(todo)} to do ({n_priority1} in the common window)', flush=True)
    print(f'Output: {out_file} | workers: {WORKERS} | chunk: {CHUNK}', flush=True)
    if not todo:
        print('Nothing to do.')
        sys.exit(0)

    session = make_session()
    throttle = Throttle()
    run_collection(todo, out_file, blocked_file, session, throttle)
