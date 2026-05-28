import { NavLink, Route, Routes } from "react-router-dom";
import clsx from "clsx";
import AuditPage from "./pages/AuditPage";
import DashboardPage from "./pages/DashboardPage";
import IngestPage from "./pages/IngestPage";
import ReviewPage from "./pages/ReviewPage";

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  clsx(
    "text-sm font-medium pb-1 border-b-2",
    isActive
      ? "border-black text-black"
      : "border-transparent text-gray-500 hover:text-gray-800"
  );

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="border-b bg-white">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <h1 className="text-lg font-bold">Breathe ESG</h1>
          <nav className="flex gap-6">
            <NavLink to="/" end className={navLinkClass}>
              Dashboard
            </NavLink>
            <NavLink to="/ingest" className={navLinkClass}>
              Ingest
            </NavLink>
            <NavLink to="/review" className={navLinkClass}>
              Review
            </NavLink>
            <NavLink to="/audit" className={navLinkClass}>
              Audit
            </NavLink>
          </nav>
        </div>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/ingest" element={<IngestPage />} />
          <Route path="/review" element={<ReviewPage />} />
          <Route path="/audit" element={<AuditPage />} />
        </Routes>
      </main>
    </div>
  );
}
