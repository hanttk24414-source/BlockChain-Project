from ..repository import BlockchainHashRepository, MedicineRepository
from .blockchain_service import BlockchainService


class BlockchainEventSyncService:
    def __init__(
        self,
        blockchain_service=None,
        event_repository=None,
        medicine_repository=None,
    ):
        self.blockchain_service = blockchain_service or BlockchainService()
        self.event_repository = event_repository or BlockchainHashRepository()
        self.medicine_repository = medicine_repository or MedicineRepository()

    def sync_status_events(self, from_block=None, to_block="latest", dry_run=False):
        effective_from_block = self._resolve_from_block(from_block)
        events = self.blockchain_service.get_status_events(
            from_block=effective_from_block,
            to_block=to_block,
        )

        created_count = 0
        existing_count = 0
        unmatched_lot_count = 0
        payloads = []

        for event in events:
            payload = self._event_document(event)
            if not payload.get("medicine_id"):
                unmatched_lot_count += 1
            payloads.append(payload)

            if dry_run:
                continue

            inserted = self.event_repository.upsert_event(payload)
            if inserted:
                created_count += 1
            else:
                existing_count += 1

        return {
            "from_block": effective_from_block,
            "to_block": to_block,
            "fetched": len(events),
            "created": created_count,
            "existing": existing_count,
            "unmatched_lots": unmatched_lot_count,
            "dry_run": dry_run,
            "events": payloads,
        }

    def _resolve_from_block(self, from_block):
        if from_block is not None:
            return int(from_block)

        latest_event = self.event_repository.find_latest_event()
        if latest_event and latest_event.get("block_number") is not None:
            return int(latest_event["block_number"])
        return 0

    def _event_document(self, event):
        payload = dict(event)
        payload.setdefault("event_name", "CapNhatTrangThai")
        payload["event_uid"] = self._event_uid(payload)

        medicine = self._medicine_for_event(payload)
        if medicine:
            payload["medicine_id"] = str(medicine.get("_id"))
            payload["batch_number"] = medicine.get("batch_number")
            payload["medicine_code"] = medicine.get("medicine_code")

        return payload

    def _medicine_for_event(self, payload):
        lot_id = payload.get("blockchain_lot_id") or payload.get("lot_id")
        if lot_id is None:
            return None
        return self.medicine_repository.find_by_blockchain_lot_id(lot_id)

    def _event_uid(self, payload):
        tx_hash = payload.get("tx_hash") or "no-tx"
        log_index = payload.get("log_index")
        if log_index is not None:
            return f"{tx_hash}:{log_index}"
        return (
            f"{tx_hash}:{payload.get('block_number')}:{payload.get('lot_id')}:"
            f"{payload.get('stage')}"
        )
