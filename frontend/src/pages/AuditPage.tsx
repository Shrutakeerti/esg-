import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import type { AuditLogEntry, PaginatedResponse } from "../types";

export default function AuditPage() {
  const { data: logs, isLoading } = useQuery({
    queryKey: ["audit"],
    queryFn: async () => {
      const res = await client.get<PaginatedResponse<AuditLogEntry>>("audit/");
      return res.data.results;
    },
  });

  if (isLoading) {
    return <p className="p-6">Loading audit trail...</p>;
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <h2 className="text-2xl font-bold mb-6">Audit Trail</h2>
      {!logs?.length ? (
        <p className="text-gray-500">No audit entries yet.</p>
      ) : (
        <div className="border rounded-lg overflow-hidden bg-white">
          <table className="w-full text-sm text-left">
            <thead className="bg-gray-50 text-gray-700 font-semibold">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Entity</th>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-mono text-xs">
                    {new Date(log.timestamp).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className={`px-2 py-1 rounded text-xs font-medium
                    ${
                      log.action === "APPROVE"
                        ? "bg-green-100 text-green-800"
                        : log.action === "REJECT"
                          ? "bg-red-100 text-red-800"
                          : "bg-gray-100"
                    }`}
                    >
                      {log.action}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {log.entity_type} #{log.entity_id.slice(0, 8)}
                  </td>
                  <td className="px-4 py-3">{log.user?.email || "System"}</td>
                  <td className="px-4 py-3 max-w-md truncate">
                    {log.reason ||
                      (log.after_state
                        ? JSON.stringify(log.after_state).slice(0, 100)
                        : "—")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
