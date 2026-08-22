import React, { useState, ChangeEvent, FormEvent } from 'react';
import axios from 'axios';

interface UploadResponse {
  upload_id: string;
  filename: string;
  content_type: string;
  size: number;
  path: string;
}

const MultimodalUpload: React.FC<{ workspaceId: string }> = ({ workspaceId }) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState<UploadResponse | null>(null);
  const [error, setError] = useState<string>('');

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;
    setUploading(true);
    setError('');
    const formData = new FormData();
    formData.append('file', selectedFile);
    try {
      const response = await axios.post<UploadResponse>(`/api/uploads?workspace_id=${workspaceId}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setUploaded(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className=" multimodal-upload">
 <h3>Upload Multimodal File</h3>
 <form onSubmit={handleSubmit}>
 <input type="file" onChange={handleFileChange} disabled={uploading} />
 <button type="submit" disabled={!selectedFile || uploading}>
 {uploading ? 'Uploading...' : 'Upload'}
 </button>
 </form>
 {error && <p style={{ color: 'red' }}>{error}</p>}
 {uploaded && (
 <div className=\upload-result\>
 <p>Upload successful! ID: {uploaded.upload_id}</p>
 <p>File: {uploaded.filename} ({uploaded.size} bytes)</p>
 </div>
 )}
 </div>
 );
};

export default MultimodalUpload;
