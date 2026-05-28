import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import client from "../api/client";

const SOURCE_CONFIG = {
  SAP: {
    label: "SAP Fuel & Procurement",
    color: "bg-blue-100 text-blue-800",
    accept: ".csv,.xlsx",
  },
  UTILITY: {
    label: "Utility Electricity",
    color: "bg-green-100 text-green-800",
    accept: ".csv",
  },
  TRAVEL: {
    label: "Corporate Travel",
    color: "bg-purple-100 text-purple-800",
    accept: ".csv",
  },
};

export default function IngestPage() {
  const [sourceType, setSourceType] =
    useState<keyof typeof SOURCE_CONFIG>("SAP");
  const [file, setFile] = useState<File | null>(null);
  const queryClient = useQueryClient();

  const uploadMutation = useMutation({
    mutationFn: async (formData: FormData) => {
      const res = await client.post("ingestion/", formData);
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["stats"] });
      queryClient.invalidateQueries({ queryKey: ["raw-rows"] });
    },
  });

  const handleUpload = () => {
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    formData.append("source_type", sourceType);
    uploadMutation.mutate(formData);
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-6">Data Ingestion</h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        {(Object.keys(SOURCE_CONFIG) as Array<keyof typeof SOURCE_CONFIG>).map(
          (key) => (
            <button
              key={key}
              type="button"
              onClick={() => setSourceType(key)}
              className={`p-4 rounded-lg border-2 text-center font-semibold transition-all
              ${sourceType === key ? "border-black shadow-md" : "border-gray-200 hover:border-gray-400"}
              ${SOURCE_CONFIG[key].color}`}
            >
              {SOURCE_CONFIG[key].label}
            </button>
          )
        )}
      </div>

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center mb-4 bg-white">
        <input
          type="file"
          accept={SOURCE_CONFIG[sourceType].accept}
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="hidden"
          id="file-upload"
        />
        <label
          htmlFor="file-upload"
          className="cursor-pointer text-blue-600 hover:text-blue-800"
        >
          {file
            ? file.name
            : `Drop ${SOURCE_CONFIG[sourceType].label} file here or click to browse`}
        </label>
      </div>

      <button
        type="button"
        onClick={handleUpload}
        disabled={!file || uploadMutation.isPending}
        className="w-full bg-black text-white py-3 rounded-lg font-semibold disabled:opacity-50"
      >
        {uploadMutation.isPending ? "Uploading..." : "Start Ingestion"}
      </button>

      {uploadMutation.isError && (
        <div className="mt-4 p-4 bg-red-50 text-red-800 rounded-lg">
          Upload failed:{" "}
          {(
            uploadMutation.error as {
              response?: { data?: { error?: string } };
            }
          )?.response?.data?.error ?? "Check file format and try again."}
        </div>
      )}

      {uploadMutation.isSuccess && (
        <div className="mt-4 p-4 bg-green-50 text-green-800 rounded-lg">
          {uploadMutation.data.status === "FAILED"
            ? `Ingestion failed: ${JSON.stringify(uploadMutation.data.error_log)}`
            : uploadMutation.data.status === "COMPLETED"
              ? `Ingestion complete (${uploadMutation.data.total_rows} rows). Check Review queue.`
              : `Processing run ${uploadMutation.data.id}… Check Review queue shortly.`}
        </div>
      )}
    </div>
  );
}
