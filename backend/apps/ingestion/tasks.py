import os
import threading
import traceback

import pandas as pd
from django.utils import timezone
from django.utils.module_loading import import_string

from apps.ingestion.models import IngestionRun, RawDataRow


def is_serverless_runtime() -> bool:
    return bool(os.getenv("VERCEL_REGION"))


class _NamedFile:
    """Wrap a file handle with a filename for parser format detection."""

    def __init__(self, fp, name: str):
        self._fp = fp
        self.name = name

    def read(self, *args, **kwargs):
        return self._fp.read(*args, **kwargs)

    def seek(self, *args, **kwargs):
        return self._fp.seek(*args, **kwargs)


PARSER_MAP = {
    "SAP": "apps.ingestion.parsers.sap_parser.SAPParser",
    "UTILITY": "apps.ingestion.parsers.utility_parser.UtilityParser",
    "TRAVEL": "apps.ingestion.parsers.travel_parser.TravelParser",
}


def normalize_row(raw_row_id: str):
    from apps.normalization.services import NormalizationService

    NormalizationService().normalize(raw_row_id)


def process_ingestion_run(run_id: str):
    run = IngestionRun.objects.get(id=run_id)
    run.status = "PROCESSING"
    run.save(update_fields=["status"])

    try:
        parser_class = import_string(PARSER_MAP[run.source_type])
        parser = parser_class()

        with run.file.open("rb") as f:
            named = _NamedFile(f, run.original_filename)
            if named.name.lower().endswith((".csv", ".xlsx")):
                if named.name.lower().endswith(".csv"):
                    preview = pd.read_csv(named, encoding="utf-8-sig", nrows=0)
                else:
                    preview = pd.read_excel(named, engine="openpyxl", nrows=0)
                named.seek(0)
                headers = [str(c).strip().upper() for c in preview.columns]
                if not parser.validate_headers(headers):
                    raise ValueError(
                        f"Unrecognized {run.source_type} file columns. "
                        f"Expected headers like {list(parser.COLUMN_MAP.keys())[:5]}..."
                    )
            rows = parser.parse(named)

        run.total_rows = len(rows)
        run.save(update_fields=["total_rows"])

        batch_size = 500
        raw_rows = []

        for i, row in enumerate(rows, 1):
            raw_rows.append(
                RawDataRow(
                    tenant=run.tenant,
                    ingestion_run=run,
                    source_type=run.source_type,
                    row_number=i,
                    raw_data=row,
                    file_name=run.original_filename,
                )
            )

            if len(raw_rows) >= batch_size:
                RawDataRow.objects.bulk_create(raw_rows)
                raw_rows = []

        if raw_rows:
            RawDataRow.objects.bulk_create(raw_rows)

        for raw_row in RawDataRow.objects.filter(ingestion_run=run):
            normalize_row(str(raw_row.id))

        run.status = "COMPLETED"
        run.completed_at = timezone.now()
        run.save(update_fields=["status", "completed_at"])

    except Exception as exc:
        run.status = "FAILED"
        run.completed_at = timezone.now()
        run.error_log = {"error": str(exc), "traceback": traceback.format_exc()}
        run.save(update_fields=["status", "completed_at", "error_log"])


def enqueue_ingestion_run(run_id: str):
    """
    Local: background thread. Vercel/serverless: synchronous — the worker
    freezes after the HTTP response, so daemon threads never finish.
    """
    if is_serverless_runtime():
        process_ingestion_run(run_id)
        return

    thread = threading.Thread(
        target=process_ingestion_run,
        args=(run_id,),
        daemon=True,
        name=f"ingestion-{run_id}",
    )
    thread.start()
