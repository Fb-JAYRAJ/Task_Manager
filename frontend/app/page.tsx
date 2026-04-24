"use client";

import { useRouter } from "next/navigation";

export default function Home() {
  const router = useRouter();

  return (
    <div className="flex flex-col items-center justify-center h-screen gap-4">
      <h1 className="text-4xl font-bold">Task Manager 🚀</h1>

      <button
        onClick={() => router.push("/login")}
        className="bg-black text-white px-6 py-2 rounded">
        Go to Login
      </button>
    </div>
  );
}
