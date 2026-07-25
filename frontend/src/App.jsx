import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./features/dashboard/Dashboard";
import ComplaintList from "./features/complaints/ComplaintList";
import ComplaintForm from "./features/complaints/ComplaintForm";
import ComplaintDetail from "./features/complaints/ComplaintDetail";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="complaints" element={<ComplaintList />} />
        <Route path="complaints/new" element={<ComplaintForm />} />
        <Route path="complaints/:id" element={<ComplaintDetail />} />
      </Route>
    </Routes>
  );
}
