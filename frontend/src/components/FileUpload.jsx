
import { useState } from "react";
import axios from "axios";

function FileUpload() {

    const [file, setFile] = useState(null);
    const [message, setMessage] = useState("");
    const [loading, setLoading] = useState(false);
    const [isSuccess, setIsSuccess] = useState(false);

    const handleUpload = async () => {

        if (!file) {
            setMessage("Please select a PDF file.");
            setIsSuccess(false);
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        
        try {

            setLoading(true);
            setMessage("Uploading and processing your PDFs... Please wait.");
            setIsSuccess(false);

            const response = await axios.post(
                "http://localhost:8000/api/upload",
                formData
            );

            setMessage(
                response.data.message || "PDFs uploaded successfully!"
            );

            setIsSuccess(true);
            setFile(null);

        } catch (error) {

            setMessage(
                error.response?.data?.detail ||
                "Upload failed. Please try again."
            );

            setIsSuccess(false);

        } finally {

            setLoading(false);

        }
    };

    return (
        <div className="card p-4 mb-4">

            <h4 className="text-dark">Upload PDF Document</h4>

            <input
                type="file"
                accept=".pdf,application/pdf"
            
                className="form-control my-3"
                disabled={loading}
                onChange={e => {
                    setFile(e.target.files[0]);
                    setMessage("");
                }}
            />

            {file && <p>{file.name}</p>}

            <button
                className="btn btn-primary"
                onClick={handleUpload}
                disabled={loading || !file}
            >
                {loading ? (
                    <>
                        <span
                            className="spinner-border spinner-border-sm me-2"
                            role="status"
                        ></span>
                        Processing PDFs...
                    </>
                ) : (
                    "Upload PDFs"
                )}
            </button>

            {message && (
                <div
                    className={`alert mt-3 mb-0 ${
                        loading
                            ? "alert-info"
                            : isSuccess
                                ? "alert-success"
                                : "alert-danger"
                    }`}
                >
                    {loading && (
                        <span className="spinner-border spinner-border-sm me-2"></span>
                    )}

                    {message}
                </div>
            )}

        </div>
    );
}

export default FileUpload;
