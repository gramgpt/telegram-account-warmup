"""Прогрев Telegram-аккаунтов через API GramGPT — по этапам, только stdlib.

    export GRAMGPT_API_KEY=ggk_live_...         # панель → Настройки → API-ключи
    python warmup.py read 101 102 103           # этап 1: только чтение, dry run
    python warmup.py read 101 102 --launch      # то же, запуск по-настоящему
    python warmup.py active 101 102 --launch    # этап 2: реакции, сторис, группы

Docs: https://gramgpt.io/api/v1/docs/?lang=ru
"""

import json
import os
import sys
import urllib.error
import urllib.request
import uuid

STAGES = {
    # Дни 1–2 после отлёжки: чтение каналов и бытовые действия, ≤5 в час, ≤15 в день.
    "read": {
        "warming_intensity": "careful",
        "custom_limits": True,
        "max_actions_per_hour": 5,
        "max_actions_per_day": 15,
        "enable_reactions": False,
        "enable_stories": False,
        "enable_groups": False,
        "enable_contact_sync": False,
        "enable_use_saved_messages": False,
        "random_breaks": True,
    },
    # Дальше: нагрузку наращивает сама система по возрасту аккаунта.
    "active": {
        "warming_intensity": "normal",
        "auto_adapt_intensity": True,
        "enable_reactions": True,
        "enable_stories": True,
        "enable_groups": True,
        "random_breaks": True,
    },
}

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 2 or args[0] not in STAGES:
    sys.exit(__doc__)
key = os.environ.get("GRAMGPT_API_KEY") or sys.exit("set GRAMGPT_API_KEY=ggk_live_...")

body = {
    "account_ids": [int(a) for a in args[1:]],
    "duration_minutes": 60,
    "config": {**STAGES[args[0]], "timezone": os.environ.get("TZ_NAME", "Europe/Moscow")},
    "dry_run": "--launch" not in sys.argv,
    "skip_unavailable": True,
    "tags": ["warmup", args[0]],
}
req = urllib.request.Request(
    "https://gramgpt.io/api/v1/tools/launch_warming/",
    data=json.dumps(body).encode(),
    headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    },
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
except urllib.error.HTTPError as e:
    res = json.load(e)
print(json.dumps(res, ensure_ascii=False, indent=2))
