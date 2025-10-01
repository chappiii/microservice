import { useState } from "react"

type Message = {
  role: "user" | "assistant"
  content: string
}

function App() {
  const [question, setQuestion] = useState("")
  const [messages, setMessages] = useState<Message[]>([])
  const [chunks, setChunks] = useState<string[]>([])
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  const getBackendUrl = () => {
    const backendHost = import.meta.env.VITE_BACKEND_HOST;
    const backendPort = import.meta.env.VITE_BACKEND_PORT;
    
    if (backendHost && backendPort) {
      return `http://${backendHost}:${backendPort}`;  // K8s LoadBalancer
    } else {
      return 'http://localhost:8000';  // Backend service port
    }
  }

  const handleSend = async () => {
    if (!question.trim()) return

    setError("")
    setLoading(true)

    setMessages((prev) => [...prev, { role: "user", content: question }])

    try {
      const res = await fetch(`${getBackendUrl()}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      })

      if (!res.ok) throw new Error("Request failed")
      const data = await res.json()

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer },
      ])

      // Save chunks for context
      setChunks(data.chunks || [])
    } catch (err) {
      setError("Error: " + (err as Error).message)
    } finally {
      setLoading(false)
      setQuestion("") 
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-black text-gray-200 p-6">
      <h1 className="text-3xl font-bold mb-6 text-white">Chat with Rag</h1>

      <div className="w-full max-w-lg bg-gray-900 shadow-lg rounded-lg p-6 flex flex-col">
        {/* Chat area */}
        <div className="flex-1 overflow-y-auto mb-4 space-y-4">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`p-3 rounded-lg max-w-[80%] ${
                  msg.role === "user"
                    ? "bg-green-600 text-white"
                    : "bg-blue-600 text-white"
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))}


          {loading && (
            <div className="text-blue-400 animate-pulse">Thinking...</div>
          )}

          {error && (
            <div className="text-red-400 bg-red-900/30 p-3 rounded-md">
              {error}
            </div>
          )}

          {chunks.length > 0 && (
            <div className="bg-gray-800 p-3 rounded-lg self-start max-w-[80%]">
              <h4 className="font-medium mb-1">Context from DB:</h4>
              <ul className="list-disc list-inside text-sm text-gray-300">
                {chunks.map((src, i) => (
                  <li key={i}>{src}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Input box */}
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Type your question..."
            className="flex-1 bg-gray-800 text-gray-200 border border-gray-700 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            onClick={handleSend}
            disabled={loading}
            className={`${
              loading
                ? "bg-gray-600 cursor-not-allowed"
                : "bg-blue-600 hover:bg-blue-700"
            } text-white font-semibold px-4 py-2 rounded-md`}
          >
            {loading ? "Thinking..." : "Send"}
          </button>
        </div>
      </div>
    </div>
  )
}

export default App
