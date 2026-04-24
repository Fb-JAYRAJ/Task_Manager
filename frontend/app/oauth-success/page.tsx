"use client";

import { Suspense } from "react";
import OAuthSuccessContent from "./OAuthSuccessContent";

export default function Page() {
  return (
    <Suspense fallback={<p>Logging you in...</p>}>
      <OAuthSuccessContent />
    </Suspense>
  );
}
