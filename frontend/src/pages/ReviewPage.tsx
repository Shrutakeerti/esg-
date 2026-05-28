import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createColumnHelper } from "@tanstack/react-table";
import { DataTable } from "../components/DataTable";
import client from "../api/client";
import type { PaginatedResponse, RawDataRow } from "../types";

const columnHelper = createColumnHelper<RawDataRow>();

const STATUS_STYLES: Record<string, string> = {
  PENDING: "bg-gray-100 text-gray-800",
  VALID: "bg-green-100 text-green-800",
  INVALID: "bg-red-100 text-red-800",
  SUSPICIOUS: "bg-yellow-100 text-yellow-800",
  APPROVED: "bg-blue-100 text-blue-800",
  LOCKED: "bg-gray-200 text-gray-600",
};

export default function ReviewPage() {
  const [statusFilter, setStatusFilter] = useState<string>("SUSPICIOUS");
  const [selectedRows, setSelectedRows] = useState<Set<string>>(new Set());
  const queryClient = useQueryClient();

  const { data: rows, isLoading } = useQuery({
    queryKey: ["raw-rows", statusFilter],
    queryFn: async () => {
      const res = await client.get<PaginatedResponse<RawDataRow>>("raw-rows/", {
        params: { status: statusFilter },
      });
      return res.data.results;
    },
  });

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["raw-rows"] });
    queryClient.invalidateQueries({ queryKey: ["stats"] });
    queryClient.invalidateQueries({ queryKey: ["audit"] });
  };

  const approveMutation = useMutation({
    mutationFn: (id: string) => client.post(`raw-rows/${id}/approve/`),
    onSuccess: invalidate,
  });

  const rejectMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      client.post(`raw-rows/${id}/reject/`, { reason }),
    onSuccess: invalidate,
  });

  const bulkApproveMutation = useMutation({
    mutationFn: (ids: string[]) =>
      client.post("raw-rows/bulk_approve/", { ids }),
    onSuccess: () => {
      setSelectedRows(new Set());
      invalidate();
    },
  });

  const columns = [
    columnHelper.display({
      id: "select",
      header: "",
      cell: ({ row }) => (
        <input
          type="checkbox"
          checked={selectedRows.has(row.original.id)}
          onChange={(e) => {
            const next = new Set(selectedRows);
            if (e.target.checked) next.add(row.original.id);
            else next.delete(row.original.id);
            setSelectedRows(next);
          }}
        />
      ),
    }),
    columnHelper.accessor("row_number", { header: "Row #" }),
    columnHelper.accessor("source_type", { header: "Source" }),
    columnHelper.accessor("status", {
      header: "Status",
      cell: (info) => (
        <span
          className={`px-2 py-1 rounded-full text-xs font-medium ${STATUS_STYLES[info.getValue()] ?? ""}`}
        >
          {info.getValue()}
        </span>
      ),
    }),
    columnHelper.accessor("suspicion_reasons", {
      header: "Flags / Errors",
      cell: (info) => {
        const suspicions = info.row.original.suspicion_reasons;
        const errors = info.row.original.validation_errors;
        if (suspicions?.length) {
          return (
            <span className="text-xs text-yellow-800">
              {suspicions.join("; ")}
            </span>
          );
        }
        if (errors) {
          return (
            <span className="text-xs text-red-700">
              {JSON.stringify(errors)}
            </span>
          );
        }
        return "—";
      },
    }),
    columnHelper.accessor("normalized.activity_type", {
      header: "Activity",
      cell: (info) => info.getValue() || "—",
    }),
    columnHelper.accessor("normalized.scope_category", {
      header: "Scope",
      cell: (info) => {
        const val = info.getValue();
        return val ? `Scope ${val}` : "—";
      },
    }),
    columnHelper.accessor("normalized.quantity", {
      header: "Quantity",
      cell: (info) => {
        const val = info.getValue();
        return val ? `${val} ${info.row.original.normalized?.unit}` : "—";
      },
    }),
    columnHelper.accessor("normalized.co2e_kg", {
      header: "CO2e (kg)",
      cell: (info) => {
        const val = info.getValue();
        return val ? (
          <span className="font-mono font-semibold">
            {Number(val).toFixed(2)}
          </span>
        ) : (
          "—"
        );
      },
    }),
    columnHelper.display({
      id: "actions",
      header: "Actions",
      cell: ({ row }) => {
        const rowData = row.original;
        const canApprove = ["VALID", "SUSPICIOUS"].includes(rowData.status);
        const canReject = !["APPROVED", "LOCKED"].includes(rowData.status);

        return (
          <div className="flex gap-2 flex-wrap">
            <button
              type="button"
              disabled={!canApprove || approveMutation.isPending}
              onClick={() => approveMutation.mutate(rowData.id)}
              className="px-3 py-1 bg-black text-white text-sm rounded disabled:opacity-50"
            >
              Approve
            </button>
            <button
              type="button"
              disabled={!canReject || rejectMutation.isPending}
              onClick={() => {
                const reason = window.prompt("Rejection reason (optional):") ?? "";
                rejectMutation.mutate({ id: rowData.id, reason });
              }}
              className="px-3 py-1 border border-red-300 text-red-700 text-sm rounded hover:bg-red-50 disabled:opacity-50"
            >
              Reject
            </button>
            <button
              type="button"
              onClick={() =>
                alert(JSON.stringify(rowData.raw_data, null, 2))
              }
              className="px-3 py-1 border border-gray-300 text-sm rounded hover:bg-gray-50"
            >
              View Raw
            </button>
          </div>
        );
      },
    }),
  ];

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-4 mb-6">
        <h2 className="text-2xl font-bold">Review Queue</h2>
        <div className="flex gap-2 flex-wrap">
          {["PENDING", "VALID", "SUSPICIOUS", "INVALID", "APPROVED"].map(
            (s) => (
              <button
                key={s}
                type="button"
                onClick={() => setStatusFilter(s)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors
                ${statusFilter === s ? "bg-black text-white" : "bg-gray-100 hover:bg-gray-200"}`}
              >
                {s}
              </button>
            )
          )}
        </div>
      </div>

      {selectedRows.size > 0 && (
        <div className="mb-4 flex items-center gap-4">
          <span className="text-sm text-gray-600">
            {selectedRows.size} selected
          </span>
          <button
            type="button"
            onClick={() => bulkApproveMutation.mutate([...selectedRows])}
            disabled={bulkApproveMutation.isPending}
            className="px-4 py-2 bg-black text-white text-sm rounded disabled:opacity-50"
          >
            Bulk Approve
          </button>
        </div>
      )}

      {statusFilter === "SUSPICIOUS" && (
        <div className="mb-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-yellow-800">
          <strong>Suspicious rows detected</strong>
          <p className="text-sm mt-1">
            These rows have anomalies (outliers, unit mismatches, future dates).
            Review raw data carefully before approving.
          </p>
        </div>
      )}

      <DataTable data={rows || []} columns={columns} isLoading={isLoading} />
    </div>
  );
}
