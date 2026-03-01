import FileUpload from "../components/FileUpload";

function UploadPage() {
  return (
    <div className="page">
      <div className="upload-page">
        <div className="page-header">
          <h1>Upload Documents</h1>
          <p>Upload Khmer or English documents to build the RAG knowledge base.</p>
        </div>
        <div className="upload-card">
          <FileUpload />
        </div>
      </div>
    </div>
  );
}

export default UploadPage;
