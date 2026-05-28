export interface IngestionRun {
  id: string;
  source_type: "SAP" | "UTILITY" | "TRAVEL";
  status: "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
  suspicious_rows: number;
  approved_rows: number;
  original_filename: string;
  started_at: string;
}

export interface RawDataRow {
  id: string;
  row_number: number;
  source_type: string;
  status:
    | "PENDING"
    | "VALID"
    | "INVALID"
    | "SUSPICIOUS"
    | "APPROVED"
    | "LOCKED";
  raw_data: Record<string, unknown>;
  validation_errors: Record<string, unknown> | null;
  suspicion_reasons: string[] | null;
  normalized?: NormalizedActivity;
  ingested_at: string;
}

export interface NormalizedActivity {
  id: string;
  activity_type: string;
  scope_category: "1" | "2" | "3";
  quantity: string;
  unit: string;
  co2e_kg: string | null;
  facility_code: string;
  approved_by: string | null;
  locked: boolean;
}

export interface DashboardStats {
  total_ingested: number;
  pending_review: number;
  suspicious: number;
  invalid: number;
  approved: number;
  locked: number;
  total_co2e: number;
}

export interface AuditLogEntry {
  id: string;
  action: string;
  entity_type: string;
  entity_id: string;
  timestamp: string;
  reason: string;
  after_state: Record<string, unknown> | null;
  user: { email: string } | null;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
