from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from data_store import refresh_sample_data


def start_scheduler():
    scheduler = BackgroundScheduler()

    # 设定每日三次抓取：早/中/晚（可根据需要微调）
    # 08:00, 13:00, 20:00
    scheduler.add_job(lambda: _job('08:00'), 'cron', hour=8, minute=0)
    scheduler.add_job(lambda: _job('13:00'), 'cron', hour=13, minute=0)
    scheduler.add_job(lambda: _job('20:00'), 'cron', hour=20, minute=0)

    scheduler.start()
    return scheduler


def _job(tag):
    now = datetime.now().isoformat()
    print(f"[scheduler] run refresh_sample_data at {now} ({tag})")
    refresh_sample_data()
