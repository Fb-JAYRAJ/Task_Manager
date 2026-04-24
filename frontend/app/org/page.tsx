"use client";

import { useState } from "react";
import { API } from "@/lib/api";
import { useRouter } from "next/navigation";

export default function Org() {
  const [name, setName] = useState("");
  const router = useRouter();

  const createOrg = async () => {
    const res = await API.post("/create-org", null, {
      params: { name },
    });

    localStorage.setItem("token", res.data.access_token);
    router.push("/dashboard");
  };

  return (
    <div className="p-10 max-w-md mx-auto">
      <h1 className="text-2xl font-bold mb-4">Create Organization</h1>

      <input
        className="border p-2 rounded w-full"
        placeholder="Organization Name"
        onChange={(e) => setName(e.target.value)}
      />

      <button
        onClick={createOrg}
        className="bg-black text-white px-4 py-2 mt-3 rounded w-full">
        Create
      </button>
    </div>
  );
}
