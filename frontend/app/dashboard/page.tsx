"use client";

import { useEffect, useState } from "react";
import { API } from "@/lib/api";
import { jwtDecode } from "jwt-decode";

export default function Dashboard() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [orgId, setOrgId] = useState("");
  const [orgName, setOrgName] = useState("");

  const [currentOrg, setCurrentOrg] = useState<string | null>(null);
  const [role, setRole] = useState("");

  const loadUser = () => {
    const token = localStorage.getItem("token");
    if (!token) return;

    try {
      const decoded: any = jwtDecode(token);
      setCurrentOrg(decoded.organization_id);
      setRole(decoded.role);
    } catch {
      setCurrentOrg(null);
      setRole("");
    }
  };

  const fetchTasks = async () => {
    try {
      const res = await API.get("/tasks");
      setTasks(res.data);
    } catch {
      setTasks([]);
    }
  };

  const fetchLogs = async () => {
    try {
      const res = await API.get("/logs");
      setLogs(res.data);
    } catch {
      setLogs([]);
    }
  };

  const createTask = async () => {
    if (!title) return alert("Title required");

    try {
      await API.post("/tasks", null, {
        params: { title, description },
      });

      setTitle("");
      setDescription("");
      fetchTasks();
    } catch {
      alert("Join org first");
    }
  };

  const deleteTask = async (id: string) => {
    try {
      await API.delete(`/tasks/${id}`);
      fetchTasks();
    } catch {
      alert("Delete failed");
    }
  };

  const updateStatus = async (id: string, status: string) => {
    try {
      await API.put(`/tasks/${id}`, null, {
        params: { status },
      });
      fetchTasks();
    } catch {
      alert("Update failed");
    }
  };

  const joinOrg = async () => {
    if (!orgId) return alert("Enter org ID");

    try {
      const res = await API.post("/join-org", null, {
        params: { org_id: orgId },
      });

      localStorage.setItem("token", res.data.access_token);

      loadUser();
      fetchTasks();

      alert("Joined org");
    } catch {
      alert("Invalid org ID");
    }
  };

  const createOrg = async () => {
    if (!orgName) return alert("Enter org name");

    try {
      const res = await API.post("/create-org", null, {
        params: { name: orgName },
      });

      localStorage.setItem("token", res.data.access_token);

      loadUser();

      alert("Org created");
    } catch {
      alert("Failed to create org");
    }
  };

  useEffect(() => {
    loadUser();
    fetchTasks();
    fetchLogs();
  }, []);

  return (
    <div className="p-10 max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Dashboard</h1>

      <div className="mb-6 text-sm text-gray-600">
        Org: <span className="font-semibold">{currentOrg || "None"}</span> |
        Role: <span className="font-semibold">{role}</span>
      </div>

      <div className="mb-6 border p-4 rounded">
        <h2 className="font-semibold mb-2">Create Organization</h2>
        <div className="flex gap-2">
          <input
            value={orgName}
            onChange={(e) => setOrgName(e.target.value)}
            placeholder="Org name"
            className="border p-2 rounded w-full"
          />
          <button
            onClick={createOrg}
            className="bg-green-600 text-white px-4 rounded">
            Create
          </button>
        </div>
      </div>

      <div className="mb-6 border p-4 rounded">
        <h2 className="font-semibold mb-2">Join Organization</h2>
        <div className="flex gap-2">
          <input
            value={orgId}
            onChange={(e) => setOrgId(e.target.value)}
            placeholder="Org ID"
            className="border p-2 rounded w-full"
          />
          <button
            onClick={joinOrg}
            className="bg-blue-600 text-white px-4 rounded">
            Join
          </button>
        </div>
      </div>

      <div className="mb-6 border p-4 rounded flex flex-col gap-2">
        <h2 className="font-semibold">Create Task</h2>

        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Title"
          className="border p-2 rounded"
        />

        <input
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Description"
          className="border p-2 rounded"
        />

        <button
          onClick={createTask}
          className="bg-black text-white py-2 rounded">
          Add Task
        </button>
      </div>

      <div className="flex flex-col gap-3 mb-6">
        {tasks.length === 0 && (
          <p className="text-gray-500 text-sm">No tasks</p>
        )}

        {tasks.map((t) => (
          <div
            key={t.id}
            className="border p-4 rounded flex justify-between items-center">
            <div>
              <h2 className="font-bold">{t.title}</h2>
              <p className="text-sm text-gray-600">{t.description}</p>

              <select
                value={t.status}
                onChange={(e) => updateStatus(t.id, e.target.value)}
                className="mt-2 border rounded p-1 text-sm">
                <option value="pending">Pending</option>
                <option value="in-progress">In Progress</option>
                <option value="done">Done</option>
              </select>
            </div>

            <button onClick={() => deleteTask(t.id)} className="text-red-500">
              Delete
            </button>
          </div>
        ))}
      </div>

      <div>
        <h2 className="font-semibold mb-2">Activity Logs</h2>

        {logs.length === 0 && <p className="text-gray-500 text-sm">No logs</p>}

        {logs.map((l) => (
          <div key={l.id} className="text-sm text-gray-600 border-b py-1">
            {l.action} → Task: {l.task_id}
          </div>
        ))}
      </div>
    </div>
  );
}
