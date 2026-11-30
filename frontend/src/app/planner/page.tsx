import type { Metadata } from "next";
import { NoLiveDataNotice } from "@/components/Notices";
import { PageBanner } from "@/components/PageBanner";
import { Planner } from "@/components/Planner";
import { T } from "@/components/T";
import { TAI } from "@/lib/tai-i18n";

export const metadata: Metadata = { title: "T-AI travel assistant" };

export default function PlannerPage() {
  return (
    <div className="mx-auto max-w-[80rem] space-y-5 px-3 py-4 sm:px-6 lg:px-0 lg:py-0">
      <PageBanner
        icon="ai"
        title="T-AI"
        accent={<T tr={TAI.bannerAccent} />}
        subtitle={<T tr={TAI.bannerSub} />}
      />
      <NoLiveDataNotice />
      <Planner />
    </div>
  );
}
