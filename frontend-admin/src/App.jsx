import { useState, useEffect } from "react";
import {
  FileText, Layers, FlaskConical, History, Loader2,
  ChevronLeft, ChevronRight, Search, Cpu, CheckCircle2, Trophy,
} from "lucide-react";
import {
  getDocumentInfo, getChunks, askQuestion,
  getConversations, getConversationDetail, getStats,
} from "./api";

function confColor(c) {
  if (c >= 0.5) return "bg-green-100 text-green-700";
  if (c >= 0.2) return "bg-amber-100 text-amber-700";
  return "bg-red-100 text-red-700";
}

function Center({ children }) {
  return <div className="flex items-center justify-center gap-2 h-64 text-gray-400 text-sm">{children}</div>;
}

function Stat({ label, value }) {
  return (
    <div className="border border-gray-200 rounded-xl p-4">
      <p className="text-xs text-gray-400 uppercase tracking-wide">{label}</p>
      <p className="text-2xl font-semibold mt-1">{value}</p>
    </div>
  );
}

function MiniStat({ label, value }) {
  return (
    <div className="bg-gray-50 border border-gray-200 rounded-lg px-2 py-1.5">
      <p className="text-gray-400 uppercase text-[10px] tracking-wide">{label}</p>
      <p className="font-semibold text-gray-800">{value}</p>
    </div>
  );
}

function Field({ label, value }) {
  return (
    <div>
      <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">{label}</p>
      <p className="text-sm border border-gray-200 rounded-lg p-3">{value}</p>
    </div>
  );
}

function NavBtn({ icon, label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition text-left ${
        active ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-100"
      }`}
    >
      {icon} {label}
    </button>
  );
}

function Step({ num, icon, titre, sous, children, last }) {
  return (
    <div className="relative pl-10 pb-6">
      {!last && <div className="absolute left-[13px] top-8 bottom-0 w-px bg-gray-200" />}
      <div className="absolute left-0 top-0 w-7 h-7 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs font-semibold">
        {num}
      </div>
      <div className="flex items-center gap-2 text-sm font-medium text-gray-900">
        {icon} {titre}
      </div>
      <p className="text-xs text-gray-500 mt-1">{sous}</p>
      {children}
    </div>
  );
}

function TraceDetail({ conv }) {
  const t = conv.trace || {};
  const candidats = t.etape_2_qa?.candidats || [];

  return (
    <div className="max-w-3xl">
      <h3 className="text-lg font-semibold mb-1">{conv.question}</h3>
      <p className="text-xs text-gray-400 mb-6">
        {conv.created_at ? new Date(conv.created_at).toLocaleString("fr-FR") : ""}
      </p>

      <div className="bg-green-50 border border-green-200 rounded-xl p-4 mb-6">
        <p className="text-xs uppercase tracking-wide text-green-700 mb-1">
          Reponse retournee a l utilisateur
        </p>
        <p className="text-sm text-gray-900">{conv.reponse}</p>
        <div className="flex items-center gap-2 mt-2">
          <span className={`text-xs px-2 py-0.5 rounded-full ${confColor(conv.confiance)}`}>
            Confiance {conv.confiance}
          </span>
          <span className="text-xs bg-white border border-gray-300 rounded-full px-2 py-0.5 text-gray-600">
            Page {conv.page_source}
          </span>
        </div>
      </div>

      <h4 className="font-semibold text-sm mb-3">Traitement de la reponse, etape par etape</h4>

      <Step
        num={1}
        icon={<Search size={15} />}
        titre="Recherche des passages candidats"
        sous={`${t.etape_1_retrieval?.methode || "TF-IDF"} - top ${t.etape_1_retrieval?.top_k ?? "?"} passages retenus`}
      />

      <Step
        num={2}
        icon={<Cpu size={15} />}
        titre="Extraction de la reponse sur chaque candidat"
        sous={`Modele : ${t.etape_2_qa?.modele || "-"}`}
      >
        <div className="space-y-2 mt-3">
          {candidats.map((c) => (
            <div
              key={c.rang}
              className={`border rounded-lg p-3 ${c.retenu ? "border-green-400 bg-green-50" : "border-gray-200"}`}
            >
              <div className="flex items-center gap-2 mb-2 flex-wrap">
                <span className="text-xs bg-gray-100 rounded-full px-2 py-0.5 text-gray-600">
                  Candidat {c.rang}
                </span>
                <span className="text-xs text-gray-500">Page {c.page}</span>
                <span className="text-xs text-gray-500">TF-IDF {c.score_tfidf}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full ${confColor(c.score_qa)}`}>
                  QA {c.score_qa}
                </span>
                {c.retenu && (
                  <span className="text-xs bg-green-600 text-white rounded-full px-2 py-0.5 flex items-center gap-1">
                    <Trophy size={10} /> retenu
                  </span>
                )}
              </div>
              <p className="text-sm text-gray-900 mb-2">
                <span className="text-gray-400">Reponse extraite : </span>
                {c.reponse_extraite || "aucune"}
              </p>
              <details className="text-xs text-gray-600">
                <summary className="cursor-pointer hover:text-gray-900">Voir le passage complet</summary>
                <p className="mt-2 p-2 bg-white rounded border border-gray-200 whitespace-pre-wrap">
                  {c.passage}
                </p>
              </details>
            </div>
          ))}
        </div>
      </Step>

      <Step
        num={3}
        icon={<CheckCircle2 size={15} />}
        titre="Selection de la reponse finale"
        sous={`Critere : ${t.etape_3_selection?.critere || "-"} - candidat ${t.etape_3_selection?.rang_retenu ?? "-"} retenu`}
        last
      />
    </div>
  );
}

