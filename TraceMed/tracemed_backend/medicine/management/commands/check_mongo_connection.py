import re

from django.core.management.base import BaseCommand, CommandError
from pymongo import DESCENDING

from medicine.db import get_client, get_db, get_mongo_db_name, get_mongo_uri


WATCHED_COLLECTIONS = (
    "medicines",
    "medicine_records",
    "blockchain_jobs",
    "blockchain_hashes",
    "blockchain_sync_state",
)


def mask_mongo_uri(uri):
    if not uri:
        return ""
    return re.sub(r"(mongodb(?:\\+srv)?://[^:/@]+:)([^@]+)(@)", r"\1*****\3", uri)


class Command(BaseCommand):
    help = "Print the MongoDB connection, collections, and TraceMed document counts."

    def add_arguments(self, parser):
        parser.add_argument(
            "--latest",
            action="store_true",
            help="Print the newest medicine summary.",
        )

    def handle(self, *args, **options):
        try:
            client = get_client()
            db = get_db()
            client.admin.command("ping")
        except RuntimeError as exc:
            raise CommandError(str(exc)) from exc

        self.stdout.write(f"MONGO_URI={mask_mongo_uri(get_mongo_uri())}")
        self.stdout.write(f"MONGO_DB_NAME={get_mongo_db_name()}")
        self.stdout.write(f"connected_db={db.name}")
        self.stdout.write("collections=" + ", ".join(sorted(db.list_collection_names())))

        for collection_name in WATCHED_COLLECTIONS:
            count = db[collection_name].count_documents({})
            self.stdout.write(f"{collection_name}={count}")

        if options["latest"]:
            medicine = db["medicines"].find_one(
                {},
                sort=[("created_at", DESCENDING), ("_id", DESCENDING)],
            )
            if not medicine:
                self.stdout.write("latest_medicine=None")
                return

            self.stdout.write(
                "latest_medicine="
                f"id={medicine.get('_id')} "
                f"batch={medicine.get('batch_number')} "
                f"code={medicine.get('medicine_code')} "
                f"name={medicine.get('name')} "
                f"created_at={medicine.get('created_at')}"
            )
