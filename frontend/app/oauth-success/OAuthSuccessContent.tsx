"use client";

import { useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";

export default function OAuthSuccessContent() {
  const router = useRouter();
  const params = useSearchParams();

  useEffect(() => {
    const token = params.get("token");

    if (token) {
      localStorage.setItem("token", token);

      // Optional: decode to check org
      try {
        const payload = JSON.parse(atob(token.split(".")[1]));

        if (!payload.organization_id) {
          router.push("/org");
        } else {
          router.push("/dashboard");
        }
      } catch {
        router.push("/dashboard");
      }
    }
  }, [params, router]);

  return <p>Logging you in...</p>;
}
