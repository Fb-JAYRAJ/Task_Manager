"use client";

import { useState } from "react";
import { API } from "@/lib/api";
import { useRouter } from "next/navigation";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();

  const handleLogin = async () => {
    try {
      const res = await API.post("/login", null, {
        params: { email, password },
      });

      const token = res.data.access_token;
      localStorage.setItem("token", token);

      const payload = JSON.parse(atob(token.split(".")[1]));

      if (!payload.organization_id) {
        router.push("/org");
      } else {
        router.push("/dashboard");
      }
    } catch (err) {
      alert("Login failed");
    }
  };

  return (
    <div className="flex flex-col gap-4 p-10 max-w-md mx-auto">
      <h1 className="text-2xl font-bold">Login</h1>

      <input
        placeholder="Email"
        className="border p-2 rounded"
        onChange={(e) => setEmail(e.target.value)}
      />

      <input
        placeholder="Password"
        type="password"
        className="border p-2 rounded"
        onChange={(e) => setPassword(e.target.value)}
      />

      <button onClick={handleLogin} className="bg-black text-white p-2 rounded">
        Login
      </button>

      {/* 🔥 Google OAuth Button */}
      <button
        onClick={() =>
          (window.location.href = "http://localhost:8001/auth/google")
        }
        className="bg-red-500 text-white p-2 rounded">
        Continue with Google
      </button>
    </div>
  );
}
