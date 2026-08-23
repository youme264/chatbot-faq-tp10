const API_URL = import.meta.env.PROD ? "/api" : "http://127.0.0.1:8000/api";

export async function askQuestion(question) {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error("Erreur lors de l'envoi de la question");
  return res.json();
}