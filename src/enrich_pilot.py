# Enrich the pilot seeds with Pyktok. Same logic as notebooks/03_enrich_pyktok.ipynb, without the prototyping guard.
#
# The seed list is split into N_PARTS equal interleaved parts so that several collectors can run in
# parallel, one per Terminal tab, each writing its own output file. Run from the project folder with
# the Anaconda Python and caffeinate (keeps the Mac awake):
#   cd ~/Desktop/ma_thesis
#   caffeinate -i ~/opt/anaconda3/bin/python src/enrich_pilot.py --part 1 --of 3 --label pilot_30d
#   caffeinate -i ~/opt/anaconda3/bin/python src/enrich_pilot.py --part 2 --of 3   (second tab)
#   caffeinate -i ~/opt/anaconda3/bin/python src/enrich_pilot.py --part 3 --of 3   (third tab)
#
# Full history (13 Nov 2026): build seeds_full.json with notebooks/02b_full_history_seeds.ipynb, then use
# --label full in all three tabs. Common-window videos (priority 1) come first in every part.
#
# Stop with Ctrl+C. Restarting the same command continues where it stopped: finished videos are
# skipped (across all part files and all window labels), videos that ended in a technical error are retried.

import json
import time
import random
import os
import sys
import glob
import argparse
import re
import pyktok as pyk

# ---------------------------------------------------------------- parameters
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENRICHED_DIR = os.path.join(PROJECT_DIR, 'data_enriched')
OUT_PATTERN = os.path.join(ENRICHED_DIR, 'videos_*.jsonl')   # all output files, all windows and parts

BROWSER = 'chrome'      # browser whose cookies Pyktok uses
PAUSE_MIN = 0.5         # seconds, politeness pause after each request (TikTok itself takes ~5 s per page)
PAUSE_MAX = 1.5
REPORT_EVERY = 100      # print progress every N videos
MAX_ITEMS = None        # None = all remaining seeds; set a number to limit a run
# Pattern for the start of an output line: {"video_id": "...", ..., "status": "..."
HEAD_RE = re.compile(r'\{"video_id": "(\d+)".*?"status": "(\w+)"')


# ---------------------------------------------------------------- functions
def load_seeds(seed_file):
    # One JSON object per line.
    seeds = []
    f = open(seed_file, 'r')
    for line in f:
        seeds.append(json.loads(line))
    f.close()
    return seeds


def load_done_ids(out_pattern):
    # Video IDs with a final result ('ok', 'not_available' or 'dark_post') in ANY output file.
    # 'error' records are retried.
    # Speed-up for the full run: video_id and status sit at the start of every record, so we only
    # read the first 400 characters of each line instead of parsing the whole record (raw JSON is large).
    done_ids = set()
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
        f.close()
    return done_ids


def extract_fields(item):
    # Flat dictionary with the fields we use most. Every lookup is guarded so a missing key gives None.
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
    # Keep the whole record except the streaming/download URLs, which are large and expire anyway.
    pruned = dict(item)
    video = item.get('video', {})
    keep_video_keys = ['id', 'duration', 'height', 'width', 'ratio', 'format', 'definition', 'videoQuality']
    pruned['video'] = {k: video[k] for k in keep_video_keys if k in video}
    return pruned


def fetch_video(seed):
    # Request one video and return a record with status 'ok', 'not_available' or 'error'.
    record = {'video_id': seed['video_id'],
              'url_used': seed['video_url'],
              'fetched_at': int(time.time()),
              'status': None,
              'status_code': None,
              'error': None,
              'fields': None,
              'raw': None}
    try:
        tt_json = pyk.alt_get_tiktok_json(seed['video_url'])
        if tt_json is None:
            record['status'] = 'error'
            record['error'] = 'no JSON in page'
            return record
        detail = tt_json['__DEFAULT_SCOPE__']['webapp.video-detail']
        record['status_code'] = detail.get('statusCode')
        item = detail.get('itemInfo', {}).get('itemStruct')
        if item is not None and item.get('id'):
            record['status'] = 'ok'
            record['fields'] = extract_fields(item)
            record['raw'] = prune_raw(item)
        elif record['status_code'] == 10240:
            # TikTok's own label for a paid advertisement that is not published on a profile.
            record['status'] = 'dark_post'
            record['error'] = detail.get('statusMsg')
        elif record['status_code'] not in [None, 0]:
            record['status'] = 'not_available'
            record['error'] = detail.get('statusMsg')
        else:
            record['status'] = 'error'
            record['error'] = 'no itemStruct and no status code'
    except Exception as e:
        record['status'] = 'error'
        record['error'] = f'{type(e).__name__}: {e}'
    return record


