import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
function ChatBox() {

    const [question, setQuestion] = useState("");
    const [answer, setAnswer] = useState("");
    const [sources, setSources] = useState([]);
    const [loading, setLoading] = useState(false);

    const handleAsk = async () => {

        if (!question.trim()) return;

        setLoading(true);
        setAnswer("");
        setSources([]); 

        try {

            const response = await axios.post(
                "http://localhost:8000/api/ask",
                { question }
            );

            setAnswer(response.data.answer);
            setSources(response.data.sources);

        } catch (error) {

            setAnswer(
                error.response?.data?.detail ||
                "Something went wrong."
            );

        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card p-4">

            <h4>Ask Your Documents</h4>

            <textarea
                className="form-control my-3"
                rows="3"
                placeholder="Ask a question about your PDFs..."
                value={question}
                onChange={e => setQuestion(e.target.value)}
            />

            <button
                className="btn btn-success"
                onClick={handleAsk}
                disabled={loading}
            >
                {loading ? "Thinking..." : "Ask Question"}
            </button>

            {answer && (
                <div className="mt-4">
                    <h5>Answer</h5>
                    <ReactMarkdown>{answer}</ReactMarkdown>
                    

                    <h6>Sources</h6>

                    <ul>
                        {sources.map((source, index) => (
                            <li key={index}>
                                {source.filename} -
                                Page {source.page_number}
                            </li>
                        ))}
                    </ul>
                </div>
            )}

        </div>
    );
}

export default ChatBox;