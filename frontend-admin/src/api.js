const API_URL = import.meta.env.PROD ? "/api" : "http://127.0.0.1:8000/api";

export async function getDocumentInfo() {
  const res = await fetch(`${API_URL}/admin/document`);
  if (!res.ok) throw new Error("Erreur chargement document");
  return res.json();
}

export async function getChunks(limit = 100, offset = 0) {
  const res = await fetch(`${API_URL}/admin/chunks?limit=${limit}&offset=${offset}`);
  if (!res.ok) throw new Error("Erreur chargement chunks");
  return res.json();
}

export async function askQuestion(question) {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error("Erreur");
  return res.json();
}

export async function getConversations() {
  const res = await fetch(`${API_URL}/admin/conversations`);
  if (!res.ok) throw new Error("Erreur chargement conversations");
  return res.json();
}

export async function getConversationDetail(id) {
  const res = await fetch(`${API_URL}/admin/conversations/${id}`);
  if (!res.ok) throw new Error("Erreur chargement détail");
  return res.json();
}

export async function getStats() {
  const res = await fetch(`${API_URL}/admin/stats`);
  if (!res.ok) throw new Error("Erreur chargement stats");
  return res.json();
}