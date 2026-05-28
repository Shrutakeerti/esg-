import { useQuery } from "@tanstack/react-query";
import client from "../api/client";
import type { DashboardStats } from "../types";

function StatCard({
  label,
  value,
  highlight,
}: {
  label: string;
  value: number | string;
  highlight?: string;
}) {
  return (
    <div className="bg-white border rounded-lg p-5">
      <p className="text-sm text-gray-500">{label}</p>
      <p className={`text-2xl font-bold mt-1 ${highlight ?? ""}`}>{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery<DashboardStats>({
    queryKey: ["stats"],
    queryFn: async () => {
      const res = await client.get("stats/");
      return res.data;
    },
    refetchInterval: 10000,
  });

  if (isLoading) {
    return <p className="p-6">Loading dashboard...</p>;
  }

  if (error) {
    return (
      <p className="p-6 text-red-600">
        Failed to load stats. Ensure backend is running with tenant demo.
      </p>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <h2 className="text-2xl font-bold mb-6">Review Dashboard</h2>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Total ingested" value={data?.total_ingested ?? 0} />
        <StatCard
          label="Pending review"
          value={data?.pending_review ?? 0}
          highlight="text-gray-700"
        />
        <StatCard
          label="Suspicious"
          value={data?.suspicious ?? 0}
          highlight="text-yellow-700"
        />
        <StatCard
          label="Invalid"
          value={data?.invalid ?? 0}
          highlight="text-red-700"
        />
        <StatCard
          label="Approved"
          value={data?.approved ?? 0}
          highlight="text-green-700"
        />
        <StatCard label="Locked" value={data?.locked ?? 0} />
        <StatCard
          label="Total CO2e (kg)"
          value={(data?.total_co2e ?? 0).toFixed(2)}
          highlight="text-blue-700"
        />
      </div>
      <p className="text-sm text-gray-500">
        Upload data from Ingest, then review suspicious or valid rows before
        they are locked for audit.
      </p>
    </div>
  );
}
