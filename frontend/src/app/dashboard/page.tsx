import type { Metadata } from "next";
import { Dashboard } from "@/components/Dashboard";
import { JourneyBasket } from "@/components/JourneyBasket";

export const metadata: Metadata = { title: "My Trips" };

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-[80rem] space-y-6 px-3 py-4 sm:px-6 lg:px-0 lg:py-0">
      <Dashboard />
      {/* The basket lives on this device, so it works with or without an account. */}
      <JourneyBasket />
    </div>
  );
}
