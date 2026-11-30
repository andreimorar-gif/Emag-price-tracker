import argparse
import sys
import time

from dotenv import load_dotenv

from tracker import db
from tracker.checker import run_check
from tracker.exceptions import TrackerException
from tracker.scraper import clean_product_url, get_price


def command_init(conn,args):
    db.init_db(conn)
    print("Database ready.")

def command_add(conn,args):
    url = clean_product_url(args.url)
    user_id = db.get_or_create_user(conn,args.email)
    product_id = db.get_or_create_product(conn,url)
    db.track(conn,user_id,product_id,args.target)
    print(f"Tracking product {product_id} for {args.email}.")
    print("Run 'python main.py check' to get its first price.")

def command_remove(conn,args):
    db.untrack(conn,args.email,args.product_id)
    print("Removed.")

def command_list(conn,args):
    rows = db.list_tracked(conn)
    if len(rows) == 0:
        print("No tracked products.")
        return
    for row in rows:
        name = row["name"] or row["url"]
        print(f"[{row['id']}] {row['email']} | {name[:50]} | now {row['last_price']} | "
              f"lowest {row['min_price']} | target {row['target_price']}")

def command_history(conn,args):
    rows = db.history(conn,args.product_id)
    if len(rows) == 0:
        print("No prices recorded for this product.")
        return
    for row in rows:
        line = f"{row['checked_at']} {row['price']}"
        if not row["in_stock"]:
            line += " OUT OF STOCK"
        print(line)



def command_check(conn,args):
    run_check(conn)

def command_run(conn,args):
    from apscheduler.schedulers.background import BackgroundScheduler

    def scheduler_check():
        run_check(db.connect())

    scheduler = BackgroundScheduler(timezone="Europe/Bucharest")
    scheduler.add_job(scheduler_check,"cron", hour="8,20")
    print("Scheduler running: checks at 08:00 and 20:00. Press CTRL+C to stop.")
    scheduler.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.shutdown()
        print("Stopped.")

def command_debug(conn,args):
    url = clean_product_url(args.url)
    print(get_price(url))



def build_parser():
    parser = argparse.ArgumentParser(description="Emag prices tracker")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init",help="create the tables")

    add = commands.add_parser("add",help="starts tracking a product")
    add.add_argument("email")
    add.add_argument("url")
    #target is optional, without it args.target is None so you get alerts at every price change
    add.add_argument("--target", type=float, help="only alert at or below this price")

    commands.add_parser("list",help="show tracked products")

    history = commands.add_parser("history",help="price history of one product")
    history.add_argument("product_id",type=int)

    remove = commands.add_parser("remove",help="stop tracking a product")
    remove.add_argument("email")
    remove.add_argument("product_id",type=int)

    commands.add_parser("check",help="check all prices now")
    commands.add_parser("run",help="checks automatically twice a day")

    debug = commands.add_parser("debug",help="see what the scraper finds in a page")
    debug.add_argument("url")

    return parser

COMMANDS = {
    "init": command_init,
    "add": command_add,
    "list": command_list,
    "history": command_history,
    "remove": command_remove,
    "check": command_check,
    "debug": command_debug,
    "run": command_run,
}

def main():
    load_dotenv()
    args=build_parser().parse_args()

    try:
        conn = db.connect()
        db.init_db(conn)
        COMMANDS[args.command](conn,args)
    except TrackerException as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()