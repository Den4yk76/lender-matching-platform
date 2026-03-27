import { Routes, Route } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import DashboardPage from "./pages/DashboardPage";
import NewApplicationPage from "./pages/NewApplicationPage";
import ApplicationDetailPage from "./pages/ApplicationDetailPage";
import LenderPoliciesPage from "./pages/LenderPoliciesPage";

export default function App() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/applications/new" element={<NewApplicationPage />} />
        <Route path="/applications/:id" element={<ApplicationDetailPage />} />
        <Route path="/lenders" element={<LenderPoliciesPage />} />
      </Routes>
    </AppLayout>
  );
}
