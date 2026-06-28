import time

from django.core.management.base import BaseCommand, CommandError

from medicine.services.blockchain_job_service import BlockchainJobService


class Command(BaseCommand):
    help = "Process pending blockchain write jobs."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=20)
        parser.add_argument("--once", action="store_true", help="Process one batch and exit.")
        parser.add_argument("--poll-interval", type=int, default=10)
        parser.add_argument(
            "--recover-stale-minutes",
            type=int,
            default=30,
            help="Move processing jobs older than this many minutes back to pending.",
        )
        parser.add_argument(
            "--quiet-if-idle",
            action="store_true",
            help="Do not print anything when there are no jobs or failures.",
        )

    def handle(self, *args, **options):
        service = BlockchainJobService()
        poll_interval = max(1, options["poll_interval"])

        try:
            while True:
                try:
                    summary = service.process_pending(
                        limit=options["limit"],
                        recover_stale_minutes=options["recover_stale_minutes"],
                    )
                    if not options["quiet_if_idle"] or self._has_activity(summary):
                        self.stdout.write(
                            "processed={processed} synced={synced} failed={failed} "
                            "recovered={recovered}".format(**summary)
                        )
                except Exception as exc:
                    if options["once"]:
                        raise CommandError(f"Blockchain job worker failed: {exc}") from exc
                    self.stderr.write(self.style.ERROR(f"Blockchain job worker error: {exc}"))

                if options["once"]:
                    break
                time.sleep(poll_interval)
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("Blockchain job worker stopped."))

    def _has_activity(self, summary):
        return any(
            summary.get(field, 0)
            for field in ("processed", "synced", "failed", "recovered")
        )