def run_collection(todo, out_file, max_items=None, pause_min=1.5, pause_max=3.0, report_every=100):
    # Open the output file in APPEND mode: existing records are kept.
    f = open(out_file, 'a')
    counter = 0
    consecutive_errors = 0
    long_pauses = 0
    status_counts = {}
    t_start = time.time()

    for seed in todo:
        if max_items is not None and counter >= max_items:
            break

        record = fetch_video(seed)
        f.write(json.dumps(record) + '\n')
        f.flush()
        counter += 1
        status_counts[record['status']] = status_counts.get(record['status'], 0) + 1

        # Blocking protection: 10 consecutive errors -> pause 10 minutes; 3 such pauses in a row -> stop.
        if record['status'] == 'error':
            consecutive_errors += 1
        else:
            consecutive_errors = 0
            long_pauses = 0
        if consecutive_errors >= 10:
            long_pauses += 1
            if long_pauses >= 3:
                print('30 consecutive errors: stopping. Check the connection / TikTok block and restart later.', flush=True)
                break
            print(f'10 consecutive errors: pausing 10 minutes (pause {long_pauses}/3)...', flush=True)
            time.sleep(600)
            consecutive_errors = 0

        if counter % report_every == 0:
            rate = (time.time() - t_start) / counter
            remaining_h = rate * (len(todo) - counter) / 3600
            print(f'{time.strftime("%H:%M:%S")} {counter}/{len(todo)} done | {rate:.1f} s/video | '
                  f'~{remaining_h:.1f} h remaining | {status_counts}', flush=True)

        time.sleep(random.uniform(pause_min, pause_max))

    f.close()
    print(f'Finished: {counter} videos processed in this run. Status counts: {status_counts}', flush=True)
    return status_counts


# ---------------------------------------------------------------- main
if __name__ == '__main__':
    # Which part of the seed list this collector handles: --part k --of n (defaults: 1 of 1 = everything).
    parser = argparse.ArgumentParser()
    parser.add_argument('--part', type=int, default=1)
    parser.add_argument('--of', type=int, default=1)
    # Window label: reads seeds_<label>.json and writes videos_<label>_part<k>of<n>.jsonl.
    parser.add_argument('--label', type=str, default='pilot_30d')
    args = parser.parse_args()
    SEED_FILE = os.path.join(ENRICHED_DIR, f'seeds_{args.label}.json')
    out_file = os.path.join(ENRICHED_DIR, f'videos_{args.label}_part{args.part}of{args.of}.jsonl')

    pyk.specify_browser(BROWSER)
    seeds = load_seeds(SEED_FILE)
    # Interleaved split keeps every part sorted most-viewed first: part k takes seeds k-1, k-1+n, k-1+2n, ...
    my_seeds = seeds[(args.part - 1)::args.of]
    done_ids = load_done_ids(OUT_PATTERN)
    todo = [s for s in my_seeds if s['video_id'] not in done_ids]
    print(f'Part {args.part} of {args.of}: {len(my_seeds)} seeds, {len(done_ids)} done in all parts, '
          f'{len(todo)} to do. Output: {out_file}', flush=True)
    if not todo:
        print('Nothing to do.')
        sys.exit(0)
    try:
        run_collection(todo, out_file, max_items=MAX_ITEMS, pause_min=PAUSE_MIN, pause_max=PAUSE_MAX,
                       report_every=REPORT_EVERY)
    except KeyboardInterrupt:
        print('\nStopped by user. Restart the same command to continue.', flush=True)
