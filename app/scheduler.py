from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from app.main_scrape import run_scrape_job


def main() -> None:
    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_scrape_job,
        trigger=CronTrigger(hour=3, minute=0),  # every day at 03:00
        id="daily_scrape",
        replace_existing=True,
    )
    print("Scheduler started. Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")


if __name__ == "__main__":
    main()