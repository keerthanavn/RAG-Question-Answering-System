import FileUpload from "./components/FileUpload";
import ChatBox from "./components/ChatBox";

function App() {

    return (
        <div className="container py-5">

            <h1 className="text-center mb-4">
                PDF Question Answering System
            </h1>

            <FileUpload />

            <ChatBox />

        </div>
    );
}

export default App;