function HistoriqueView() {
  const [convs, setConvs] = useState([]);
  const [stats, setStats] = useState(null);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const refresh = () => {
      getConversations().then(setConvs).catch(() => {});
      getStats().then(setStats).catch(() => {});
    };
    refresh();
    const t = setInterval(refresh, 5000);
    return () => clearInterval(t);
  }, []);

  const open = async (id) => {
    setLoading(true);
    try {
      setSelected(await getConversationDetail(id));
    } catch {
      setSelected(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-full">
      <div className="w-80 border-r border-gray-200 overflow-y-auto shrink-0">
        <div className="p-4 border-b border-gray-200">
          <h2 className="font-semibold text-sm mb-2">Questions des utilisateurs</h2>
          {stats && (
            <div className="grid grid-cols-2 gap-2 text-xs">
              <MiniStat label="Total" value={stats.total} />
              <MiniStat label="Conf moy" value={stats.confiance_moyenne} />
              <MiniStat label="Conf elevee" value={stats.confiance_elevee} />
              <MiniStat label="Conf faible" value={stats.confiance_faible} />
            </div>
          )}
        </div>
        {convs.length === 0 && (
          <p className="p-4 text-sm text-gray-400">Aucune question posee pour l instant.</p>
        )}
        {convs.map((c) => (
          <button
            key={c.id}
            onClick={() => open(c.id)}
            className={`w-full text-left px-4 py-3 border-b border-gray-100 hover:bg-gray-50 ${
              selected?.id === c.id ? "bg-blue-50" : ""
            }`}
          >
            <p className="text-sm font-medium text-gray-800 truncate">{c.question}</p>
            <div className="flex items-center gap-2 mt-1">
              <span className={`text-xs px-2 py-0.5 rounded-full ${confColor(c.confiance)}`}>
                {c.confiance}
              </span>
              <span className="text-xs text-gray-400">Page {c.page_source}</span>
            </div>
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-6">
        {loading ? (
          <Center><Loader2 className="animate-spin" size={18} /> Chargement</Center>
        ) : !selected ? (
          <Center>Selectionne une question pour voir le traitement complet.</Center>
        ) : (
          <TraceDetail conv={selected} />
        )}
      </div>
    </div>
  );
}

function DocumentView() {
  const [info, setInfo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDocumentInfo().then(setInfo).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading) return <Center><Loader2 className="animate-spin" size={18} /> Chargement</Center>;
  if (!info) return <Center>Impossible de charger les informations du document.</Center>;

  return (
    <div className="max-w-3xl mx-auto py-10 px-6 overflow-y-auto h-full">
      <h2 className="text-xl font-semibold mb-1">Document indexe</h2>
      <p className="text-sm text-gray-500 mb-6">Document de reference utilise par le chatbot FAQ</p>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <Stat label="Pages" value={info.nb_pages} />
        <Stat label="Passages indexes" value={info.nb_chunks} />
        <Stat label="Moyenne" value={(info.nb_chunks / info.nb_pages).toFixed(1) + " /page"} />
      </div>

      <div className="border border-gray-200 rounded-xl p-4">
        <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">Nom du fichier</p>
        <p className="text-sm font-medium flex items-center gap-2">
          <FileText size={15} className="text-gray-400" /> {info.filename}
        </p>
      </div>

      <div className="mt-6 text-sm text-gray-600 bg-blue-50 border border-blue-200 rounded-xl p-4">
        <p className="font-medium text-blue-900 mb-1">Note methodologique</p>
        <p>
          Ce document est une version linearisee du guide original : les grilles de competences,
          dont les cellules etaient eclatees sur plusieurs lignes et colonnes, ont ete recomposees
          en enonces autonomes. Le contenu est inchange, seule la mise en forme a ete retraitee
          pour etre exploitable par un modele de question-reponse extractif.
        </p>
      </div>
    </div>
  );
}

function ChunksView() {
  const [chunks, setChunks] = useState([]);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const LIMIT = 50;

  useEffect(() => {
    setLoading(true);
    getChunks(LIMIT, offset).then(setChunks).catch(() => {}).finally(() => setLoading(false));
  }, [offset]);

  return (
    <div className="max-w-4xl mx-auto py-10 px-6 overflow-y-auto h-full">
      <h2 className="text-xl font-semibold mb-1">Passages indexes</h2>
      <p className="text-sm text-gray-500 mb-6">
        Decoupage du document en passages exploitables par le retrieval TF-IDF
      </p>

      {loading ? (
        <Center><Loader2 className="animate-spin" size={18} /> Chargement</Center>
      ) : (
        <>
          <div className="space-y-2">
            {chunks.map((c) => (
              <div key={c.chunk_index} className="border border-gray-200 rounded-lg p-3">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs bg-gray-100 rounded-full px-2 py-0.5 text-gray-600">
                    {c.chunk_index}
                  </span>
                  <span className="text-xs text-gray-400">Page {c.page_number}</span>
                </div>
                <p className="text-sm text-gray-700 leading-relaxed">{c.apercu}</p>
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between mt-6">
            <button
              onClick={() => setOffset(Math.max(0, offset - LIMIT))}
              disabled={offset === 0}
              className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-gray-300 text-sm disabled:opacity-40 hover:bg-gray-50"
            >
              <ChevronLeft size={15} /> Precedent
            </button>
            <span className="text-sm text-gray-500">
              Passages {offset + 1} - {offset + chunks.length}
            </span>
            <button
              onClick={() => setOffset(offset + LIMIT)}
              disabled={chunks.length < LIMIT}
              className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-gray-300 text-sm disabled:opacity-40 hover:bg-gray-50"
            >
              Suivant <ChevronRight size={15} />
            </button>
          </div>
        </>
      )}
    </div>
  );
}

function TestView() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    if (!question.trim()) return;
    setLoading(true);
    setResult(null);
    try {
      const r = await askQuestion(question.trim());
      setResult(r);
    } catch {
      setResult({ erreur: true });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-10 px-6 overflow-y-auto h-full">
      <h2 className="text-xl font-semibold mb-1">Test du pipeline</h2>
      <p className="text-sm text-gray-500 mb-6">
        Tester une question - elle apparait aussi dans l historique avec son traitement complet
      </p>

      <div className="flex gap-2 mb-6">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && run()}
          placeholder="Question a tester"
          className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm outline-none focus:border-blue-500"
        />
        <button
          onClick={run}
          disabled={loading || !question.trim()}
          className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium disabled:opacity-40 hover:bg-blue-700"
        >
          {loading ? "..." : "Tester"}
        </button>
      </div>

      {result && !result.erreur && (
        <div className="space-y-4">
          <Field label="Reponse extraite" value={result.reponse} />
          <div className="grid grid-cols-2 gap-4">
            <Field label="Score de confiance" value={result.confiance} />
            <Field label="Page source" value={result.page_source} />
          </div>
          <div>
            <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">Passage selectionne</p>
            <p className="text-sm text-gray-700 border border-gray-200 rounded-lg p-3 whitespace-pre-wrap leading-relaxed">
              {result.passage_source}
            </p>
          </div>
        </div>
      )}

      {result && result.erreur && (
        <p className="text-sm text-red-600">Une erreur est survenue lors du test.</p>
      )}
    </div>
  );
}

function App() {
  const [tab, setTab] = useState("historique");

  return (
    <div className="flex h-screen bg-white text-gray-900">
      <aside className="w-64 bg-gray-50 border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <h1 className="font-semibold text-gray-800">Admin - Chatbot FAQ</h1>
          <p className="text-xs text-gray-400 mt-1">Curriculum Education de Base</p>
        </div>
        <nav className="flex-1 p-2 space-y-1">
          <NavBtn icon={<History size={16} />} label="Historique" active={tab === "historique"} onClick={() => setTab("historique")} />
          <NavBtn icon={<FileText size={16} />} label="Document" active={tab === "document"} onClick={() => setTab("document")} />
          <NavBtn icon={<Layers size={16} />} label="Passages indexes" active={tab === "chunks"} onClick={() => setTab("chunks")} />
          <NavBtn icon={<FlaskConical size={16} />} label="Test du pipeline" active={tab === "test"} onClick={() => setTab("test")} />
        </nav>
      </aside>

      <main className="flex-1 overflow-hidden">
        {tab === "historique" && <HistoriqueView />}
        {tab === "document" && <DocumentView />}
        {tab === "chunks" && <ChunksView />}
        {tab === "test" && <TestView />}
      </main>
    </div>
  );
}

export default App;