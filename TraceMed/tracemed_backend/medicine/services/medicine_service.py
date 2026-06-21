from django.utils import timezone
from pymongo.errors import DuplicateKeyError

from ..constants import DEFAULT_MEDICINE_STATUS
from ..repository import MedicineRepository
from .blockchain_service import (
    BlockchainConfigError,
    BlockchainTransactionError,
    create_lot_on_chain,
    is_blockchain_enabled,
)
from .results import ServiceResult


class DuplicateMedicineBatch(Exception):
    pass


class MedicineRolePermissionDenied(Exception):
    pass


class MedicineService:
    def __init__(self, repository=None):
        self.repository = repository or MedicineRepository()

    def create_medicine(self, validated_data, actor_roles=None):
        data = dict(validated_data)
        data.setdefault("status", DEFAULT_MEDICINE_STATUS)
        data.setdefault("blockchain_hash", "")
        data.setdefault("blockchain_sync_status", "disabled")
        data.setdefault("blockchain_error", "")
        data["timestamp"] = timezone.now()

        if (
            is_blockchain_enabled()
            and actor_roles is not None
            and "manufacturer" not in set(actor_roles)
        ):
            raise MedicineRolePermissionDenied(
                "Only a manufacturer can create a blockchain lot"
            )

        if self.repository.find_by_batch_number(data["batch_number"]):
            raise DuplicateMedicineBatch("Medicine batch_number already exists")

        try:
            medicine_id = self.repository.create(data)
        except DuplicateKeyError as exc:
            raise DuplicateMedicineBatch(self._duplicate_message(exc)) from exc

        response_data = {"id": medicine_id}
        if not is_blockchain_enabled():
            return ServiceResult(response_data, "Medicine added successfully")

        try:
            blockchain_result = create_lot_on_chain(data)
        except (BlockchainConfigError, BlockchainTransactionError) as exc:
            blockchain_update = {
                "blockchain_sync_status": "failed",
                "blockchain_error": str(exc),
            }
            self.repository.update_by_id(medicine_id, blockchain_update)
            response_data.update(blockchain_update)
            return ServiceResult(
                response_data,
                "Medicine added, but blockchain sync failed",
            )

        blockchain_update = {
            "blockchain_hash": blockchain_result["tx_hash"],
            "blockchain_lot_id": blockchain_result["lot_id"],
            "blockchain_sync_status": "synced",
            "blockchain_error": "",
        }
        self.repository.update_by_id(medicine_id, blockchain_update)
        response_data.update(blockchain_update)
        return ServiceResult(response_data, "Medicine added successfully")

    def _duplicate_message(self, exc):
        key_pattern = (getattr(exc, "details", None) or {}).get("keyPattern", {})
        if "medicine_code" in key_pattern:
            return "Medicine medicine_code already exists"
        if "batch_number" in key_pattern:
            return "Medicine batch_number already exists"
        return "Medicine batch_number or medicine_code already exists"
