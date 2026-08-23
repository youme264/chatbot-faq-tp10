import { useState, useRef, useEffect } from "react";
import { Send, Plus, MessageSquare, Loader2, FileText } from "lucide-react";
import { askQuestion } from "./api";

function confidenceLabel(score) {
  if (score >= 0.5) return { text: "Confiance élevée", color: "bg-green-100 text-green-700" };
  if (score >= 0.2) return { text: "Confiance moyenne", color: "bg-amber-100 text-amber-700" };
  return { text: "Confiance faible", color: "bg-red-100 text-red-700" };
}

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    const question = input.trim();
    setInput("");
    setMessages((p) => [...p, { role: "user", content: question }]);
    setLoading(true);

    try {
      const r = await askQuestion(question);
      setMessages((p) => [...p, { role: "assistant", ...r }]);
      setHistory((h) => [{ question, id: Date.now() }, ...h]);
    } catch {
      setMessages((p) => [...p, { role: "assistant", reponse: "Une erreur est survenue.", error: true }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex h-screen bg-white text-gray-900">
      <aside className="w-64 bg-gray-50 border-r border-gray-200 flex flex-col">
        <div className="p-3">
          <button
            onClick={() => setMessages([])}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg border border-gray-300 hover:bg-gray-100 text-sm font-medium"
          >
            <Plus size={16} /> Nouvelle conversation
          </button>
        </div>
        <div className="flex-1 overflow-y-auto px-2">
          <p className="text-xs text-gray-400 px-2 py-2 uppercase tracking-wide">Historique</p>
          {history.map((h) => (
            <div key={h.id} className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-gray-100 text-sm text-gray-700">
              <MessageSquare size={14} className="shrink-0 text-gray-400" />
              <span className="truncate">{h.question}</span>
            </div>
          ))}
        </div>
        <div className="p-3 border-t border-gray-200 text-xs text-gray-400">
          FAQ Curriculum — Étape 1
        </div>
      </aside>

      <main className="flex-1 flex flex-col">
        <div className="flex-1 overflow-y-auto">
          {messages.length === 0 ? (
            <div className="h-full flex items-center justify-center text-center">
              <div>
                <h1 className="text-2xl font-semibold text-gray-700 mb-2">
                  Assistant Curriculum Éducation de Base
                </h1>
                <p className="text-gray-400 text-sm">
                  Pose une question sur le guide pédagogique Langue et Communication
                </p>
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto py-8 px-4 space-y-6">
              {messages.map((m, i) => (
                <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                      m.role === "user"
                        ? "bg-blue-600 text-white"
                        : m.error
                        ? "bg-red-50 text-red-700 border border-red-200"
                        : "bg-gray-100 text-gray-900"
                    }`}
                  >
                    <p className="whitespace-pre-wrap text-sm leading-relaxed">
                      {m.role === "user" ? m.content : m.reponse}
                    </p>

                    {m.role === "assistant" && !m.error && (
                      <div className="mt-3 pt-3 border-t border-gray-300/60 space-y-2">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className={`text-xs px-2 py-0.5 rounded-full ${confidenceLabel(m.confiance).color}`}>
                            {confidenceLabel(m.confiance).text} ({m.confiance})
                          </span>
                          <span className="text-xs bg-white border border-gray-300 rounded-full px-2 py-0.5 text-gray-600 flex items-center gap-1">
                            <FileText size={11} /> Page {m.page_source}
                          </span>
                        </div>
                        <details className="text-xs text-gray-600">
                          <summary className="cursor-pointer hover:text-gray-900">Voir le passage source</summary>
                          <p className="mt-2 p-2 bg-white rounded border border-gray-200 whitespace-pre-wrap">
                            {m.passage_source}
                          </p>
                        </details>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 rounded-2xl px-4 py-3 flex items-center gap-2 text-gray-500 text-sm">
                    <Loader2 size={14} className="animate-spin" /> Recherche dans le document...
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>
          )}
        </div>

        <div className="border-t border-gray-200 p-4">
          <div className="max-w-3xl mx-auto flex items-end gap-2 bg-gray-50 border border-gray-300 rounded-2xl px-4 py-2">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Pose ta question sur le curriculum..."
              rows={1}
              className="flex-1 bg-transparent resize-none outline-none text-sm py-2 max-h-32"
            />
            <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              className="p-2 rounded-full bg-blue-600 text-white disabled:opacity-30 hover:bg-blue-700 transition"
            >
              <Send size={16} />
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;