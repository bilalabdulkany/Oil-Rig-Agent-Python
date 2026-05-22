const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

export async function uploadFile(file: File) {
  const form = new FormData();
  form.append('file', file);
  const res = await fetch(`${API_BASE}/api/upload`, { method: 'POST', body: form });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function sendMessage(session_id: string, message: string) {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id, message })
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function confirm(session_id: string, validation_token: string, approved = true, correction?: string) {
  const res = await fetch(`${API_BASE}/api/confirm`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id, validation_token, approved, correction })
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
