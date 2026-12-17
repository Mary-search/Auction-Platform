import time
from django.core.management.base import BaseCommand
from bids.services import sync_auction_states


class Command(BaseCommand):
    help = "Transition auction lot & session states and automatically close expired auctions."

    def add_arguments(self, parser):
        parser.add_argument(
            "--loop",
            action="store_true",
            help="Run continuously in a worker loop until interrupted.",
        )
        parser.add_argument(
            "--interval",
            type=int,
            default=15,
            help="Polling interval in seconds when --loop is set (default: 15).",
        )

    def handle(self, *args, **options):
        run_loop = options["loop"]
        interval = max(2, options["interval"])

        while True:
            stats = sync_auction_states()
            self.stdout.write(
                f"Sync complete — activated={stats['activated']}, "
                f"ending_soon={stats['ending_soon']}, sold={stats['sold']}, unsold={stats['unsold']}"
            )
            if not run_loop:
                break
            time.sleep(interval)
